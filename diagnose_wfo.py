"""Diagnostic script to investigate WFO failure."""
import yaml
import pandas as pd
import numpy as np
from data.loader import MarketData
from features.indicators import add_indicators
from strategy.golden_cross import GoldenCross

# Load config
with open('config/config.yaml') as f:
    cfg = yaml.safe_load(f)

# Load data
print("Loading data...")
data = MarketData(cfg['data']['ticker'], cfg['data']['start_date'], cfg['data']['end_date'])
df = data.load()
df = add_indicators(df)

print(f"\n{'='*80}")
print("DATA OVERVIEW")
print(f"{'='*80}")
print(f"Total bars: {len(df)}")
print(f"Date range: {df.index[0]} to {df.index[-1]}")
print(f"Days span: {(df.index[-1] - df.index[0]).days} days")
print(f"Avg bars per year: {len(df) / ((df.index[-1] - df.index[0]).days / 365):.1f}")

# Generate signals
strategy = GoldenCross(cfg['strategy']['sma_short'], cfg['strategy']['sma_long'])
df = strategy.generate_signals(df)

print(f"\n{'='*80}")
print("SIGNAL OVERVIEW")
print(f"{'='*80}")
crossovers = df[df['position'] != 0]
print(f"Total crossovers: {len(crossovers)}")
print(f"Crossovers per year: {len(crossovers) / ((df.index[-1] - df.index[0]).days / 365):.1f}")

if len(crossovers) > 0:
    print(f"\nFirst 10 crossovers:")
    print(crossovers[['position']].head(10))

# Simulate WFO splits
print(f"\n{'='*80}")
print("WALK-FORWARD SPLITS ANALYSIS")
print(f"{'='*80}")

n_splits = 5
train_size = 0.6
total_len = len(df)
test_size = (1 - train_size) / n_splits

print(f"Train size: {train_size*100:.1f}%")
print(f"Test size per fold: {test_size*100:.1f}% ({int(total_len * test_size)} bars)")

for i in range(n_splits):
    train_start = 0
    train_end = int(total_len * (train_size + i * test_size))
    test_start = train_end
    test_end = int(total_len * (train_size + (i + 1) * test_size))

    if test_start >= total_len or test_end > total_len:
        print(f"\nFold {i+1}: SKIPPED (out of bounds)")
        continue

    train = df.iloc[train_start:train_end]
    test = df.iloc[test_start:test_end]

    # Count crossovers in test period
    test_crossovers = test[test['position'] != 0]

    print(f"\nFold {i+1}:")
    print(f"  Train: {len(train)} bars ({train.index[0]} to {train.index[-1]})")
    print(f"  Test:  {len(test)} bars ({test.index[0]} to {test.index[-1]})")
    print(f"  Test crossovers: {len(test_crossovers)}")

    if len(test_crossovers) > 0:
        print(f"  Crossover dates: {list(test_crossovers.index)}")
        print(f"  Crossover types: {list(test_crossovers['position'].values)}")

print(f"\n{'='*80}")
print("ROOT CAUSE ANALYSIS")
print(f"{'='*80}")

# Check if issue is:
# 1. Too few bars per split?
avg_test_bars = total_len * test_size
print(f"\n1. Test period size:")
print(f"   Average test bars: {avg_test_bars:.0f}")
print(f"   Is this enough? {'✅ YES' if avg_test_bars > 100 else '❌ NO (need >100 bars)'}")

# 2. Too few crossovers?
crossovers_per_fold = len(crossovers) / n_splits
print(f"\n2. Crossover frequency:")
print(f"   Expected crossovers per fold: {crossovers_per_fold:.1f}")
print(f"   Is this enough? {'✅ YES' if crossovers_per_fold >= 2 else '❌ NO (need ≥2 for buy-sell cycle)'}")

# 3. Are crossovers evenly distributed?
fold_size = total_len // n_splits
crossover_distribution = []
for i in range(n_splits):
    fold_start = i * fold_size
    fold_end = (i + 1) * fold_size if i < n_splits - 1 else total_len
    fold_crossovers = len(df.iloc[fold_start:fold_end][df.iloc[fold_start:fold_end]['position'] != 0])
    crossover_distribution.append(fold_crossovers)

print(f"\n3. Crossover distribution:")
for i, count in enumerate(crossover_distribution):
    print(f"   Fold {i+1}: {count} crossovers")
print(f"   Distribution variance: {np.std(crossover_distribution):.2f}")
print(f"   Is balanced? {'✅ YES' if np.std(crossover_distribution) < 2 else '❌ NO (high variance)'}")

print(f"\n{'='*80}")
print("RECOMMENDATIONS")
print(f"{'='*80}")

if avg_test_bars < 100:
    print("\n⚠️  Test periods are too short!")
    print("   → Reduce n_splits from 5 to 3")

if crossovers_per_fold < 2:
    print("\n⚠️  Too few crossovers per test period!")
    print("   → Use faster SMAs (e.g., 20/50 instead of 50/200)")
    print("   → Or increase data range to include more years")

if np.std(crossover_distribution) > 2:
    print("\n⚠️  Crossovers not evenly distributed!")
    print("   → This is normal for trend-following strategies")
    print("   → Results may vary significantly between folds")

print()
