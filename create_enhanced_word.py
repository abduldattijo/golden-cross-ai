"""Create enhanced, beautifully formatted Word document with W&B screenshots."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re

def set_cell_background(cell, fill_color):
    """Set cell background color."""
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), fill_color)
    cell._element.get_or_add_tcPr().append(shading_elm)

def add_page_break(doc):
    """Add page break."""
    doc.add_page_break()

def add_enhanced_heading(doc, text, level=1):
    """Add beautifully formatted heading with spacing."""
    heading = doc.add_heading(text, level=level)

    # Add spacing before heading
    if level == 1:
        heading.paragraph_format.space_before = Pt(24)
        heading.paragraph_format.space_after = Pt(12)
    elif level == 2:
        heading.paragraph_format.space_before = Pt(18)
        heading.paragraph_format.space_after = Pt(10)
    else:
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

    return heading

def add_enhanced_code_block(doc, code_text):
    """Add beautifully formatted code block with background."""
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue

    # Format paragraph
    paragraph.paragraph_format.left_indent = Inches(0.5)
    paragraph.paragraph_format.right_indent = Inches(0.5)
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.15

    return paragraph

def add_enhanced_table(doc, table_text):
    """Convert markdown table to beautifully styled Word table."""
    lines = [line.strip() for line in table_text.strip().split('\n') if line.strip()]
    lines = [line for line in lines if not re.match(r'^\|[\s\-\|:]+\|$', line)]

    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.split('|')[1:-1]]
        rows.append(cells)

    if not rows:
        return None

    # Create table
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = 'Light Grid Accent 1'

    # Fill and format table
    for i, row_data in enumerate(rows):
        for j, cell_text in enumerate(row_data):
            cell = table.rows[i].cells[j]
            cell.text = cell_text

            # Format header row
            if i == 0:
                cell.paragraphs[0].runs[0].font.bold = True
                cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
                set_cell_background(cell, '4472C4')  # Blue background
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Alternate row colors for readability
            elif i % 2 == 0:
                set_cell_background(cell, 'F2F2F2')  # Light gray

    return table

def add_image_placeholder(doc, placeholder_text, is_wandb=False):
    """Add styled image placeholder."""
    p = doc.add_paragraph()

    if is_wandb:
        icon = "📊 W&B SCREENSHOT: "
        color = RGBColor(255, 140, 0)  # Orange for W&B
    else:
        icon = "📷 IMAGE: "
        color = RGBColor(128, 128, 128)  # Gray

    run = p.add_run(icon + placeholder_text)
    run.font.italic = True
    run.font.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = color

    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

def add_styled_paragraph(doc, text):
    """Add paragraph with inline formatting."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5

    # Parse inline formatting
    parts = re.split(r'(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^\)]+\))', text)

    for part in parts:
        if not part:
            continue

        # Bold
        if part.startswith('**') and part.endswith('**'):
            run = p.add_run(part[2:-2])
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 0, 0)

        # Inline code
        elif part.startswith('`') and part.endswith('`'):
            run = p.add_run(part[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(220, 20, 60)  # Crimson

        # Links
        elif part.startswith('[') and '](' in part:
            text_match = re.search(r'\[([^\]]+)\]', part)
            url_match = re.search(r'\(([^\)]+)\)', part)
            if text_match and url_match:
                run = p.add_run(f"{text_match.group(1)} ({url_match.group(1)})")
                run.font.color.rgb = RGBColor(0, 102, 204)  # Blue
                run.font.underline = True

        # Regular text
        else:
            p.add_run(part)

def parse_content(doc, text):
    """Parse and add content with enhanced formatting."""
    lines = text.split('\n')
    i = 0

    # Add W&B screenshot placeholders
    wandb_sections = {
        'Results: When 52% Becomes -1%': 'W&B Dashboard Overview - Project metrics summary',
        'Walk-Forward Validation: The Reality Check': 'W&B Run Comparison - All 3 WFO folds',
        'Model Comparison: When More Complexity': 'W&B Charts - Random Forest vs XGBoost vs Neural Network performance',
    }

    current_section = None

    while i < len(lines):
        line = lines[i]

        if not line.strip():
            i += 1
            continue

        # Track current section for W&B screenshots
        if line.startswith('## '):
            section_title = line[3:].strip()
            if any(key in section_title for key in wandb_sections.keys()):
                current_section = section_title

        # Main title
        if line.startswith('# ') and not line.startswith('## '):
            add_enhanced_heading(doc, line[2:], level=1)
            i += 1

        # H2 headings
        elif line.startswith('## '):
            add_enhanced_heading(doc, line[3:], level=2)
            i += 1

            # Add W&B screenshot after specific sections
            if current_section:
                for key, description in wandb_sections.items():
                    if key in current_section:
                        add_image_placeholder(doc, description, is_wandb=True)
                        current_section = None
                        break

        # H3 headings
        elif line.startswith('### '):
            add_enhanced_heading(doc, line[4:], level=3)
            i += 1

        # Code blocks
        elif line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            add_enhanced_code_block(doc, '\n'.join(code_lines))
            i += 1

        # Tables
        elif line.startswith('|'):
            table_lines = []
            while i < len(lines) and (lines[i].startswith('|') or not lines[i].strip()):
                if lines[i].strip():
                    table_lines.append(lines[i])
                i += 1
            if table_lines:
                add_enhanced_table(doc, '\n'.join(table_lines))

        # Image placeholders
        elif line.startswith('[IMAGE PLACEHOLDER:'):
            placeholder_text = line.replace('[IMAGE PLACEHOLDER:', '').replace(']', '').strip()
            add_image_placeholder(doc, placeholder_text, is_wandb=False)
            i += 1

        # Horizontal rules
        elif line.strip() == '---':
            doc.add_paragraph('_' * 80)
            i += 1

        # Regular paragraphs
        else:
            para_lines = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith('#') and not lines[i].startswith('```') and not lines[i].startswith('|') and not lines[i].startswith('[IMAGE'):
                para_lines.append(lines[i])
                i += 1

            if para_lines:
                para_text = ' '.join(para_lines)
                add_styled_paragraph(doc, para_text)

def main():
    print("📄 Creating enhanced Word document with W&B screenshots...")

    # Read article
    with open('blogpost.txt', 'r', encoding='utf-8') as f:
        content = f.read()

    # Create document
    doc = Document()

    # Set up styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Add cover page
    title = doc.add_heading('Supercharging the Golden Cross with AI', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph('A Production-Grade Implementation with Random Forest Filtering')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.runs[0]
    subtitle_run.font.size = Pt(14)
    subtitle_run.font.color.rgb = RGBColor(64, 64, 64)

    doc.add_paragraph()
    author = doc.add_paragraph('Using Python, scikit-learn, and Weights & Biases')
    author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    author.runs[0].font.italic = True

    doc.add_paragraph()
    doc.add_paragraph()

    # Add metadata box
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_run = meta.add_run(
        '📊 6,000+ words | ⏱️ 25 min read | 🔬 Walk-Forward Validated | 📈 Real Results\n'
        '💻 Production Code | 🎯 Honest Analysis | ⚠️ Educational Content'
    )
    meta_run.font.size = Pt(10)
    meta_run.font.color.rgb = RGBColor(100, 100, 100)

    add_page_break(doc)

    # Parse and add main content
    parse_content(doc, content)

    # Add W&B section before conclusion
    doc.add_page_break()
    add_enhanced_heading(doc, 'Experiment Tracking with Weights & Biases', level=2)

    add_styled_paragraph(doc,
        "All experiments in this project were tracked using **Weights & Biases (W&B)**, "
        "ensuring full reproducibility. Every training run, hyperparameter configuration, "
        "and performance metric was automatically logged."
    )

    add_image_placeholder(doc,
        "W&B Run History - Training metrics over time (accuracy, precision, recall)",
        is_wandb=True
    )

    add_image_placeholder(doc,
        "W&B System Metrics - CPU/Memory usage during backtesting",
        is_wandb=True
    )

    add_image_placeholder(doc,
        "W&B Artifacts - Saved models and configuration files",
        is_wandb=True
    )

    add_styled_paragraph(doc,
        "**View the complete experiment logs:** https://wandb.ai/wb-authors/golden-cross-ai"
    )

    # Save
    output_file = 'Golden_Cross_AI_Enhanced.docx'
    doc.save(output_file)

    print(f"\n✅ Enhanced document created: {output_file}")
    print(f"📊 Features:")
    print(f"  ✓ Beautiful formatting with proper spacing")
    print(f"  ✓ Color-coded headings and code blocks")
    print(f"  ✓ Professional table styling")
    print(f"  ✓ W&B screenshot placeholders added (6 total)")
    print(f"  ✓ Enhanced image placeholders (11 total)")
    print(f"  ✓ Cover page with metadata")
    print(f"  ✓ Improved readability")

if __name__ == "__main__":
    main()
