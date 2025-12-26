"""Main pipeline - AI-Enhanced Golden Cross Trading System with Advanced Features."""
import yaml
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv
import warnings
warnings.filterwarnings('ignore')

# Load environment variables
load_dotenv()

from data.loader import MarketData
from features.indicators import add_indicators
from strategy.golden_cross import GoldenCross
from ml.models import MultiModelFilter
from ml.analysis import SensitivityAnalyzer, WalkForwardOptimizer
from backtest.engine import BacktestEngine
from tracking.wandb_tracker import WandbTracker
from visualization.plots import TradingVisualizer

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def run_simple_backtest(cfg, tracker):
    """Run simple backtest with one model."""
    print("\n" + "="*80)
    print("🚀 AI-ENHANCED GOLDEN CROSS TRADING SYSTEM")
    print("="*80 + "\n")

    # Step 1: Load data
    logger.info("Step 1/7: Loading market data...")
    data = MarketData(cfg['data']['ticker'], cfg['data']['start_date'], cfg['data']['end_date'])
    df = data.load()
    logger.info(f"✅ Loaded {len(df)} bars\n")

    # Step 2: Add indicators
    logger.info("Step 2/7: Calculating technical indicators...")
    df = add_indicators(df)
    logger.info(f"✅ Added indicators\n")

    # Step 3: Split data
    split_idx = int(len(df) * cfg['data']['train_split'])
    train = df.iloc[:split_idx].copy()
    test = df.iloc[split_idx:].copy()
    logger.info(f"Step 3/7: Split data | Train: {len(train)} | Test: {len(test)}\n")

    # Step 4: Generate signals
    logger.info("Step 4/7: Generating Golden Cross signals...")
    strategy = GoldenCross(cfg['strategy']['sma_short'], cfg['strategy']['sma_long'])
    train = strategy.generate_signals(train)
    test = strategy.generate_signals(test)
    logger.info("✅ Signals generated\n")

    # Step 5: Train ML filter
    logger.info("Step 5/7: Training ML model...")
    ml_filter = MultiModelFilter(
        features=cfg['ml_filter']['features'],
        model_type='random_forest',
        threshold=cfg['ml_filter']['confidence_threshold'],
        n_estimators=cfg['ml_filter']['n_estimators'],
        max_depth=cfg['ml_filter']['max_depth']
    )
    importances = ml_filter.train(train)
    logger.info("✅ Model trained\n")

    # Step 6: Apply filter
    logger.info("Step 6/7: Applying ML filter to test data...")
    test = ml_filter.filter_signals(test)
    logger.info("✅ Signals filtered\n")

    # Step 7: Backtest
    logger.info("Step 7/7: Running backtests...")
    engine = BacktestEngine(
        capital=cfg['backtest']['initial_capital'],
        commission=cfg['backtest']['commission'],
        slippage=cfg['backtest']['slippage']
    )

    baseline = engine.run(test.copy(), 'signal')
    baseline_metrics = engine.metrics(baseline)

    filtered = engine.run(test.copy(), 'filtered_signal')
    filtered_metrics = engine.metrics(filtered)

    logger.info("✅ Backtests complete\n")

    # Print results
    print_results(baseline_metrics, filtered_metrics)

    # Log to W&B
    tracker.log({
        'baseline_return': baseline_metrics['return'],
        'filtered_return': filtered_metrics['return'],
        'improvement': filtered_metrics['return'] - baseline_metrics['return'],
        'baseline_sharpe': baseline_metrics['sharpe'],
        'filtered_sharpe': filtered_metrics['sharpe'],
        'baseline_dd': baseline_metrics['max_dd'],
        'filtered_dd': filtered_metrics['max_dd']
    })

    return baseline, filtered, importances


