"""Visualization module for trading results."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class TradingVisualizer:
    def __init__(self, output_dir: str = "results"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Set style for publication-quality plots
        plt.style.use('seaborn-v0_8-darkgrid')
        self.colors = {
            'baseline': '#3498db',
            'ai_filtered': '#e74c3c',
            'buy_hold': '#2ecc71',
            'drawdown': '#e67e22'
        }

    def plot_equity_curves(self, baseline_df, filtered_df, save=True):
        """Plot portfolio equity curves comparison."""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)

        # Plot 1: Equity curves
        ax1.plot(baseline_df.index, baseline_df['portfolio'],
                label='Baseline (Golden Cross)', color=self.colors['baseline'], linewidth=2)
        ax1.plot(filtered_df.index, filtered_df['portfolio'],
                label='AI-Filtered', color=self.colors['ai_filtered'], linewidth=2)

        # Buy & Hold comparison
        initial_capital = baseline_df['portfolio'].iloc[0]
        buy_hold = initial_capital * (baseline_df['Close'] / baseline_df['Close'].iloc[0])
        ax1.plot(baseline_df.index, buy_hold,
                label='Buy & Hold', color=self.colors['buy_hold'],
                linewidth=2, linestyle='--', alpha=0.7)

        ax1.set_ylabel('Portfolio Value ($)', fontsize=12, fontweight='bold')
        ax1.set_title('Portfolio Equity Curves Comparison', fontsize=14, fontweight='bold', pad=20)
        ax1.legend(loc='upper left', fontsize=11)
        ax1.grid(True, alpha=0.3)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

        # Plot 2: Drawdown comparison
        baseline_dd = self._calculate_drawdown(baseline_df['portfolio'])
        filtered_dd = self._calculate_drawdown(filtered_df['portfolio'])

        ax2.fill_between(baseline_df.index, baseline_dd, 0,
                        color=self.colors['baseline'], alpha=0.3, label='Baseline DD')
        ax2.fill_between(filtered_df.index, filtered_dd, 0,
                        color=self.colors['ai_filtered'], alpha=0.3, label='AI-Filtered DD')
        ax2.plot(baseline_df.index, baseline_dd, color=self.colors['baseline'], linewidth=1.5)
        ax2.plot(filtered_df.index, filtered_dd, color=self.colors['ai_filtered'], linewidth=1.5)

        ax2.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Drawdown (%)', fontsize=12, fontweight='bold')
        ax2.set_title('Drawdown Comparison', fontsize=14, fontweight='bold', pad=20)
        ax2.legend(loc='lower left', fontsize=11)
        ax2.grid(True, alpha=0.3)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.1f}%'))

        # Format x-axis
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
        plt.xticks(rotation=45)

        plt.tight_layout()

        if save:
            filepath = self.output_dir / 'equity_curves.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Saved equity curves plot: {filepath}")

        return fig

    def plot_feature_importance(self, importances_df, save=True):
        """Plot feature importance from ML model."""
        fig, ax = plt.subplots(figsize=(10, 6))

        # Sort by importance
        importances_df = importances_df.sort_values('importance', ascending=True)

        bars = ax.barh(importances_df['feature'], importances_df['importance'],
                      color=self.colors['ai_filtered'], alpha=0.7)

        # Add value labels
        for i, (idx, row) in enumerate(importances_df.iterrows()):
            ax.text(row['importance'], i, f" {row['importance']:.3f}",
                   va='center', fontsize=10, fontweight='bold')

        ax.set_xlabel('Importance Score', fontsize=12, fontweight='bold')
        ax.set_title('ML Model Feature Importance', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, axis='x', alpha=0.3)

        plt.tight_layout()

        if save:
            filepath = self.output_dir / 'feature_importance.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Saved feature importance plot: {filepath}")

        return fig

    def plot_signals(self, df, signal_col='signal', save=True, title='Trading Signals'):
        """Plot price with trading signals."""
        fig, ax = plt.subplots(figsize=(14, 7))

        # Plot price
        ax.plot(df.index, df['Close'], label='Price', color='#34495e', linewidth=1.5, alpha=0.8)

        # Plot moving averages if available
        if 'sma_short' in df.columns and 'sma_long' in df.columns:
            ax.plot(df.index, df['sma_short'], label='SMA 50',
                   color=self.colors['baseline'], linewidth=1.5, alpha=0.7, linestyle='--')
            ax.plot(df.index, df['sma_long'], label='SMA 200',
                   color=self.colors['ai_filtered'], linewidth=1.5, alpha=0.7, linestyle='--')

        # Mark buy/sell signals
        buys = df[df[signal_col].diff() == 1]
        sells = df[df[signal_col].diff() == -1]

        ax.scatter(buys.index, buys['Close'], marker='^', color='green',
                  s=200, label='Buy Signal', zorder=5, edgecolors='black', linewidth=1.5)
        ax.scatter(sells.index, sells['Close'], marker='v', color='red',
                  s=200, label='Sell Signal', zorder=5, edgecolors='black', linewidth=1.5)

        ax.set_xlabel('Date', fontsize=12, fontweight='bold')
        ax.set_ylabel('Price ($)', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc='upper left', fontsize=10)
        ax.grid(True, alpha=0.3)

        # Format axes
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
        plt.xticks(rotation=45)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:.0f}'))

        plt.tight_layout()

        if save:
            filename = title.lower().replace(' ', '_') + '.png'
            filepath = self.output_dir / filename
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Saved signals plot: {filepath}")

        return fig

    def plot_model_comparison(self, results_dict, save=True):
        """Compare multiple ML models."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

        models = list(results_dict.keys())

        # Extract metrics
        returns = [results_dict[m]['metrics']['return'] for m in models]
        sharpes = [results_dict[m]['metrics']['sharpe'] for m in models]
        drawdowns = [results_dict[m]['metrics']['max_dd'] for m in models]
        trades = [results_dict[m]['metrics']['trades'] for m in models]

        colors_list = [self.colors['ai_filtered'], self.colors['baseline'],
                      self.colors['buy_hold'], self.colors['drawdown']]

        # Returns comparison
        bars1 = ax1.bar(models, returns, color=colors_list[:len(models)], alpha=0.7)
        ax1.set_ylabel('Return (%)', fontweight='bold')
        ax1.set_title('Total Return by Model', fontweight='bold', pad=15)
        ax1.grid(True, axis='y', alpha=0.3)
        ax1.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        self._add_value_labels(ax1, bars1)

        # Sharpe Ratio comparison
        bars2 = ax2.bar(models, sharpes, color=colors_list[:len(models)], alpha=0.7)
        ax2.set_ylabel('Sharpe Ratio', fontweight='bold')
        ax2.set_title('Risk-Adjusted Returns', fontweight='bold', pad=15)
        ax2.grid(True, axis='y', alpha=0.3)
        self._add_value_labels(ax2, bars2, decimals=2)

        # Max Drawdown comparison
        bars3 = ax3.bar(models, drawdowns, color=colors_list[:len(models)], alpha=0.7)
        ax3.set_ylabel('Max Drawdown (%)', fontweight='bold')
        ax3.set_title('Maximum Drawdown', fontweight='bold', pad=15)
        ax3.grid(True, axis='y', alpha=0.3)
        ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        self._add_value_labels(ax3, bars3)

        # Number of trades
        bars4 = ax4.bar(models, trades, color=colors_list[:len(models)], alpha=0.7)
        ax4.set_ylabel('Number of Trades', fontweight='bold')
        ax4.set_title('Trading Frequency', fontweight='bold', pad=15)
        ax4.grid(True, axis='y', alpha=0.3)
        self._add_value_labels(ax4, bars4, decimals=0)

        for ax in [ax1, ax2, ax3, ax4]:
            ax.tick_params(axis='x', rotation=15)

        plt.tight_layout()

        if save:
            filepath = self.output_dir / 'model_comparison.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Saved model comparison plot: {filepath}")

        return fig

    def plot_sensitivity_analysis(self, sensitivity_results, save=True):
        """Plot parameter sensitivity analysis."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

        thresholds = list(sensitivity_results.keys())
        returns = [sensitivity_results[t]['return'] for t in thresholds]
        sharpes = [sensitivity_results[t]['sharpe'] for t in thresholds]
        drawdowns = [sensitivity_results[t]['max_dd'] for t in thresholds]
        trades = [sensitivity_results[t]['trades'] for t in thresholds]

        # Returns vs Threshold
        ax1.plot(thresholds, returns, marker='o', linewidth=2.5,
                markersize=8, color=self.colors['ai_filtered'])
        ax1.fill_between(thresholds, returns, alpha=0.2, color=self.colors['ai_filtered'])
        ax1.set_xlabel('Confidence Threshold', fontweight='bold')
        ax1.set_ylabel('Total Return (%)', fontweight='bold')
        ax1.set_title('Return vs. Confidence Threshold', fontweight='bold', pad=15)
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=0, color='black', linestyle='--', linewidth=0.8)

        # Sharpe vs Threshold
        ax2.plot(thresholds, sharpes, marker='s', linewidth=2.5,
                markersize=8, color=self.colors['baseline'])
        ax2.fill_between(thresholds, sharpes, alpha=0.2, color=self.colors['baseline'])
        ax2.set_xlabel('Confidence Threshold', fontweight='bold')
        ax2.set_ylabel('Sharpe Ratio', fontweight='bold')
        ax2.set_title('Sharpe Ratio vs. Threshold', fontweight='bold', pad=15)
        ax2.grid(True, alpha=0.3)

        # Drawdown vs Threshold
        ax3.plot(thresholds, drawdowns, marker='^', linewidth=2.5,
                markersize=8, color=self.colors['drawdown'])
        ax3.fill_between(thresholds, drawdowns, alpha=0.2, color=self.colors['drawdown'])
        ax3.set_xlabel('Confidence Threshold', fontweight='bold')
        ax3.set_ylabel('Max Drawdown (%)', fontweight='bold')
        ax3.set_title('Max Drawdown vs. Threshold', fontweight='bold', pad=15)
        ax3.grid(True, alpha=0.3)
        ax3.axhline(y=0, color='black', linestyle='--', linewidth=0.8)

        # Trades vs Threshold
        ax4.plot(thresholds, trades, marker='D', linewidth=2.5,
                markersize=8, color=self.colors['buy_hold'])
        ax4.fill_between(thresholds, trades, alpha=0.2, color=self.colors['buy_hold'])
        ax4.set_xlabel('Confidence Threshold', fontweight='bold')
        ax4.set_ylabel('Number of Trades', fontweight='bold')
        ax4.set_title('Trading Frequency vs. Threshold', fontweight='bold', pad=15)
        ax4.grid(True, alpha=0.3)

        plt.tight_layout()

        if save:
            filepath = self.output_dir / 'sensitivity_analysis.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Saved sensitivity analysis plot: {filepath}")

        return fig

    def _calculate_drawdown(self, portfolio_series):
        """Calculate drawdown percentage."""
        rolling_max = portfolio_series.expanding().max()
        drawdown = (portfolio_series - rolling_max) / rolling_max * 100
        return drawdown

    def _add_value_labels(self, ax, bars, decimals=1):
        """Add value labels on top of bars."""
        for bar in bars:
            height = bar.get_height()
            label_format = f'{{:.{decimals}f}}'
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   label_format.format(height),
                   ha='center', va='bottom', fontweight='bold', fontsize=9)

    def close_all(self):
        """Close all matplotlib figures."""
        plt.close('all')
