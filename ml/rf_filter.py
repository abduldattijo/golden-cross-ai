"""Random Forest filter."""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import logging

logger = logging.getLogger(__name__)

class RandomForestFilter:
    def __init__(self, features: list, n_estimators: int = 100,
                 max_depth: int = 5, threshold: float = 0.65):
        self.features = features
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.threshold = threshold
        self.model = None

    def create_labels(self, df: pd.DataFrame, horizon: int = 20) -> pd.Series:
        """1 if profitable in next N days."""
        future_return = df['Close'].shift(-horizon) / df['Close'] - 1
        return (future_return > 0.02).astype(int)

    def train(self, df: pd.DataFrame):
        """Train the model."""
        df = df.copy()
        df['label'] = self.create_labels(df)
        df = df.dropna()

        X = df[self.features]
        y = df['label']

        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            random_state=42,
            n_jobs=-1
        )

        self.model.fit(X, y)

        acc = accuracy_score(y, self.model.predict(X))
        logger.info(f"🤖 Model trained | Accuracy: {acc:.3f}")

        # Feature importance
        importances = pd.DataFrame({
            'feature': self.features,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)

        logger.info(f"\n📈 Feature Importance:\n{importances.to_string(index=False)}")

        return importances

    def filter_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply ML filter - only take trades when both crossover AND high confidence."""
        df = df.copy()

        X = df[self.features]
        df['ml_confidence'] = self.model.predict_proba(X)[:, 1]

        # Build filtered signal using list comprehension to avoid pandas warnings
        filtered_signals = []
        current_position = 0
        prev_signal = 0

        for i in range(len(df)):
            orig_signal = df['signal'].iloc[i]
            confidence = df['ml_confidence'].iloc[i]

            # Buy crossover: only execute if high confidence
            if orig_signal == 1 and prev_signal == 0:
                if confidence >= self.threshold:
                    current_position = 1
                # If low confidence, stay at 0 (skip this buy)

            # Sell crossover: always execute
            elif orig_signal == 0 and prev_signal == 1:
                current_position = 0

            # No crossover: maintain current position

            filtered_signals.append(current_position)
            prev_signal = orig_signal

        df['filtered_signal'] = filtered_signals

        original_trades = (df['position'] != 0).sum()
        filtered_trades = (df['filtered_signal'].diff() != 0).sum()

        reduction = (1 - filtered_trades / original_trades) * 100 if original_trades > 0 else 0
        logger.info(f"🎯 ML Filter: {original_trades} → {filtered_trades} crossovers ({reduction:.1f}% reduction)")

        return df
