"""Detailed diagnostic - check ML filtering and backtest behavior."""
import yaml
import pandas as pd
import numpy as np
from data.loader import MarketData
from features.indicators import add_indicators
from strategy.golden_cross import GoldenCross
from ml.models import MultiModelFilter
from backtest.engine import BacktestEngine

# Load config
with open('config/config.yaml') as f:
    cfg = yaml.safe_load(f)

# Load and prepare data
data = MarketData(cfg['data']['ticker'], cfg['data']['start_date'], cfg['data']['end_date'])
df = data.load()
df = add_indicators(df)
strategy = GoldenCross(cfg['strategy']['sma_short'], cfg['strategy']['sma_long'])
df = strategy.generate_signals(df)

# Simulate one WFO fold in detail
print(f"\n{'='*80}")
print("DETAILED FOLD 2 ANALYSIS (has 2 crossovers)")
print(f"{'='*80}")

n_splits = 5
train_size = 0.6
total_len = len(df)
test_size = (1 - train_size) / n_splits

# Fold 2 (i=1)
i = 1
train_end = int(total_len * (train_size + i * test_size))
test_start = train_end
test_end = int(total_len * (train_size + (i + 1) * test_size))

train = df.iloc[:train_end].copy()
test = df.iloc[test_start:test_end].copy()

print(f"\nTest period: {test.index[0]} to {test.index[-1]}")
print(f"Test bars: {len(test)}")

# Show signal status
test_signals = test[test['position'] != 0]
print(f"\nCrossovers in test period: {len(test_signals)}")
for idx, row in test_signals.iterrows():
    signal_type = "BUY (1→)" if row['position'] > 0 else "SELL (0←)"
    print(f"  {idx}: {signal_type}")

# Check what signal state we START with
print(f"\nSignal at start of test: {test['signal'].iloc[0]}")
print(f"Signal at end of test: {test['signal'].iloc[-1]}")

# Run baseline backtest
print(f"\n{'='*80}")
print("BASELINE BACKTEST (no ML filter)")
print(f"{'='*80}")

engine = BacktestEngine(capital=100000, commission=0.001, slippage=0.0005)
baseline_result = engine.run(test.copy(), 'signal')
baseline_metrics = engine.metrics(baseline_result)

print(f"Return: {baseline_metrics['return']:.2f}%")
print(f"Sharpe: {baseline_metrics['sharpe']:.2f}")
print(f"Max DD: {baseline_metrics['max_dd']:.2f}%")
print(f"Trades: {baseline_metrics['trades']}")

# Show portfolio state at key points
print(f"\nPortfolio evolution:")
print(f"  Start: ${baseline_result['portfolio'].iloc[0]:,.2f}")
print(f"  End:   ${baseline_result['portfolio'].iloc[-1]:,.2f}")

# Train ML model
print(f"\n{'='*80}")
print("ML FILTERING ANALYSIS")
print(f"{'='*80}")

ml_filter = MultiModelFilter(
    features=cfg['ml_filter']['features'],
    model_type='random_forest',
    threshold=cfg['ml_filter']['confidence_threshold']
)

print(f"\nTraining on {len(train)} bars...")
ml_filter.train(train)

# Apply filter
test_filtered = ml_filter.filter_signals(test.copy())

# Count filtered signals
original_crosses = (test['position'] != 0).sum()
filtered_crosses = (test_filtered['filtered_signal'].diff() != 0).sum() - 1  # -1 for initial state

print(f"\nSignal filtering:")
print(f"  Original crossovers: {original_crosses}")
print(f"  After ML filter: {filtered_crosses}")

# Show what got filtered
test_filtered_signals = test_filtered[test_filtered['position'] != 0].copy()
test_filtered_signals['ml_passed'] = test_filtered_signals.apply(
    lambda row: 'PASSED ✅' if row['filtered_signal'] != 0 else 'FILTERED ❌',
    axis=1
)

if len(test_filtered_signals) > 0:
    print(f"\nCrossover filter results:")
    for idx, row in test_filtered_signals.iterrows():
        signal_type = "BUY" if row['position'] > 0 else "SELL"
        print(f"  {idx}: {signal_type} - {row['ml_passed']}")

# Run filtered backtest
print(f"\n{'='*80}")
print("ML-FILTERED BACKTEST")
print(f"{'='*80}")

filtered_result = engine.run(test_filtered, 'filtered_signal')
filtered_metrics = engine.metrics(filtered_result)

print(f"Return: {filtered_metrics['return']:.2f}%")
print(f"Sharpe: {filtered_metrics['sharpe']:.2f}")
print(f"Max DD: {filtered_metrics['max_dd']:.2f}%")
print(f"Trades: {filtered_metrics['trades']}")

print(f"\nPortfolio evolution:")
print(f"  Start: ${filtered_result['portfolio'].iloc[0]:,.2f}")
print(f"  End:   ${filtered_result['portfolio'].iloc[-1]:,.2f}")

# Check if we're stuck in a position
print(f"\nFiltered signal at start: {test_filtered['filtered_signal'].iloc[0]}")
print(f"Filtered signal at end: {test_filtered['filtered_signal'].iloc[-1]}")

# ROOT CAUSE SUMMARY
print(f"\n{'='*80}")
print("ROOT CAUSE DIAGNOSIS")
print(f"{'='*80}")

issues = []

if filtered_crosses == 0:
    issues.append("❌ ML filter removed ALL crossovers in test period")

if test['signal'].iloc[-1] == 1 and filtered_result['portfolio'].iloc[-1] != 100000:
    issues.append("❌ Ended test period in LONG position (not closed out)")

if test['signal'].iloc[0] == 0 and test_signals.iloc[0]['position'] < 0:
    issues.append("❌ Test starts OUT of market, first crossover is SELL (does nothing)")

if filtered_crosses < 2:
    issues.append("❌ Incomplete trading cycle (need BUY then SELL for profit)")

if len(issues) == 0:
    print("\n✅ No obvious issues detected")
else:
    print()
    for issue in issues:
        print(f"  {issue}")

print(f"\n💡 SOLUTIONS:")
print(f"  1. Force position close at end of test period")
print(f"  2. Adjust ML threshold to allow more signals through")
print(f"  3. Ensure test periods start/end at neutral positions")
print(f"  4. Use longer test periods with more crossovers")
print()
