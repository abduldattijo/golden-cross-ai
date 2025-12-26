"""Advanced analysis modules for ML models."""
import pandas as pd
import numpy as np
from typing import Dict, List
import logging
from .models import MultiModelFilter

logger = logging.getLogger(__name__)


class SensitivityAnalyzer:
    """Analyze sensitivity to confidence threshold parameter."""

    def __init__(self, features: list, model_type: str = 'random_forest'):
        self.features = features
        self.model_type = model_type

    def run_analysis(self, train_df: pd.DataFrame, test_df: pd.DataFrame,
                    thresholds: List[float], engine) -> Dict:
        """Run sensitivity analysis across different thresholds."""
        logger.info(f"\n🔬 Running Sensitivity Analysis on {len(thresholds)} thresholds...")

        results = {}

        # Train model once
        base_filter = MultiModelFilter(self.features, self.model_type, threshold=thresholds[0])
        base_filter.train(train_df)

        for threshold in thresholds:
            # Create filter with this threshold
            ml_filter = MultiModelFilter(self.features, self.model_type, threshold=threshold)
            ml_filter.model = base_filter.model  # Reuse trained model

            # Apply filter
            test_filtered = ml_filter.filter_signals(test_df.copy())

            # Run backtest
            result_df = engine.run(test_filtered, 'filtered_signal')
            metrics = engine.metrics(result_df)

            results[threshold] = {
                'return': metrics['return'],
                'sharpe': metrics['sharpe'],
                'max_dd': metrics['max_dd'],
                'win_rate': metrics['win_rate'],
                'trades': metrics['trades']
            }

            logger.info(f"  Threshold {threshold:.2f}: Return={metrics['return']:>7.2f}%, "
                       f"DD={metrics['max_dd']:>7.2f}%, Trades={metrics['trades']:>3}")

        # Find optimal threshold
        best_threshold = max(results.keys(), key=lambda t: results[t]['sharpe'])
        logger.info(f"\n✨ Optimal threshold: {best_threshold:.2f} "
                   f"(Sharpe: {results[best_threshold]['sharpe']:.2f})")

        return results


class WalkForwardOptimizer:
    """Walk-forward optimization for time series."""

    def __init__(self, features: list, model_type: str = 'random_forest',
                 threshold: float = 0.65):
        self.features = features
        self.model_type = model_type
        self.threshold = threshold

    def run_optimization(self, df: pd.DataFrame, strategy, n_splits: int = 5,
                        train_size: float = 0.6, engine=None) -> Dict:
        """Run walk-forward optimization."""
        logger.info(f"\n🔄 Running Walk-Forward Optimization ({n_splits} splits)...")

        total_len = len(df)
        test_size = (1 - train_size) / n_splits
        results = []

        for i in range(n_splits):
            # Calculate indices
            train_start = 0
            train_end = int(total_len * (train_size + i * test_size))
            test_start = train_end
            test_end = int(total_len * (train_size + (i + 1) * test_size))

            # Ensure we have data
            if test_start >= total_len or test_end > total_len:
                break

            train = df.iloc[train_start:train_end].copy()
            test = df.iloc[test_start:test_end].copy()

            # Generate signals for this fold
            train = strategy.generate_signals(train)
            test = strategy.generate_signals(test)

            # Skip if test period is empty after signal generation
            if len(test) == 0:
                logger.warning(f"\n  Fold {i+1}/{n_splits}: SKIPPED (empty test period after signal generation)")
                continue

            logger.info(f"\n  Fold {i+1}/{n_splits}: Train=[{train.index[0]} to {train.index[-1]}], "
                       f"Test=[{test.index[0]} to {test.index[-1]}]")

            # Train model
            ml_filter = MultiModelFilter(self.features, self.model_type, self.threshold)

            try:
                ml_filter.train(train)

                # Apply filter
                test_filtered = ml_filter.filter_signals(test.copy())

                # Backtest
                backtest_result = engine.run(test_filtered, 'filtered_signal')
                metrics = engine.metrics(backtest_result)

                results.append({
                    'fold': i + 1,
                    'train_size': len(train),
                    'test_size': len(test),
                    'return': metrics['return'],
                    'sharpe': metrics['sharpe'],
                    'max_dd': metrics['max_dd'],
                    'trades': metrics['trades'],
                    'model_accuracy': ml_filter.get_metrics()['accuracy']
                })

                logger.info(f"    Results: Return={metrics['return']:>7.2f}%, "
                           f"Sharpe={metrics['sharpe']:>5.2f}, DD={metrics['max_dd']:>7.2f}%")

            except Exception as e:
                logger.warning(f"    ⚠️  Fold {i+1} failed: {str(e)}")
                continue

        # Calculate aggregate statistics
        if results:
            summary = {
                'mean_return': np.mean([r['return'] for r in results]),
                'std_return': np.std([r['return'] for r in results]),
                'mean_sharpe': np.mean([r['sharpe'] for r in results]),
                'mean_dd': np.mean([r['max_dd'] for r in results]),
                'mean_trades': np.mean([r['trades'] for r in results]),
                'consistency': np.sum([r['return'] > 0 for r in results]) / len(results) * 100,
                'all_folds': results
            }

            logger.info(f"\n📊 Walk-Forward Summary:")
            logger.info(f"   Mean Return: {summary['mean_return']:.2f}% ± {summary['std_return']:.2f}%")
            logger.info(f"   Mean Sharpe: {summary['mean_sharpe']:.2f}")
            logger.info(f"   Mean Drawdown: {summary['mean_dd']:.2f}%")
            logger.info(f"   Consistency: {summary['consistency']:.1f}% positive folds")

            return summary
        else:
            logger.warning("⚠️  No successful folds in walk-forward optimization")
            return {
                'mean_return': 0,
                'std_return': 0,
                'mean_sharpe': 0,
                'mean_dd': 0,
                'mean_trades': 0,
                'consistency': 0,
                'error': 'No successful folds'
            }
