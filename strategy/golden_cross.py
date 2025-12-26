"""Golden Cross strategy."""
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class GoldenCross:
    def __init__(self, short: int = 50, long: int = 200):
        self.short = short
        self.long = long

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate MA crossover signals."""
        df = df.copy()

        # Calculate MAs
        df['sma_short'] = df['Close'].rolling(self.short).mean()
        df['sma_long'] = df['Close'].rolling(self.long).mean()

        # Signals: 1 when short > long
        df['signal'] = np.where(df['sma_short'] > df['sma_long'], 1, 0)
        df['position'] = df['signal'].diff()

        df = df.dropna()

        n_signals = (df['position'] != 0).sum()
        logger.info(f"📊 Generated {n_signals} crossover signals")

        return df
