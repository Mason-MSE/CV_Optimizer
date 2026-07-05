from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re

def _set_run_font(run, name="Calibri", size=11, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def _add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    _set_run_font(run, size=16 if level == 0 else 14, bold=True, color=(0, 51, 102))
    p.space_after = Pt(4)
    return p

def _add_section_heading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text.upper())
    _set_run_font(run, size=12, bold=True, color=(0, 51, 102))
    p.space_before = Pt(8)
    p.space_after = Pt(4)
    return p

def _add_body(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    _set_run_font(run, size=11)
    p.space_after = Pt(4)
    return p

def generate_cv_docx(optimized_text: str, output_path: str):
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    lines = optimized_text.strip().split('\n')
    i = 0
    in_bullet_list = False

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            in_bullet_list = False
            i += 1
            continue

        upper = line.upper()

        if re.match(r'^(SUMMARY|PROFESSIONAL SUMMARY|OBJECTIVE|CAREER OBJECTIVE)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(EXPERIENCE|WORK EXPERIENCE|PROFESSIONAL EXPERIENCE|EMPLOYMENT)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(EDUCATION|ACADEMIC BACKGROUND)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES|KEY SKILLS)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(CERTIFICATIONS|CERTIFICATION|LICENSES|COURSES)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(PROJECTS|PROJECT|KEY PROJECTS)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif re.match(r'^(LANGUAGES|INTERESTS|ADDITIONAL|PUBLICATIONS|REFERENCES)\s*:?\s*$', upper):
            _add_section_heading(doc, line.strip(':'))
            in_bullet_list = False

        elif line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
            text = line[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            run = p.add_run(text)
            _set_run_font(run, size=11)
            p.space_after = Pt(1)
            in_bullet_list = True

        elif re.match(r'^[A-Z\s]{2,}:', line):
            parts = line.split(':', 1)
            p = doc.add_paragraph()
            run_label = p.add_run(parts[0].strip() + ': ')
            _set_run_font(run_label, size=11, bold=True)
            if len(parts) > 1:
                run_value = p.add_run(parts[1].strip())
                _set_run_font(run_value, size=11)
            p.space_after = Pt(2)
            in_bullet_list = False

        elif re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line) and len(line.split(',')) >= 2:
            _add_body(doc, line)
            in_bullet_list = False

        else:
            _add_body(doc, line)
            in_bullet_list = False

        i += 1

    doc.save(output_path)
