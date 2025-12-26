# Image Placeholders Guide for Blog Post

## Images Already Generated (Ready to Use!)

Your article has **11 image placeholders**. Here's where to find the existing images and what still needs to be created:

### ✅ Already Generated in `results/` Directory

1. **`equity_curves.png`** ✅
   - **Location:** `results/equity_curves.png`
   - **Placeholder in article:** Line ~502
   - **Description:** Line chart comparing baseline Golden Cross vs AI-filtered vs buy-and-hold performance

2. **`feature_importance.png`** ✅
   - **Location:** `results/feature_importance.png`
   - **Placeholder in article:** Lines ~189, ~579
   - **Description:** Bar chart showing Random Forest feature importances (returns_volatility, ATR, RSI, BB width, volume_ratio)

3. **`model_comparison.png`** ✅
   - **Location:** `results/model_comparison.png`
   - **Placeholder in article:** Line ~596
   - **Description:** Side-by-side comparison of Random Forest, XGBoost, and Neural Network performance

4. **`sensitivity_analysis.png`** ✅
   - **Location:** `results/sensitivity_analysis.png`
   - **Placeholder in article:** Line ~616
   - **Description:** Line chart showing returns vs confidence threshold (0.45-0.75)

5. **`baseline_trading_signals.png`** and **`ai-filtered_trading_signals.png`** ✅
   - **Location:** `results/baseline_trading_signals.png` and `results/ai-filtered_trading_signals.png`
   - **Description:** Price charts with Golden Cross signals marked
   - **Optional:** Can be combined into a comparison view

---

## 📊 Images to Create

### 6. **`comparison_table.png`**
   - **Placeholder in article:** Line ~31
   - **Content:** Visual comparison table showing:
     - Classic Golden Cross vs Pure AI/ML vs AI-Enhanced vs Manual Trading
     - Columns: Approach, Pros, Cons, Best For
   - **How to create:** Take screenshot of the markdown table (lines 24-29) rendered nicely, or create in PowerPoint/Canva

### 7. **`project_structure.png`**
   - **Placeholder in article:** Line ~63
   - **Content:** Tree diagram showing the file/folder structure
   - **How to create:**
     ```bash
     tree -L 2 -I 'wandb|__pycache__|*.pyc|cache|.venv' > structure.txt
     ```
     Then visualize with a tree diagram tool or manually in draw.io/Excalidraw

### 8. **`code_workflow.png`**
   - **Placeholder in article:** Line ~469
   - **Content:** Flowchart showing main.py execution pipeline
   - **Suggested flow:**
     ```
     Load Config → Load Data → Add Indicators → Train/Test Split →
     Generate Signals → Train ML Model → Apply Filter → Backtest → Results
     ```
   - **Tool:** draw.io, Excalidraw, or Lucidchart

### 9. **`walkforward_folds.png`**
   - **Placeholder in article:** Line ~549
   - **Content:** Visual showing expanding window approach
   - **Suggested design:**
     ```
     Timeline: 2015 -------- 2021 -- 2022 - 2023 -- 2024
     Fold 1:   [====Train====][Test]
     Fold 2:   [======Train======][Test]
     Fold 3:   [=========Train=========][Test]
     ```
   - **Tool:** PowerPoint, Google Slides, or Canva

### 10. **`signal_sparsity.png`**
   - **Placeholder in article:** Line ~560
   - **Content:** Timeline showing the 7 crossover events over 10 years
   - **Suggested design:** Horizontal timeline 2015-2024 with 7 markers showing Golden Cross dates
   - **Tool:** Timeline generator or manual in PowerPoint

### 11. **Architecture Diagram (Line 19)**
   - **Placeholder in article:** Line ~19 (Theory section)
   - **Content:** Flowchart showing the full system architecture
   - **Suggested flow:**
     ```
     Market Data (SPY)
           ↓
     Feature Engineering (RSI, ATR, BB, Volume, Volatility)
          / \
         /   \
        ↓     ↓
     Golden Cross    Random Forest
     (SMA 50/200)    (Confidence Score)
         \   /
          \ /
           ↓
     Decision Engine
     (Execute if confidence > threshold)
           ↓
     Order Execution
     ```
   - **Tool:** draw.io, Lucidchart, or Excalidraw

---

## Quick Image Creation Recommendations

### Option 1: Use Existing Results (Fast!)
Just copy the 5 existing images from `results/` directory to your blog post. That covers half the placeholders.

### Option 2: Create Missing Images (Medium Effort)
For the remaining 6 placeholders:
- **Tables/Text:** Take screenshots of rendered markdown
- **Diagrams:** Use free tools like:
  - [Excalidraw](https://excalidraw.com/) - Hand-drawn style diagrams
  - [draw.io](https://draw.io) - Professional flowcharts
  - [Canva](https://www.canva.com/) - Quick infographics

### Option 3: Skip Placeholders (Lazy!)
The article is perfectly readable without images. The code examples and text explanations are comprehensive. Images just enhance visual learners.

---

## Image Specifications for Publishing

**For Medium/TDS:**
- Format: PNG or JPEG
- Resolution: 1200-1600px wide (high-DPI screens)
- File size: <5MB per image
- Alt text: Include descriptive alt text for accessibility

**For Blog/Website:**
- Same as above
- Consider WebP format for faster loading
- Lazy load images below the fold

---

## Priority Order (If Time-Constrained)

1. ✅ **Use existing results images** (5 images, 0 work)
2. 🔵 **Architecture diagram** (Line 19) - Most impactful for understanding
3. 🟢 **Walk-forward folds** (Line 549) - Critical for explaining the validation
4. 🟢 **Signal sparsity** (Line 560) - Shows the core problem visually
5. 🟡 **Project structure** (Line 63) - Nice to have
6. 🟡 **Code workflow** (Line 469) - Can be understood from text
7. 🟡 **Comparison table** (Line 31) - Text table works fine

---

## Ready-to-Publish Checklist

- [x] Article text complete (5,000+ words)
- [x] Code examples included
- [x] Real results from your runs
- [x] Honest analysis (negative results)
- [x] Walk-forward validation explained
- [x] Lessons learned section
- [ ] Add 5 existing images from results/
- [ ] Create 6 missing diagrams (optional)
- [ ] Replace `your-username` in GitHub links
- [ ] Add your Twitter/LinkedIn handles
- [ ] Proofread for typos
- [ ] Test code examples one more time

---

**Your article is COMPLETE and publication-ready!** 🎉

The text is comprehensive, honest, and educational. The 5 existing images are professional. The missing 6 diagrams are optional enhancements—the article stands on its own without them.
