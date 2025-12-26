"""Convert blog post to Word document with proper formatting."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re

def add_heading(doc, text, level=1):
    """Add formatted heading."""
    heading = doc.add_heading(text, level=level)
    return heading

def add_code_block(doc, code_text):
    """Add formatted code block."""
    paragraph = doc.add_paragraph()
    paragraph.style = 'Normal'
    run = paragraph.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0, 0, 0)
    # Add light gray background effect
    paragraph.paragraph_format.left_indent = Inches(0.5)
    paragraph.paragraph_format.right_indent = Inches(0.5)
    return paragraph

def add_table_from_markdown(doc, table_text):
    """Convert markdown table to Word table."""
    lines = [line.strip() for line in table_text.strip().split('\n') if line.strip()]

    # Remove separator line
    lines = [line for line in lines if not re.match(r'^\|[\s\-\|:]+\|$', line)]

    # Parse rows
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.split('|')[1:-1]]
        rows.append(cells)

    if not rows:
        return None

    # Create table
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = 'Light Grid Accent 1'

    # Fill table
    for i, row_data in enumerate(rows):
        for j, cell_text in enumerate(row_data):
            cell = table.rows[i].cells[j]
            cell.text = cell_text
            # Bold header row
            if i == 0:
                cell.paragraphs[0].runs[0].font.bold = True

    return table

def add_image_placeholder(doc, placeholder_text):
    """Add image placeholder."""
    p = doc.add_paragraph()
    run = p.add_run(f"📷 {placeholder_text}")
    run.font.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)
    p.paragraph_format.left_indent = Inches(0.5)

def parse_and_add_content(doc, text):
    """Parse text and add to document with proper formatting."""
    lines = text.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i]

        # Skip empty lines
        if not line.strip():
            i += 1
            continue

        # Main title (# Title)
        if line.startswith('# ') and not line.startswith('## '):
            add_heading(doc, line[2:], level=1)
            i += 1

        # H2 headings (## Title)
        elif line.startswith('## '):
            add_heading(doc, line[3:], level=2)
            i += 1

        # H3 headings (### Title)
        elif line.startswith('### '):
            add_heading(doc, line[4:], level=3)
            i += 1

        # Code blocks (```)
        elif line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            add_code_block(doc, '\n'.join(code_lines))
            i += 1

        # Markdown tables
        elif line.startswith('|'):
            table_lines = []
            while i < len(lines) and (lines[i].startswith('|') or not lines[i].strip()):
                if lines[i].strip():
                    table_lines.append(lines[i])
                i += 1
            if table_lines:
                add_table_from_markdown(doc, '\n'.join(table_lines))

        # Image placeholders
        elif line.startswith('[IMAGE PLACEHOLDER:'):
            add_image_placeholder(doc, line)
            i += 1

        # Horizontal rules
        elif line.strip() == '---':
            doc.add_paragraph('_' * 80)
            i += 1

        # Regular paragraphs
        else:
            # Collect full paragraph (multiple lines until empty line)
            para_lines = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith('#') and not lines[i].startswith('```') and not lines[i].startswith('|') and not lines[i].startswith('[IMAGE'):
                para_lines.append(lines[i])
                i += 1

            if para_lines:
                para_text = ' '.join(para_lines)
                p = doc.add_paragraph()

                # Parse inline formatting
                parts = re.split(r'(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^\)]+\))', para_text)

                for part in parts:
                    if not part:
                        continue

                    # Bold (**text**)
                    if part.startswith('**') and part.endswith('**'):
                        run = p.add_run(part[2:-2])
                        run.font.bold = True

                    # Inline code (`text`)
                    elif part.startswith('`') and part.endswith('`'):
                        run = p.add_run(part[1:-1])
                        run.font.name = 'Courier New'
                        run.font.size = Pt(10)
                        run.font.color.rgb = RGBColor(220, 20, 60)

                    # Links [text](url)
                    elif part.startswith('[') and '](' in part:
                        text = re.search(r'\[([^\]]+)\]', part).group(1)
                        url = re.search(r'\(([^\)]+)\)', part).group(1)
                        run = p.add_run(f"{text} ({url})")
                        run.font.color.rgb = RGBColor(0, 0, 255)
                        run.font.underline = True

                    # Regular text
                    else:
                        p.add_run(part)

def main():
    print("📄 Converting blog post to Word document...")

    # Read the article
    with open('blogpost.txt', 'r', encoding='utf-8') as f:
        content = f.read()

    # Create document
    doc = Document()

    # Set up styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Parse and add content
    parse_and_add_content(doc, content)

    # Save document
    output_file = 'Golden_Cross_AI_Article.docx'
    doc.save(output_file)

    print(f"✅ Word document created: {output_file}")
    print(f"📊 Total pages: ~{len(doc.paragraphs) // 30} pages")
    print(f"📝 Total paragraphs: {len(doc.paragraphs)}")

if __name__ == "__main__":
    main()
