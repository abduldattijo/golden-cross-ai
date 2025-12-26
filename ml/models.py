"""Multiple ML models for signal filtering."""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score
import logging

logger = logging.getLogger(__name__)

class MLModelFactory:
    """Factory for creating different ML models."""

    @staticmethod
    def create_model(model_type: str, **kwargs):
        """Create ML model by type."""
        if model_type == 'random_forest':
            return RandomForestClassifier(
                n_estimators=kwargs.get('n_estimators', 100),
                max_depth=kwargs.get('max_depth', 5),
                random_state=42,
                n_jobs=-1
            )
        elif model_type == 'xgboost':
            try:
                from xgboost import XGBClassifier
                return XGBClassifier(
                    n_estimators=kwargs.get('n_estimators', 100),
                    max_depth=kwargs.get('max_depth', 5),
                    learning_rate=kwargs.get('learning_rate', 0.1),
                    random_state=42,
                    n_jobs=-1,
                    eval_metric='logloss'
                )
            except ImportError:
                logger.warning("⚠️  XGBoost not installed, falling back to Random Forest")
                return MLModelFactory.create_model('random_forest', **kwargs)

        elif model_type == 'neural_network':
            return MLPClassifier(
                hidden_layer_sizes=kwargs.get('hidden_layers', (50, 25)),
                activation='relu',
                max_iter=kwargs.get('max_iter', 500),
                random_state=42,
                early_stopping=True,
                validation_fraction=0.1
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")


class MultiModelFilter:
    """ML filter supporting multiple model types."""

    def __init__(self, features: list, model_type: str = 'random_forest',
                 threshold: float = 0.65, **model_params):
        self.features = features
        self.model_type = model_type
        self.threshold = threshold
        self.model_params = model_params
        self.model = None
        self.metrics = {}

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

        # Create model
        self.model = MLModelFactory.create_model(self.model_type, **self.model_params)

        # Train
        self.model.fit(X, y)

        # Calculate metrics
        y_pred = self.model.predict(X)
        y_proba = self.model.predict_proba(X)[:, 1]

        self.metrics = {
            'accuracy': accuracy_score(y, y_pred),
            'precision': precision_score(y, y_pred, zero_division=0),
            'recall': recall_score(y, y_pred, zero_division=0),
            'mean_confidence': y_proba.mean(),
            'std_confidence': y_proba.std()
        }

        logger.info(f"🤖 {self.model_type.upper()} trained | Accuracy: {self.metrics['accuracy']:.3f} | "
                   f"Precision: {self.metrics['precision']:.3f} | Recall: {self.metrics['recall']:.3f}")

        # Feature importance (if available)
        if hasattr(self.model, 'feature_importances_'):
            importances = pd.DataFrame({
                'feature': self.features,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)

            logger.info(f"\n📈 Feature Importance ({self.model_type}):\n{importances.to_string(index=False)}")
            return importances
        else:
            logger.info("ℹ️  Feature importance not available for this model type")
            return None

    def filter_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply ML filter - only take trades when both crossover AND high confidence."""
        df = df.copy()

        X = df[self.features]
        df['ml_confidence'] = self.model.predict_proba(X)[:, 1]

        # Build filtered signal using list approach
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

            # Sell crossover: always execute
            elif orig_signal == 0 and prev_signal == 1:
                current_position = 0

            filtered_signals.append(current_position)
            prev_signal = orig_signal

        df['filtered_signal'] = filtered_signals

        original_trades = (df['position'] != 0).sum()
        filtered_trades = (df['filtered_signal'].diff() != 0).sum()

        reduction = (1 - filtered_trades / original_trades) * 100 if original_trades > 0 else 0
        logger.info(f"🎯 {self.model_type.upper()} Filter: {original_trades} → {filtered_trades} "
                   f"crossovers ({reduction:.1f}% reduction)")

        return df

    def get_metrics(self):
        """Get training metrics."""
        return self.metrics