def run_advanced_analysis(cfg, tracker):
    """Run advanced analysis with multiple models and optimizations."""
    print("\n" + "="*80)
    print("🚀 AI-ENHANCED GOLDEN CROSS - ADVANCED ANALYSIS MODE")
    print("="*80 + "\n")

    # Load data
    logger.info("📊 Loading and preparing data...")
    data = MarketData(cfg['data']['ticker'], cfg['data']['start_date'], cfg['data']['end_date'])
    df = data.load()
    df = add_indicators(df)

    split_idx = int(len(df) * cfg['data']['train_split'])
    train = df.iloc[:split_idx].copy()
    test = df.iloc[split_idx:].copy()

    # Generate signals
    strategy = GoldenCross(cfg['strategy']['sma_short'], cfg['strategy']['sma_long'])
    train = strategy.generate_signals(train)
    test = strategy.generate_signals(test)

    logger.info(f"✅ Data prepared: {len(train)} train, {len(test)} test bars\n")

    # Initialize backtest engine
    engine = BacktestEngine(
        capital=cfg['backtest']['initial_capital'],
        commission=cfg['backtest']['commission'],
        slippage=cfg['backtest']['slippage']
    )

    # Baseline
    baseline = engine.run(test.copy(), 'signal')
    baseline_metrics = engine.metrics(baseline)

    # 1. Compare Multiple Models
    logger.info("="*80)
    logger.info("🤖 ANALYSIS 1: Multiple ML Models Comparison")
    logger.info("="*80)

    models_to_test = ['random_forest', 'xgboost', 'neural_network']
    model_results = {}

    for model_type in models_to_test:
        try:
            logger.info(f"\n  Testing {model_type.upper()}...")

            ml_filter = MultiModelFilter(
                features=cfg['ml_filter']['features'],
                model_type=model_type,
                threshold=cfg['ml_filter']['confidence_threshold'],
                n_estimators=cfg['ml_filter']['n_estimators'],
                max_depth=cfg['ml_filter']['max_depth']
            )

            ml_filter.train(train.copy())
            test_filtered = ml_filter.filter_signals(test.copy())
            result = engine.run(test_filtered, 'filtered_signal')
            metrics = engine.metrics(result)

            model_results[model_type] = {
                'df': result,
                'metrics': metrics,
                'model': ml_filter
            }

            logger.info(f"    Return: {metrics['return']:.2f}%, Sharpe: {metrics['sharpe']:.2f}, "
                       f"DD: {metrics['max_dd']:.2f}%")

        except Exception as e:
            logger.warning(f"    ⚠️  {model_type} failed: {str(e)}")

    # 2. Sensitivity Analysis
    logger.info("\n" + "="*80)
    logger.info("🔬 ANALYSIS 2: Parameter Sensitivity Analysis")
    logger.info("="*80)

    thresholds = [0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75]
    analyzer = SensitivityAnalyzer(cfg['ml_filter']['features'], 'random_forest')
    sensitivity_results = analyzer.run_analysis(train.copy(), test.copy(), thresholds, engine)

    # 3. Walk-Forward Optimization
    logger.info("\n" + "="*80)
    logger.info("🔄 ANALYSIS 3: Walk-Forward Optimization")
    logger.info("="*80)

    optimizer = WalkForwardOptimizer(
        features=cfg['ml_filter']['features'],
        model_type='random_forest',
        threshold=cfg['ml_filter']['confidence_threshold']
    )
    wfo_results = optimizer.run_optimization(df.copy(), strategy, n_splits=3, engine=engine)

    # Create visualizations
    logger.info("\n" + "="*80)
    logger.info("📊 Generating Visualizations...")
    logger.info("="*80 + "\n")

    viz = TradingVisualizer(output_dir='results')

    # Best model selection: prioritize drawdown reduction + sharpe
    def model_score(m):
        metrics = model_results[m]['metrics']
        # Calculate drawdown improvement (less negative is better)
        # Reduction = how much we reduced the absolute drawdown
        dd_reduction = abs(baseline_metrics['max_dd']) - abs(metrics['max_dd'])
        # Composite score: 60% weight on DD reduction, 40% on Sharpe
        # Normalize DD reduction to 0-1 scale (10% reduction = 0.5 score)
        dd_score = max(0, dd_reduction / 20.0)  # Positive is better
        sharpe_score = max(0, metrics['sharpe']) / 2.0  # Normalize sharpe
        return 0.6 * dd_score + 0.4 * sharpe_score

    best_model = max(model_results.keys(), key=model_score)
    best_result = model_results[best_model]

    logger.info(f"\n🏆 Best Model Selected: {best_model.upper()}")
    logger.info(f"   Selection Score: {model_score(best_model):.3f}")
    logger.info(f"   (60% DD reduction + 40% Sharpe)\n")

    viz.plot_equity_curves(baseline, best_result['df'])
    viz.plot_signals(test, 'signal', title='Baseline Trading Signals')
    viz.plot_signals(best_result['df'], 'filtered_signal', title='AI-Filtered Trading Signals')
    viz.plot_model_comparison(model_results)
    viz.plot_sensitivity_analysis(sensitivity_results)

    if hasattr(best_result['model'].model, 'feature_importances_'):
        importances = best_result['model'].train(train.copy())
        if importances is not None:
            viz.plot_feature_importance(importances)

    viz.close_all()

    # Print comprehensive results
    print("\n" + "="*80)
    print("📊 COMPREHENSIVE RESULTS")
    print("="*80 + "\n")

    print("📈 BASELINE (Golden Cross Only):")
    print_metrics(baseline_metrics)

    print(f"\n🤖 BEST AI MODEL ({best_model.upper()}):")
    print_metrics(best_result['metrics'])

    print(f"\n💰 BUY & HOLD (SPY):")
    print(f"   Total Return:    {baseline_metrics['bh_return']:>8.2f}%")

    improvement = best_result['metrics']['return'] - baseline_metrics['return']
    dd_improvement = ((baseline_metrics['max_dd'] - best_result['metrics']['max_dd']) /
                     abs(baseline_metrics['max_dd']) * 100 if baseline_metrics['max_dd'] != 0 else 0)

    print("\n✨ IMPROVEMENT:")
    print(f"   AI vs Baseline:  {improvement:>+8.2f}%")
    print(f"   Drawdown Reduction: {dd_improvement:>5.1f}%")

    # Walk-forward summary
    if 'mean_return' in wfo_results:
        print("\n🔄 WALK-FORWARD VALIDATION:")
        print(f"   Mean Return:     {wfo_results['mean_return']:>8.2f}% ± {wfo_results['std_return']:.2f}%")
        print(f"   Mean Sharpe:     {wfo_results['mean_sharpe']:>8.2f}")
        print(f"   Consistency:     {wfo_results['consistency']:>8.1f}% positive")

    print("\n" + "="*80 + "\n")

    # Log to W&B
    tracker.log({
        'baseline_return': baseline_metrics['return'],
        'best_model': best_model,
        'best_return': best_result['metrics']['return'],
        'best_sharpe': best_result['metrics']['sharpe'],
        'best_dd': best_result['metrics']['max_dd'],
        'improvement': improvement,
        'dd_reduction': dd_improvement,
        'wfo_mean_return': wfo_results.get('mean_return', 0),
        'wfo_consistency': wfo_results.get('consistency', 0)
    })

    return model_results, sensitivity_results, wfo_results


