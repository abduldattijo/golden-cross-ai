"""Technical indicators."""
import pandas as pd
import numpy as np

def calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """RSI calculation."""
    delta = prices.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = -delta.where(delta < 0, 0).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """ATR normalized by price."""
    hl = high - low
    hc = abs(high - close.shift())
    lc = abs(low - close.shift())
    tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    return atr / close  # Normalize

def calculate_bb_width(prices: pd.Series, period: int = 20) -> pd.Series:
    """Bollinger Band width."""
    sma = prices.rolling(period).mean()
    std = prices.rolling(period).std()
    upper = sma + (2 * std)
    lower = sma - (2 * std)
    return (upper - lower) / prices

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add all indicators."""
    df = df.copy()
    df['rsi'] = calculate_rsi(df['Close'])
    df['atr'] = calculate_atr(df['High'], df['Low'], df['Close'])
    df['bb_width'] = calculate_bb_width(df['Close'])
    return df.dropna()
