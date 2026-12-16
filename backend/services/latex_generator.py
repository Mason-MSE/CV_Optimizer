"""Render the user's navy/teal CV template without executing document content."""
import re


def escape_latex(text):
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
                    '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}',
                    '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(replacements.get(char, char) for char in text)


def format_text(text):
    pattern = re.compile(r'(mailto:[^\s]+|https?://[^\s]+|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})')
    parts = []
    last = 0
    for match in pattern.finditer(text):
        parts.append(escape_latex(text[last:match.start()]))
        token = match.group(0).rstrip('.,);')
        trailing = match.group(0)[len(token):]
        href = token if token.startswith(('http://', 'https://', 'mailto:')) else 'mailto:' + token
        label = token.removeprefix('mailto:')
        parts.append(r'\href{' + escape_latex(href) + '}{' + escape_latex(label) + '}')
        parts.append(escape_latex(trailing))
        last = match.end()
    parts.append(escape_latex(text[last:]))
    return ''.join(parts)


def preamble(name='', headline='', cjk=False):
    title = escape_latex((name + ' - ' + headline + ' CV').strip(' -') if name or headline else 'CV')
    author = escape_latex(name or 'Candidate')
    font = (r'''\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}''') if not cjk else (r'''\usepackage{fontspec}
\usepackage[UTF8,fontset=fandol,scheme=plain]{ctex}''')
    return rf'''\documentclass[10pt,a4paper]{{article}}
{font}
\usepackage[margin=1.4cm,top=1.2cm,bottom=1.15cm]{{geometry}}
\usepackage{{xcolor,enumitem,hyperref,titlesec,microtype,tabularx}}
\definecolor{{navy}}{{HTML}}{{172B4D}}
\definecolor{{teal}}{{HTML}}{{087E8B}}
\definecolor{{muted}}{{HTML}}{{526276}}
\definecolor{{line}}{{HTML}}{{D7E0E8}}
\hypersetup{{colorlinks=true,urlcolor=teal,pdftitle={{{title}}},pdfauthor={{{author}}}}}
\pagestyle{{empty}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{0pt}}
\linespread{{1.0}}
\setlist[itemize]{{leftmargin=1.3em,itemsep=1.5pt,topsep=2pt,parsep=0pt,partopsep=0pt}}
\titleformat{{\section}}{{\color{{navy}}\bfseries\fontsize{{10.2}}{{12}}\selectfont}}{{}}{{0pt}}{{}}[\vspace{{2pt}}{{\color{{teal}}\rule{{\linewidth}}{{1pt}}}}]
\titlespacing*{{\section}}{{0pt}}{{7pt}}{{4pt}}
\newcommand{{\role}}[4]{{\vspace{{3pt}}{{\color{{navy}}\textbf{{#1}}}}\hfill{{\color{{muted}}\footnotesize\textbf{{#3}}}}\\[-1pt]{{\color{{teal}}\small\textbf{{#2}}}}\hfill{{\color{{muted}}\footnotesize #4}}\par\vspace{{1pt}}}}
\newcommand{{\tech}}[1]{{{{\color{{muted}}\footnotesize\textbf{{Technologies:}} #1}}\par}}
\newcommand{{\project}}[2]{{{{\color{{navy}}\textbf{{#1}}}}\hfill{{\color{{muted}}\footnotesize\textbf{{#2}}}}\par}}
\begin{{document}}
'''


def _paragraph(text):
    if ':' in text:
        label, value = text.split(':', 1)
        if 0 < len(label.strip()) <= 40 and value.strip() and '\n' not in label:
            return r'{\small\textbf{' + escape_latex(label.strip() + ':') + r'} ' + format_text(value.strip()) + r'}\par\vspace{2pt}'
    return format_text(text) + r'\par\vspace{2pt}'


def _paragraphs_for_section(heading, text):
    lowered = (heading or '').casefold()
    if any(key in lowered for key in ('core expertise', 'skills', 'expertise', '技能')):
        return [_paragraph(text)]
    return [_paragraph(text)]


def _bullets(items):
    if not items:
        return []
    return [r'\begin{itemize}', *[r'\item ' + format_text(item) for item in items], r'\end{itemize}']


