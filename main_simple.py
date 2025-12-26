"""Main pipeline."""
import yaml
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

from data.loader import MarketData
from features.indicators import add_indicators
from strategy.golden_cross import GoldenCross
from ml.rf_filter import RandomForestFilter
from backtest.engine import BacktestEngine
from tracking.wandb_tracker import WandbTracker

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

def main():
    # Load config
    with open('config/config.yaml') as f:
        cfg = yaml.safe_load(f)

    print("\n" + "="*80)
    print("🚀 AI-ENHANCED GOLDEN CROSS TRADING SYSTEM")
    print("="*80 + "\n")

    # Initialize W&B
    tracker = WandbTracker(cfg['wandb']['project'], cfg['wandb']['enabled'])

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
    logger.info("Step 5/7: Training Random Forest filter...")
    ml_filter = RandomForestFilter(
        features=cfg['ml_filter']['features'],
        n_estimators=cfg['ml_filter']['n_estimators'],
        max_depth=cfg['ml_filter']['max_depth'],
        threshold=cfg['ml_filter']['confidence_threshold']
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

    baseline = engine.run(test, 'signal')
    baseline_metrics = engine.metrics(baseline)

    filtered = engine.run(test, 'filtered_signal')
    filtered_metrics = engine.metrics(filtered)

    logger.info("✅ Backtests complete\n")

    # Print results
    print("\n" + "="*80)
    print("📊 BACKTEST RESULTS")
    print("="*80 + "\n")

    print("📈 BASELINE (Golden Cross Only):")
    print(f"   Total Return:    {baseline_metrics['return']:>8.2f}%")
    print(f"   Sharpe Ratio:    {baseline_metrics['sharpe']:>8.2f}")
    print(f"   Max Drawdown:    {baseline_metrics['max_dd']:>8.2f}%")
    print(f"   Win Rate:        {baseline_metrics['win_rate']:>8.2f}%")
    print(f"   Total Trades:    {baseline_metrics['trades']:>8}")

    print("\n🤖 AI-FILTERED (With Random Forest):")
    print(f"   Total Return:    {filtered_metrics['return']:>8.2f}%")
    print(f"   Sharpe Ratio:    {filtered_metrics['sharpe']:>8.2f}")
    print(f"   Max Drawdown:    {filtered_metrics['max_dd']:>8.2f}%")
    print(f"   Win Rate:        {filtered_metrics['win_rate']:>8.2f}%")
    print(f"   Total Trades:    {filtered_metrics['trades']:>8}")

    print("\n💰 BUY & HOLD (SPY):")
    print(f"   Total Return:    {baseline_metrics['bh_return']:>8.2f}%")

    print("\n✨ IMPROVEMENT:")
    improvement = filtered_metrics['return'] - baseline_metrics['return']
    vs_bh = filtered_metrics['return'] - filtered_metrics['bh_return']
    print(f"   AI vs Baseline:  {improvement:>+8.2f}%")
    print(f"   AI vs Buy&Hold:  {vs_bh:>+8.2f}%")

    dd_improvement = ((baseline_metrics['max_dd'] - filtered_metrics['max_dd']) /
                     abs(baseline_metrics['max_dd']) * 100)
    print(f"   Drawdown Reduction: {dd_improvement:>5.1f}%")

    print("\n" + "="*80 + "\n")

    # Log to W&B
    tracker.log({
        'baseline_return': baseline_metrics['return'],
        'filtered_return': filtered_metrics['return'],
        'improvement': improvement
    })
    tracker.finish()

    logger.info("🎉 Pipeline complete!")

if __name__ == "__main__":
    main()
