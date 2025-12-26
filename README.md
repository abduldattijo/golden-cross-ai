# 🤖 Golden Cross AI: ML-Enhanced Trading Strategy

> **Supercharging the classic "Golden Cross" signal with Random Forest machine learning filters**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-grade algorithmic trading system that combines the proven Golden Cross strategy (50/200 SMA crossover) with machine learning risk filtering using Random Forest classifiers. Built with Python, scikit-learn, and Weights & Biases for experiment tracking.

## 📊 Key Features

- **Hybrid Architecture**: Classic technical analysis + ML risk management
- **Walk-Forward Validation**: Honest out-of-sample testing (not just backtests)
- **Production-Ready Code**: Modular design, error handling, retry logic, caching
- **Experiment Tracking**: Full integration with Weights & Biases
- **Realistic Backtesting**: Includes transaction costs, slippage, and proper position sizing
- **Honest Results**: Transparent reporting of both successes and failures

## 🎯 What Makes This Different

**Most "AI trading" tutorials:**
- Show only cherry-picked backtests
- Ignore transaction costs
- Use neural networks to predict prices (fragile, overfits easily)
- No out-of-sample validation

**This project:**
- ✅ Walk-forward optimization across 3 time periods
- ✅ 0.1% commission + 0.05% slippage per trade
- ✅ ML filters signals, doesn't generate them (interpretable, robust)
- ✅ Reports negative results honestly (see Results section)

## 🚀 Quick Start

### Prerequisites

```bash
Python 3.8+
pip
```

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/golden-cross-ai.git
cd golden-cross-ai

# Install dependencies
pip install -r requirements.txt

# Run the full pipeline
python main.py --advanced
```

### Basic Usage

```python
from data.loader import MarketData
from strategy.golden_cross import GoldenCross
from ml.models import MultiModelFilter

# Load SPY data
data = MarketData('SPY', '2015-01-01', '2024-12-01')
df = data.load()

# Generate Golden Cross signals
strategy = GoldenCross(short=50, long=200)
df = strategy.generate_signals(df)

# Apply ML filter
ml_filter = MultiModelFilter(features=['rsi', 'atr', 'bb_width', 'volume_ratio', 'returns_volatility'])
importances = ml_filter.train(df)
df = ml_filter.filter_signals(df)
```

## 📁 Project Structure

```
golden_cross_ai/
├── config/
│   └── config.yaml          # All parameters in one place
├── data/
│   └── loader.py            # Market data with retry logic
├── features/
│   └── indicators.py        # Technical indicators (RSI, ATR, BB)
├── strategy/
│   └── golden_cross.py      # 50/200 SMA crossover logic
├── ml/
│   ├── models.py            # Random Forest, XGBoost, Neural Net
│   └── analysis.py          # Walk-forward optimization
├── backtest/
│   └── engine.py            # Backtesting with realistic costs
├── visualization/
│   └── plots.py             # All charts and graphs
├── tracking/
│   └── wandb_tracker.py     # W&B experiment logging
├── main.py                  # Pipeline orchestration
└── README.md                # This file
```

## 📈 Results (Honest Edition)

### Backtest (2015-2024 SPY)

```
📈 BASELINE (Golden Cross Only):
   Total Return:       52.33%
   Sharpe Ratio:        1.75
   Max Drawdown:       -9.97%

🤖 AI-FILTERED:
   Total Return:       52.33%  (same - only 1 signal in test period)
   Sharpe Ratio:        1.75
   Max Drawdown:       -9.97%

💰 BUY & HOLD (SPY):
   Total Return:       73.40%
```

### Walk-Forward Validation (The Reality Check)

```
🔄 WALK-FORWARD VALIDATION (3-Fold Time-Series CV):

  Fold 1: Train 2015-2021 → Test 2021-2022
    Return:  -3.28%
    Sharpe:  -0.30

  Fold 2: Train 2015-2022 → Test 2023 H1
    Return:   0.00%  (no signals generated)

  Fold 3: Train 2015-2023 → Test 2024 H2
    Return:   0.00%  (no signals generated)

📊 Summary:
   Mean Return:        -1.09% ± 1.55%
   Consistency:          0% positive folds