def render_structured(resume):
    e = escape_latex
    body = []
    name = (resume.get('name') or '').strip()
    headline = (resume.get('headline') or '').strip()
    contacts = [line for line in (resume.get('contact_lines') or []) if line and line.strip()]
    if name:
        body.append(r'{\color{navy}\fontsize{23}{27}\selectfont\bfseries ' + e(name) + r'}\\[3pt]')
    if headline:
        body.append(r'{\color{teal}\fontsize{11.4}{14}\selectfont\bfseries ' + e(headline) + r'}\\[5pt]')
    for i, contact in enumerate(contacts):
        last = i == len(contacts) - 1
        lowered = contact.casefold()
        line = (r'{\small\color{teal}\textbf{' + format_text(contact) + r'}}'
                if any(key in lowered for key in ('work rights', 'visa', '工作签证', '工作权', 'right to work'))
                else r'{\color{muted}\small ' + format_text(contact) + r'}')
        body.append(line if last else line + r'\\[3pt]')
    body.append(r'\vspace{4pt}\par{\color{line}\rule{\linewidth}{0.6pt}}')
    for section in (resume.get('sections') or []):
        heading = (section.get('heading') or '').strip()
        if heading:
            body.append('')
            body.append(r'\section{' + e(heading) + '}')
        for text in (section.get('paragraphs') or []):
            if text and str(text).strip():
                body.extend(_paragraphs_for_section(heading, str(text)))
        for entry in (section.get('entries') or []):
            title = (entry.get('title') or '').strip()
            subtitle = (entry.get('subtitle') or '').strip()
            dates = (entry.get('dates') or '').strip()
            location = (entry.get('location') or '').strip()
            if subtitle or location:
                body.append(r'\role{' + e(title) + '}{' + e(subtitle) + '}{' + e(dates) + '}{' + e(location) + '}')
            elif title:
                body.append(r'\project{' + e(title) + '}{' + e(dates) + '}')
            for text in (entry.get('paragraphs') or []):
                if text and str(text).strip():
                    body.append(_paragraph(str(text)))
            body.extend(_bullets([b for b in (entry.get('bullets') or []) if b and str(b).strip()]))
            tech = (entry.get('technologies') or '').strip()
            if tech:
                body.append(r'\tech{' + format_text(tech) + '}')
    return body


def generate_latex(text, resume=None, document_type='cv'):
    cjk = bool(re.search(r'[\u4e00-\u9fff]', text))
    if resume is not None and document_type == 'cv':
        body = render_structured(resume)
        head = preamble(resume.get('name', ''), resume.get('headline', ''), cjk=cjk)
    else:
        body = []
        in_list = False
        first = True
        for line in text.splitlines():
            line = line.strip()
            if not line:
                if in_list:
                    body.append(r'\end{itemize}')
                    in_list = False
                body.append(r'\vspace{4pt}')
                continue
            if line.startswith(('- ', '* ', '• ')):
                if not in_list:
                    body.append(r'\begin{itemize}')
                    in_list = True
                body.append(r'\item ' + format_text(line[2:]))
                continue
            if in_list:
                body.append(r'\end{itemize}')
                in_list = False
            if document_type == 'cv' and first:
                body.append(r'{\color{navy}\fontsize{23}{27}\selectfont\bfseries ' + escape_latex(line) + r'}\par\vspace{5pt}')
            elif document_type == 'cv' and (line.isupper() or re.fullmatch(r'(Professional Profile|Professional Summary|Summary|Core Expertise|Skills|Technical Skills|Professional Experience|Work Experience|Experience|Education|Projects|Certifications|Additional Information|个人简介|工作经历|教育背景|专业技能)[:：]?', line, re.I)):
                body.append(r'\section{' + escape_latex(line.rstrip(':：')) + '}')
            else:
                body.append(format_text(line) + r'\par\vspace{2pt}')
            first = False
        if in_list:
            body.append(r'\end{itemize}')
        head = preamble(cjk=cjk)
    return head + '\n'.join(body) + '\n' + r'\end{document}' + '\n'
