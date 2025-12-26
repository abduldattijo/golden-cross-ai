"""Add existing images from results/ folder to Word document."""
from docx import Document
from docx.shared import Inches
import os

def add_images_to_document(input_doc='Golden_Cross_AI_Article.docx',
                           output_doc='Golden_Cross_AI_Article_With_Images.docx'):
    """
    Add images from results/ folder to the Word document.
    Replaces image placeholder text with actual images.
    """

    # Image mapping: placeholder keywords -> actual files
    image_map = {
        'equity_curves.png': 'results/equity_curves.png',
        'feature_importance.png': 'results/feature_importance.png',
        'model_comparison.png': 'results/model_comparison.png',
        'sensitivity_analysis.png': 'results/sensitivity_analysis.png',
        'baseline_trading_signals.png': 'results/baseline_trading_signals.png',
        'ai-filtered_trading_signals.png': 'results/ai-filtered_trading_signals.png',
    }

    print(f"📄 Loading document: {input_doc}")
    doc = Document(input_doc)

    images_added = 0
    placeholders_found = 0

    # Iterate through paragraphs
    for para in doc.paragraphs:
        text = para.text.strip()

        # Check if paragraph is an image placeholder
        if text.startswith('📷 [IMAGE PLACEHOLDER:'):
            placeholders_found += 1

            # Find which image this placeholder refers to
            for img_name, img_path in image_map.items():
                if img_name in text:
                    # Check if image file exists
                    if os.path.exists(img_path):
                        # Clear the placeholder text
                        para.clear()

                        # Add the image
                        run = para.add_run()
                        run.add_picture(img_path, width=Inches(6.0))

                        # Center align the image
                        para.alignment = 1  # CENTER

                        images_added += 1
                        print(f"  ✅ Added: {img_name}")
                        break
                    else:
                        print(f"  ⚠️  Image not found: {img_path}")

    # Save the modified document
    doc.save(output_doc)

    print(f"\n📊 Summary:")
    print(f"  - Placeholders found: {placeholders_found}")
    print(f"  - Images added: {images_added}")
    print(f"  - Images missing: {placeholders_found - images_added}")
    print(f"\n✅ Document saved: {output_doc}")

    if images_added < placeholders_found:
        print(f"\n💡 Note: {placeholders_found - images_added} placeholders remain.")
        print("   These are for diagrams you need to create manually.")
        print("   See IMAGE_PLACEHOLDERS_GUIDE.md for details.")

if __name__ == "__main__":
    # Check if results folder exists
    if not os.path.exists('results'):
        print("❌ Error: 'results/' folder not found!")
        print("   Make sure you've run 'python main.py --advanced' to generate images.")
        exit(1)

    # Check if input document exists
    if not os.path.exists('Golden_Cross_AI_Article.docx'):
        print("❌ Error: 'Golden_Cross_AI_Article.docx' not found!")
        print("   Make sure you've run 'python convert_to_word.py' first.")
        exit(1)

    # Run the image insertion
    add_images_to_document()
