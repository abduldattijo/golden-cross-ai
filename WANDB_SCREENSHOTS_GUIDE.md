# Weights & Biases Screenshots Guide 📊

## Quick Access to Your W&B Dashboard

Your latest run is here:
**https://wandb.ai/wb-authors/golden-cross-ai/runs/s1ty27v6**

Project overview:
**https://wandb.ai/wb-authors/golden-cross-ai**

---

## Screenshots Needed (6 Total)

### 1. **W&B Dashboard Overview** 📊
**Location in article:** After "Results: When 52% Becomes -1%" section

**What to capture:**
- Go to: https://wandb.ai/wb-authors/golden-cross-ai
- You'll see the project workspace with all runs
- Capture: Table showing all runs with key metrics (return, sharpe, drawdown, model type)

**How to screenshot:**
1. Navigate to the project page
2. Make sure the runs table is visible
3. Include columns: Name, Model, Return, Sharpe, Max DD, WFO Mean Return
4. Screenshot the full table (Cmd+Shift+4 on Mac, Win+Shift+S on Windows)

**Why it matters:** Shows readers the reproducible experiment tracking and multiple runs

---

### 2. **W&B Run Comparison - WFO Folds** 📈
**Location in article:** After "Walk-Forward Validation: The Reality Check" section

**What to capture:**
- Click on "Charts" or "Compare Runs"
- Select your 3 walk-forward folds if they're separate runs
- Show: Mean Return, Mean Sharpe, Consistency metrics across folds
- Or: Show the summary table with fold-by-fold results

**How to screenshot:**
1. Go to Workspace → Select multiple runs (if you ran WFO as separate runs)
2. Or show the summary table from a single run showing all fold results
3. Capture the comparison chart/table

**Why it matters:** Visually demonstrates the -1.09% WFO result vs 52% backtest

---

### 3. **W&B Charts - Model Comparison** 📊
**Location in article:** After "Model Comparison: When More Complexity Doesn't Help" section

**What to capture:**
- Chart comparing Random Forest vs XGBoost vs Neural Network
- Metrics: Training Accuracy, Test Return, Test Sharpe
- Ideally a bar chart or grouped comparison

**How to screenshot:**
1. Go to your run page
2. Scroll to Charts section
3. Look for "model_comparison" or create a custom chart comparing the 3 models
4. Screenshot the chart

**Why it matters:** Shows XGBoost's 92% accuracy didn't translate to better returns

---

### 4. **W&B Run History - Training Metrics** 📈
**Location in article:** In "Experiment Tracking with W&B" section (before conclusion)

**What to capture:**
- Time-series charts showing metrics during training
- Could include: accuracy over iterations, loss curves, etc.
- Even if it's just one training run, it shows the logging in action

**How to screenshot:**
1. Click on a specific run
2. Go to "Charts" or "Metrics" tab
3. Capture the training progression graphs
4. Include 2-3 key metrics (accuracy, precision, recall)

**Why it matters:** Demonstrates real-time experiment tracking

---

### 5. **W&B System Metrics** 💻
**Location in article:** In "Experiment Tracking with W&B" section

**What to capture:**
- System resources (CPU, Memory, GPU if used)
- Shows that backtest ran efficiently
- Usually found under "System" tab in a run

**How to screenshot:**
1. Open a run details page
2. Click "System" tab
3. Capture CPU/Memory usage graphs

**Why it matters:** Shows production-grade monitoring of resource usage

---

### 6. **W&B Summary Table** 📋
**Location in article:** In "Experiment Tracking with W&B" section

**What to capture:**
- The summary metrics table from your best run
- Shows all final metrics: baseline_return, best_return, best_sharpe, wfo_mean_return, etc.
- This is the key results summary

**How to screenshot:**
1. Go to run: https://wandb.ai/wb-authors/golden-cross-ai/runs/s1ty27v6
2. Look for "Summary" section (usually right sidebar or overview tab)
3. Capture the metrics table showing:
   - baseline_return: 52.32914
   - best_return: 52.32914
   - best_sharpe: 1.74539
   - wfo_mean_return: -1.09476
   - wfo_consistency: 0

**Why it matters:** Single source of truth for all key results

---

## Step-by-Step: Capturing W&B Screenshots

### Method 1: Using W&B Web Interface (Easiest)

1. **Login to W&B:**
   ```
   Go to: https://wandb.ai/wb-authors/golden-cross-ai
   ```

2. **For Project Overview:**
   - You'll land on the workspace
   - See all runs in a table
   - Screenshot this entire view

