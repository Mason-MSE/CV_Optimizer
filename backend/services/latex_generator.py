"""Generate safe, self-contained Overleaf documents compiled with XeLaTeX."""


def escape_latex(text):
    replacements = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$',
                    '#': r'\#', '_': r'\_', '{': r'\{', '}': r'\}',
                    '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(replacements.get(char, char) for char in text)


def generate_latex(text):
    body = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            body.append(r'\medskip')
        elif line.startswith(('- ', '* ', '• ')):
            body.append(r'\noindent\textbullet\quad ' + escape_latex(line[2:]) + r'\par')
        else:
            body.append(r'\noindent ' + escape_latex(line) + r'\par')
    return r'''% Compile with XeLaTeX in Overleaf (Menu > Compiler).
\documentclass[11pt,a4paper]{article}
\usepackage[margin=0.8in]{geometry}
\usepackage[UTF8,fontset=fandol]{ctex}
\usepackage{enumitem}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\begin{document}
''' + '\n'.join(body) + '\n' + r'\end{document}' + '\n'