def print_metrics(metrics):
    """Print metrics in formatted table."""
    print(f"   Total Return:    {metrics['return']:>8.2f}%")
    print(f"   Sharpe Ratio:    {metrics['sharpe']:>8.2f}")
    print(f"   Max Drawdown:    {metrics['max_dd']:>8.2f}%")
    print(f"   Win Rate:        {metrics['win_rate']:>8.2f}%")
    print(f"   Total Trades:    {metrics['trades']:>8}")


def print_results(baseline_metrics, filtered_metrics):
    """Print simple backtest results."""
    print("\n" + "="*80)
    print("📊 BACKTEST RESULTS")
    print("="*80 + "\n")

    print("📈 BASELINE (Golden Cross Only):")
    print_metrics(baseline_metrics)

    print("\n🤖 AI-FILTERED (With Random Forest):")
    print_metrics(filtered_metrics)

    print("\n💰 BUY & HOLD (SPY):")
    print(f"   Total Return:    {baseline_metrics['bh_return']:>8.2f}%")

    print("\n✨ IMPROVEMENT:")
    improvement = filtered_metrics['return'] - baseline_metrics['return']
    vs_bh = filtered_metrics['return'] - filtered_metrics['bh_return']
    print(f"   AI vs Baseline:  {improvement:>+8.2f}%")
    print(f"   AI vs Buy&Hold:  {vs_bh:>+8.2f}%")

    dd_improvement = ((baseline_metrics['max_dd'] - filtered_metrics['max_dd']) /
                     abs(baseline_metrics['max_dd']) * 100 if baseline_metrics['max_dd'] != 0 else 0)
    print(f"   Drawdown Reduction: {dd_improvement:>5.1f}%")

    print("\n" + "="*80 + "\n")


def main():
    # Load config
    with open('config/config.yaml') as f:
        cfg = yaml.safe_load(f)

    # Initialize W&B
    tracker = WandbTracker(cfg['wandb']['project'], cfg['wandb']['enabled'])

    # Check for advanced mode flag
    import sys
    advanced_mode = '--advanced' in sys.argv or '-a' in sys.argv

    try:
        if advanced_mode:
            run_advanced_analysis(cfg, tracker)
        else:
            run_simple_backtest(cfg, tracker)

        logger.info("🎉 Pipeline complete!")

    except Exception as e:
        logger.error(f"❌ Pipeline failed: {str(e)}", exc_info=True)
        raise
    finally:
        tracker.finish()


if __name__ == "__main__":
    main()