3. **For Individual Run Details:**
   - Click on run name: "hopeful-tree-16" or similar
   - Navigate through tabs: Overview, Charts, System, Files
   - Screenshot relevant sections

4. **For Charts:**
   - In the run page, go to "Charts" tab
   - Each chart can be screenshotted individually
   - Use the "📷 Download" button in W&B to get high-res images

5. **For Comparisons:**
   - Select multiple runs (checkboxes)
   - Click "Compare" button
   - Screenshot the comparison view

### Method 2: Download Directly from W&B (Better Quality)

Many charts in W&B have a download button:
- Hover over a chart
- Look for "⋮" menu or "📷" icon in top-right
- Click → "Download as PNG"
- Higher resolution than screenshots!

---

## Screenshot Specifications

**For best quality:**
- Resolution: At least 1920x1080 (full screen)
- Format: PNG (better than JPEG for charts/text)
- Crop: Remove browser chrome, keep only content
- Scale: Make sure text is readable

**On Mac:**
- Cmd + Shift + 4: Select area to screenshot
- Cmd + Shift + 4, then Space: Screenshot entire window

**On Windows:**
- Win + Shift + S: Snipping tool
- Or use Snip & Sketch

---

## Quick Checklist

Before capturing screenshots:

- [ ] Logged into W&B (https://wandb.ai)
- [ ] Navigated to golden-cross-ai project
- [ ] Can see your runs (hopeful-tree-16, etc.)
- [ ] Charts are loading properly
- [ ] System metrics are visible

Screenshots to capture:

- [ ] 1. Project workspace table (all runs overview)
- [ ] 2. WFO fold comparison (showing -1.09% result)
- [ ] 3. Model comparison chart (RF vs XGBoost vs NN)
- [ ] 4. Training metrics over time
- [ ] 5. System resource usage
- [ ] 6. Final summary metrics table

---

## Alternative: If W&B is Not Accessible

If you can't access the W&B dashboard right now, you can:

1. **Use placeholders temporarily:**
   - The Word doc already has styled placeholders
   - Publish article with placeholders initially
   - Add screenshots in an update

2. **Create mock screenshots:**
   - Recreate the key tables/charts in Excel or Google Sheets
   - Export as images
   - Less authentic but still shows the data

3. **Re-run and capture live:**
   ```bash
   python main.py --advanced
   ```
   While it's running, the W&B dashboard will update in real-time
   Capture screenshots as data flows in

---

## What Each Screenshot Proves

| Screenshot | What It Shows | Why It Matters |
|-----------|---------------|----------------|
| Dashboard Overview | All experimental runs tracked | Reproducibility & transparency |
| WFO Fold Comparison | -1.09% out-of-sample result | Honest validation, no cherry-picking |
| Model Comparison | XGBoost 92% accuracy = same returns | High accuracy ≠ profitability |
| Training Metrics | Real-time model learning | Production-grade ML ops |
| System Metrics | Resource efficiency | Scalable implementation |
| Summary Table | Single source of truth | Complete transparency |

---

## Pro Tips

1. **Annotate screenshots:**
   - Add arrows/boxes highlighting key numbers
   - Use red circle to point out "wfo_mean_return: -1.09%"
   - Makes it easier for readers to spot important info

2. **Crop tightly:**
   - Remove unnecessary browser tabs/bookmarks
   - Focus on the data, not the UI

3. **Consistent styling:**
   - Use same zoom level for all screenshots
   - Same W&B theme (dark/light mode)

4. **Before/After comparison:**
   - Screenshot the same chart before and after filtering
   - Shows the ML impact visually

---

## Access Your W&B Dashboard

**Your Project:** https://wandb.ai/wb-authors/golden-cross-ai

**Latest Run:** https://wandb.ai/wb-authors/golden-cross-ai/runs/s1ty27v6

**All Runs:**
- magic-wave-12
- rosy-silence-13
- restful-sponge-14
- dauntless-breeze-15
- hopeful-tree-16
- bright-totem-18

Pick the run with the best/most complete data for screenshots!

---

## Need Help?

If you're having trouble accessing W&B or capturing screenshots:

1. Make sure you're logged in to W&B
2. Check that the project is public (or you have access)
3. Try opening in incognito/private mode
4. Clear browser cache
5. Or just re-run `python main.py --advanced` and capture fresh screenshots

---

**Bottom line:** W&B screenshots add huge credibility to your article. They show this isn't just theory—you actually ran the experiments, tracked everything, and are sharing the real results (including the failures). That's what makes this publication-worthy!
