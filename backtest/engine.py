"""Backtesting engine."""
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class BacktestEngine:
    def __init__(self, capital: float = 100000, commission: float = 0.001,
                 slippage: float = 0.0005):
        self.capital = capital
        self.commission = commission
        self.slippage = slippage

    def run(self, df: pd.DataFrame, signal_col: str = 'signal') -> pd.DataFrame:
        """Run backtest."""
        df = df.copy()

        cash = self.capital
        shares = 0
        portfolio = []
        n_buys = 0
        n_sells = 0

        prev_signal = 0

        for idx, row in df.iterrows():
            current_signal = row[signal_col]

            # Check for signal changes
            if current_signal == 1 and prev_signal == 0 and shares == 0:  # Buy
                price = row['Close'] * (1 + self.slippage)
                # Account for commission when calculating shares
                shares_to_buy = cash / (price * (1 + self.commission))
                cost = shares_to_buy * price * (1 + self.commission)

                shares = shares_to_buy
                cash -= cost
                n_buys += 1

            elif current_signal == 0 and prev_signal == 1 and shares > 0:  # Sell
                price = row['Close'] * (1 - self.slippage)
                proceeds = shares * price * (1 - self.commission)
                cash += proceeds
                shares = 0
                n_sells += 1

            portfolio.append(cash + (shares * row['Close']))
            prev_signal = current_signal

        df['portfolio'] = portfolio
        return df

    def metrics(self, df: pd.DataFrame) -> dict:
        """Calculate metrics."""
        total_return = (df['portfolio'].iloc[-1] / self.capital - 1) * 100

        returns = df['portfolio'].pct_change().dropna()
        sharpe = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0

        rolling_max = df['portfolio'].expanding().max()
        drawdown = (df['portfolio'] - rolling_max) / rolling_max
        max_dd = drawdown.min() * 100

        # Calculate number of trades from portfolio changes
        portfolio_changes = df['portfolio'].diff().abs()
        n_trades = (portfolio_changes > 100).sum()  # Significant portfolio changes

        # Calculate win rate from positive returns
        if returns.std() > 0:
            win_rate = (returns > 0).mean() * 100
        else:
            win_rate = 0

        bh_return = (df['Close'].iloc[-1] / df['Close'].iloc[0] - 1) * 100

        return {
            'return': total_return,
            'sharpe': sharpe,
            'max_dd': max_dd,
            'win_rate': win_rate,
            'bh_return': bh_return,
            'trades': n_trades
        }
