"""Insert ALL images (W&B screenshots + result images) into Word document."""
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

def insert_all_images(input_doc='Golden_Cross_AI_Enhanced.docx',
                     output_doc='Golden_Cross_AI_COMPLETE.docx'):
    """
    Insert all available images into the Word document.
    Handles both W&B screenshots and result visualizations.
    """

    # Define all available images
    image_mappings = {
        # Result images (from main.py --advanced)
        'equity_curves.png': {
            'path': 'results/equity_curves.png',
            'width': 6.0,
            'caption': 'Figure: Portfolio Performance - Baseline vs AI-Enhanced vs Buy & Hold'
        },
        'feature_importance.png': {
            'path': 'results/feature_importance.png',
            'width': 5.5,
            'caption': 'Figure: Random Forest Feature Importances - What the ML Model Actually Learned'
        },
        'model_comparison.png': {
            'path': 'results/model_comparison.png',
            'width': 6.0,
            'caption': 'Figure: ML Model Comparison - Random Forest vs XGBoost vs Neural Network'
        },
        'sensitivity_analysis.png': {
            'path': 'results/sensitivity_analysis.png',
            'width': 5.5,
            'caption': 'Figure: Sensitivity Analysis - Performance vs Confidence Threshold'
        },
        'baseline_trading_signals.png': {
            'path': 'results/baseline_trading_signals.png',
            'width': 6.0,
            'caption': 'Figure: Golden Cross Trading Signals on SPY (2015-2024)'
        },
        'ai-filtered_trading_signals.png': {
            'path': 'results/ai-filtered_trading_signals.png',
            'width': 6.0,
            'caption': 'Figure: AI-Filtered Trading Signals - ML Risk Management in Action'
        },

        # W&B screenshots (from user's dashboard)
        'W&B Dashboard Overview': {
            'path': 'wandb_screenshots/dashboard_metrics_1.png',
            'width': 6.5,
            'caption': 'W&B Dashboard: Best Sharpe, Best Return, DD Reduction, Baseline Metrics'
        },
        'W&B WFO Metrics': {
            'path': 'wandb_screenshots/dashboard_metrics_2.png',
            'width': 6.5,
            'caption': 'W&B Dashboard: Walk-Forward Mean Return, Consistency, Improvement Metrics'
        },
    }

    print(f"📄 Loading document: {input_doc}")
    doc = Document(input_doc)

    images_inserted = 0
    placeholders_processed = 0
    missing_files = []

    # Iterate through paragraphs
    for para in doc.paragraphs:
        text = para.text.strip()

        # Skip if not a placeholder
        if not text.startswith('📷') and not text.startswith('📊'):
            continue

        placeholders_processed += 1
        image_inserted = False

        # Check each image mapping
        for img_name, img_config in image_mappings.items():
            img_path = img_config['path']

            # Match placeholder with image
            if img_name.lower() in text.lower() or \
               img_path.split('/')[-1].lower() in text.lower() or \
               (('w&b' in text.lower() or 'wandb' in text.lower()) and 'wandb_screenshots' in img_path):

                # Check if image exists
                if os.path.exists(img_path):
                    # Clear placeholder text
                    para.clear()

                    # Insert image
                    run = para.add_run()
                    run.add_picture(img_path, width=Inches(img_config['width']))
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER

                    # Add caption below
                    caption_para = doc.add_paragraph(img_config['caption'])
                    caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    caption_run = caption_para.runs[0]
                    caption_run.font.italic = True
                    caption_run.font.size = Pt(9)
                    from docx.shared import RGBColor, Pt
                    caption_run.font.color.rgb = RGBColor(100, 100, 100)

                    images_inserted += 1
                    image_inserted = True
                    print(f"  ✅ Inserted: {img_path}")
                    break
                else:
                    if img_path not in missing_files:
                        missing_files.append(img_path)

        # If no image was inserted for this placeholder
        if not image_inserted and ('📊 W&B' in text or '📷 IMAGE' in text):
            # Keep placeholder but make it more visible
            para.clear()
            run = para.add_run(f"⚠️  PLACEHOLDER: {text}")
            run.font.italic = True
            from docx.shared import RGBColor, Pt
            run.font.color.rgb = RGBColor(255, 140, 0)

    # Save document
    doc.save(output_doc)

    # Print summary
    print(f"\n📊 Summary:")
    print(f"  ✅ Placeholders processed: {placeholders_processed}")
    print(f"  ✅ Images inserted: {images_inserted}")
    print(f"  ⚠️  Images missing: {len(missing_files)}")

    if missing_files:
        print(f"\n⚠️  Missing image files:")
        for path in missing_files:
            print(f"     - {path}")

        if any('wandb_screenshots' in path for path in missing_files):
            print(f"\n💡 To add W&B screenshots:")
            print(f"   1. Save your W&B dashboard screenshots")
            print(f"   2. Place them in: wandb_screenshots/")
            print(f"   3. Name them: dashboard_metrics_1.png, dashboard_metrics_2.png")
            print(f"   4. Re-run this script")

    print(f"\n✅ Document saved: {output_doc}")
    print(f"\n📈 Images breakdown:")
    print(f"   • Result visualizations: {sum(1 for p in ['results/' in img['path'] for img in image_mappings.values() if img])}")
    print(f"   • W&B screenshots: {sum(1 for p in ['wandb_screenshots/' in img['path'] for img in image_mappings.values() if img])}")

    if images_inserted == len(image_mappings):
        print(f"\n🎉 SUCCESS! All {images_inserted} images inserted!")
        print(f"   Your document is COMPLETE and ready to publish!")
    else:
        print(f"\n⚡ Partial success: {images_inserted}/{len(image_mappings)} images inserted.")
        print(f"   Document is usable, but {len(image_mappings) - images_inserted} images still missing.")

def main():
    """Main execution."""
    print("📸 Inserting ALL images into Word document...")
    print("=" * 60)

    # Check prerequisites
    errors = []

    if not os.path.exists('Golden_Cross_AI_Enhanced.docx'):
        errors.append("❌ Golden_Cross_AI_Enhanced.docx not found!")
        errors.append("   Run: python create_enhanced_word.py")

    if not os.path.exists('results'):
        errors.append("❌ results/ folder not found!")
        errors.append("   Run: python main.py --advanced")

    if not os.path.exists('wandb_screenshots'):
        print("📁 Creating wandb_screenshots/ folder...")
        os.makedirs('wandb_screenshots')

    if errors:
        print("\n".join(errors))
        print("\nFix these issues and try again.")
        return

    # Check what we have
    result_images = len([f for f in os.listdir('results') if f.endswith('.png')])
    wandb_images = len([f for f in os.listdir('wandb_screenshots') if f.endswith('.png')]) if os.path.exists('wandb_screenshots') else 0

    print(f"\n📊 Found:")
    print(f"   • Result images: {result_images} files in results/")
    print(f"   • W&B screenshots: {wandb_images} files in wandb_screenshots/")
    print()

    if wandb_images == 0:
        print("⚠️  No W&B screenshots found!")
        print("   Save your dashboard screenshots to: wandb_screenshots/")
        print("   Then re-run this script.")
        print()

    # Run insertion
    insert_all_images()

if __name__ == "__main__":
    main()