```

**Translation:** The strategy that showed +52% in backtests averaged **-1% across out-of-sample periods**. This is a cautionary tale about overfitting.

## 🧠 What We Learned

### 1. Sparse Signals Are a Problem
- Golden Cross generated only **7 crossovers in 10 years** (0.7/year)
- Can't train meaningful ML models on 7 examples
- This isn't a failure of implementation—it's a fundamental limitation

### 2. High Accuracy ≠ Profitability
- XGBoost achieved 92.1% training accuracy
- Same returns as simpler Random Forest
- **Lesson:** High accuracy can be a red flag for overfitting in trading

### 3. Walk-Forward Validation Is Critical
- Backtest: +52.33%
- Walk-forward: -1.09%
- **53-point gap** = cost of overfitting
- Always test on truly unseen data

### 4. ML Became a Risk Filter, Not a Return Enhancer
- Feature importance: 57% weight on volatility metrics
- Model learned to avoid risk, not find alpha
- Useful insight, but didn't improve returns

## 🛠️ Key Technical Decisions

### Anti-Overfitting Safeguards
```python
RandomForestClassifier(
    max_depth=5,              # Shallow trees
    min_samples_split=20,     # Need ≥20 samples to split
    min_samples_leaf=10,      # Each leaf needs ≥10 samples
    class_weight='balanced'   # Handle imbalanced data
)
```

### Realistic Transaction Costs
```python
BacktestEngine(
    commission=0.001,   # 0.1% per trade
    slippage=0.0005     # 0.05% price impact
)
```

### Feature Engineering (No Redundancy)
- RSI → Momentum
- ATR → Volatility
- Bollinger Band Width → Market regime
- Volume Ratio → Conviction
- Returns Volatility → Stability

**What's NOT included:** MACD, Stochastic, Williams %R (all correlate with RSI)

## 📊 Visualization

The system generates:
- Equity curves (baseline vs. AI-filtered vs. buy-hold)
- Feature importance charts
- Model comparison (Random Forest vs. XGBoost vs. Neural Net)
- Sensitivity analysis (returns vs. confidence threshold)
- Trading signal plots

## 🔬 Experiment Tracking

All runs are logged to Weights & Biases:

```bash
# View experiments
wandb login
python main.py --advanced
```

Project dashboard: [https://wandb.ai/wb-authors/golden-cross-ai](https://wandb.ai/wb-authors/golden-cross-ai)

## 🧪 Running Tests

```bash
# Full pipeline with walk-forward validation
python main.py --advanced

# Quick backtest only
python main.py

# Custom parameters
python main.py --ticker SPY --start 2015-01-01 --end 2024-12-01
```

## 📚 Dependencies

```
pandas>=1.5.0
numpy>=1.23.0
yfinance>=0.2.0
scikit-learn>=1.2.0
xgboost>=1.7.0
matplotlib>=3.6.0
seaborn>=0.12.0
wandb>=0.13.0
python-dotenv>=0.21.0
pyyaml>=6.0
```

## 🤝 Contributing

Contributions welcome! This is an educational project demonstrating production-grade trading system architecture.

**Ideas for improvement:**
- Try faster signals (20/50 SMA instead of 50/200)
- Add trend strength features (ADX, Directional Movement)
- Ensemble multiple strategies
- Reinforcement learning for position sizing
- Real broker integration (Alpaca, Interactive Brokers)

## 📖 Related Resources

- [Quantopian Lectures](https://github.com/quantopian/research_public) (archived, still valuable)
- [QuantConnect](https://www.quantconnect.com/) (C# and Python backtesting platform)
- *Advances in Financial Machine Learning* by Marcos López de Prado
- *Evidence-Based Technical Analysis* by David Aronson

## ⚠️ Disclaimer

**This is educational software demonstrating algorithmic trading concepts. NOT FINANCIAL ADVICE.**

- Past performance does not guarantee future results
- Trading involves substantial risk of loss
- Don't trade money you can't afford to lose
- Always do your own research
- Consider consulting a financial advisor

## 📝 License

MIT License - See [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

Thanks to the quantitative finance community for promoting transparent research over hype. Special mention to Marcos López de Prado for *Advances in Financial Machine Learning*, which influenced this project's approach to proper backtesting.

---

**If you found this honest approach to quant research valuable, consider starring the repo ⭐**

Let's raise the bar for algorithmic trading education together.
