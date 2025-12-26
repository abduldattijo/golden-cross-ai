# 📸 Insert All Images - Complete Guide

## Step 1: Save Your W&B Screenshots

I can see your W&B dashboard screenshots! Now save them to the project:

### Your Two W&B Screenshots:

**Screenshot 1 (Charts 7-12):** Shows metrics like:
- `dd_reduction`, `best_sharpe`, `best_return`
- `best_dd`, `baseline_sharpe`, `baseline_return`

**Screenshot 2 (Charts 1-6):** Shows metrics like:
- `wfo_mean_return`, `wfo_consistency`, `improvement`
- `filtered_sharpe`, `filtered_return`, `filtered_dd`

### Where to Save Them:

```bash
# Save your screenshots as:
wandb_screenshots/dashboard_metrics_1.png     # First screenshot (charts 7-12)
wandb_screenshots/dashboard_metrics_2.png     # Second screenshot (charts 1-6)
```

**How to save:**
1. Right-click on each screenshot image you uploaded
2. "Save Image As..."
3. Save to: `golden_cross_ai/wandb_screenshots/`
4. Name them: `dashboard_metrics_1.png` and `dashboard_metrics_2.png`

---

## Step 2: Run the Image Insertion Script

Once you've saved the W&B screenshots, run:

```bash
python insert_all_images.py
```

This will create: `Golden_Cross_AI_COMPLETE.docx` with ALL images inserted!

---

## What Gets Inserted Automatically

### ✅ Result Images from `results/` folder (5 images):
1. `equity_curves.png` - Portfolio performance comparison
2. `feature_importance.png` - ML feature weights
3. `model_comparison.png` - RF vs XGBoost vs NN
4. `sensitivity_analysis.png` - Threshold impact
5. `baseline_trading_signals.png` - Golden Cross signals

### ✅ W&B Screenshots from `wandb_screenshots/` folder (2 images):
1. `dashboard_metrics_1.png` - Performance metrics
2. `dashboard_metrics_2.png` - WFO and improvement metrics

### ⚠️ Still Need to Create (6 diagrams - optional):
- Architecture flowchart
- Project structure tree
- Walk-forward folds visualization
- Signal sparsity timeline
- Code workflow
- Comparison table

---

## Quick Start (If Screenshots Already Saved)

```bash
# If you've already saved the W&B screenshots:
python insert_all_images.py

# Output: Golden_Cross_AI_COMPLETE.docx (with 7 images!)
```

---

## Image Placement in Document

The script knows where each image goes:

| Image | Location in Article | Description |
|-------|-------------------|-------------|
| `equity_curves.png` | After backtest results | Portfolio vs baseline vs buy-hold |
| `feature_importance.png` | In feature engineering section | Bar chart of ML features |
| `model_comparison.png` | After model comparison table | RF vs XGBoost vs NN performance |
| `sensitivity_analysis.png` | After threshold analysis | Returns vs confidence threshold |
| `dashboard_metrics_1.png` | After results section | W&B charts: sharpe, return, dd |
| `dashboard_metrics_2.png` | After WFO section | W&B charts: wfo_return, consistency |
| `baseline_trading_signals.png` | In signals section | Price chart with crossovers |

---

## Troubleshooting

**Error: "Image not found"**
- Make sure you saved the W&B screenshots to `wandb_screenshots/`
- Check filenames match exactly: `dashboard_metrics_1.png`, `dashboard_metrics_2.png`

**Images look blurry:**
- Save W&B screenshots at full resolution
- In W&B dashboard, click "View fullscreen" before screenshotting

**Wrong images inserted:**
- Check filenames are correct
- Re-run: `python insert_all_images.py`

---

## Next Steps After Script Runs

Once you have `Golden_Cross_AI_COMPLETE.docx`:

1. ✅ Open the document
2. ✅ Verify all 7 images loaded correctly
3. ✅ Update metadata (GitHub username, social links)
4. ✅ Add remaining 6 diagrams (optional)
5. ✅ Final proofread
6. ✅ Export to PDF or publish to Medium/TDS

---

**Ready? Save your W&B screenshots and run the script!** 🚀
