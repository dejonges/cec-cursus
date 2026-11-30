#!/usr/bin/env python3
"""Convert the Notion pages of the CEC course (Notion-flavoured markdown) to LaTeX
in the style of the Fysicochemie course (tcolorbox environments)."""
import re, os, sys, html

SRC = sys.argv[1]   # folder with <pageid>.md
OUT = sys.argv[2]   # repo folder

# --------------------------------------------------------------- figures
FIGDIR = '/mnt/project-files/cursusstructuur/figuren/'
FIGMAP = {}  # Notion figure number -> source file
def _f(num, name): FIGMAP[num] = name
for n in range(1, 11): _f(f'1.{n}', f'figure-1-{n}')
_f('1.1', 'figure-1-1-white'); _f('1.2', 'figure-1-2-white')
for ch, cnt in ((2, 6), (3, 6), (4, 6)):
    for n in range(1, cnt + 1): _f(f'{ch}.{n}', f'figure-{ch}-{n}')
_f('S1.5', 'exercise-1-3-txy'); _f('S1.7', 'exercise-1-7-composition'); _f('S1.8', 'exercise-1-8-txy')
_f('S2.1', 'exercise-2-6-tq'); _f('S2.2', 'figure-s2-2-th-ph')
for n in range(1, 10): _f(f'S3.{n}', f'figure-s3-{n}')
for n in range(1, 4): _f(f'S4.{n}', f'figure-s4-{n}')
_f('R.1', '../herhaling/figure-r-1')
_f('1.4', None)  # only in Notion (image.png)

def figfile(num):
    """Name in Afbeeldingen/ (without extension) for a Notion figure number."""
    return 'figure-' + num.lower().replace('.', '-')

# --------------------------------------------------------------- inline
MOLS = ['C2H4', 'C2H2', 'C3H8', 'CO2', 'H2O', 'H2S', 'NH3', 'CH4', 'N2', 'O2', 'H2']
MOLRE = re.compile(r'(?<![\w\-\\{$])(' + '|'.join(MOLS) + r')(?![\w\-])')
def mol(m):
    t = re.sub(r'(\d+)', r'_\1', m.group(1))
    return r'$\mathrm{' + t + '}$'

def esc(t):
    t = t.replace('\\', '\x00')
    for a, b in (('&', r'\&'), ('%', r'\%'), ('#', r'\#'), ('_', r'\_'), ('{', r'\{'), ('}', r'\}'),
                 ('~', r'\textasciitilde{}'), ('^', r'\textasciicircum{}'), ('\x00', r'\textbackslash{}')):
        t = t.replace(a, b)
    t = t.replace('\x01', r'\$')
    return t

def text_part(t, molecules=True):
    # markdown escapes of Notion
    t = t.replace('\\$', '\x01')
    t = re.sub(r'\\([\[\]<>|*_#()])', r'\1', t)
    t = html.unescape(t)
    t = esc(t)
    t = t.replace('\u00a0', '~').replace('\ufe0f', '')
    t = re.sub('[\u2600-\u27BF\U0001F000-\U0001FFFF]\\s?', '', t)
    if molecules:
        t = MOLRE.sub(mol, t)
    # quotes
    t = re.sub(r'"([^"]*)"', r"``\1''", t)
    return t

TAGRE = re.compile(r'(<b>|</b>|<i>|</i>|<code>.*?</code>|<br\s*/?>|<mention[^>]*>.*?</mention>|'
                   r'<span[^>]*>|</span>|\[[^\]]+\]\([^)]+\))', re.S)

def fig_refs(t):
    def one(m):
        n = m.group(2)
        if n in FIGMAP or n.startswith('S') or n.startswith('R'):
            return m.group(1) + r'~\ref{fig:' + n + '}'
        return m.group(0)
    t = re.sub(r'(Figures?) ((?:S|R\.)?\d*\.?\d+)(?![\d])', one, t)
    t = re.sub(r'(and|to) ((?:S)?\d+\.\d+)(?=[ ,.;)])',
               lambda m: m.group(1) + r' \ref{fig:' + m.group(2) + '}' if FIGCTX[0] else m.group(0), t)
    return t
FIGCTX = [False]

def inline(s, br=r'\newline{}', molecules=True):
    """Notion inline markup -> LaTeX."""
    s = re.sub(r'</?p>', ' ', s).strip()
    out = []
    # split math ($...$, not \$)
    parts = re.split(r'(?<!\\)(\$[^$]+?(?<!\\)\$)', s)
    for p in parts:
        if p.startswith('$') and p.endswith('$') and len(p) > 1:
            out.append(p); continue
        pos = 0
        for m in TAGRE.finditer(p):
            out.append(text_part(p[pos:m.start()], molecules))
            tg = m.group(0)
            if tg == '<b>': out.append(r'\textbf{')
            elif tg == '<i>': out.append(r'\emph{')
            elif tg in ('</b>', '</i>'): out.append('}')
            elif tg.startswith('<code>'):
                c = tg[6:-7].strip()
                out.append(r'\texttt{' + esc(html.unescape(c)) + '}')
            elif tg.startswith('<br'): out.append(br)
            elif tg.startswith('<mention'):
                title = re.sub(r'<[^>]+>', '', tg)
                out.append(r'\emph{' + text_part(title, False) + '}')
            elif tg.startswith('<span') or tg == '</span>': pass
            else:
                lm = re.match(r'\[([^\]]+)\]\(([^)]+)\)', tg)
                url = lm.group(2)
                lbl = text_part(lm.group(1), False)
                if url.startswith('mailto:') or lbl.replace('\\', '') == url.replace('mailto:', ''):
                    out.append(r'\href{' + url.replace('%', r'\%').replace('#', r'\#') + '}{' + r'\nolinkurl{' + url.replace('mailto:', '') + '}}')
                else:
                    out.append(r'\href{' + url.replace('%', r'\%').replace('#', r'\#') + '}{' + lbl + '}')
            pos = m.end()
        out.append(text_part(p[pos:], molecules))
    r = ''.join(out)
    r = fig_refs(r)
    r = re.sub(r'\\textbf\{\s*\}', '', r)
    return r

def plain_len(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'\$[^$]*\$', 'xxxx', s)
    return len(s.strip())

# --------------------------------------------------------------- block parser
class Node:
    def __init__(self, kind, **kw):
        self.kind = kind; self.__dict__.update(kw)
    def __repr__(self): return f'<{self.kind}>'

LISTRE = re.compile(r'^(\s*)(\d+\.|-|\*)\s+(.*)$')

def indent_of(l): return len(l) - len(l.lstrip(' '))

def parse(lines):
    nodes, i = [], 0
    while i < len(lines):
        l = lines[i]; s = l.strip()
        if not s or s == '<p />' or s.startswith('<table-of-contents'):
            i += 1; continue
        if s == '---':
            nodes.append(Node('hr')); i += 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)$', s)
        if m:
            nodes.append(Node('h', level=len(m.group(1)), text=m.group(2))); i += 1; continue
        if s.startswith('<callout') or s.startswith('<toggle'):
            tag = 'callout' if s.startswith('<callout') else 'toggle'
            attrs = dict(re.findall(r'(\w+)="([^"]*)"', s))
            depth, j = 1, i + 1
            body = []
            while j < len(lines):
                t = lines[j].strip()
                if t.startswith('<' + tag) and not t.startswith('<' + tag + '-'): depth += 1
                if t == '</' + tag + '>':
                    depth -= 1
                    if depth == 0: break
                body.append(lines[j]); j += 1
            base = min([indent_of(b) for b in body if b.strip()] or [0])
            body = [b[base:] for b in body]
            nodes.append(Node(tag, icon=attrs.get('icon', ''), color=attrs.get('color', ''), children=parse(body)))
            i = j + 1; continue
        if s.startswith('<table'):
            j = i; buf = []
            while j < len(lines):
                buf.append(lines[j])
                if lines[j].strip() == '</table>': break
                j += 1
            txt = '\n'.join(buf)
            header = 'header-row="true"' in s
            rows = []
            for tr in re.findall(r'<tr>(.*?)</tr>', txt, re.S):
                cells = re.findall(r'<td[^>]*>(.*?)</td>|<td[^>]*></td>', tr, re.S)
                cells = [re.sub(r'\s*\n\s*', ' ', c).strip() for c in re.findall(r'<td[^>]*?>(.*?)</td>', tr, re.S)]
                rows.append(cells)
            nodes.append(Node('table', rows=rows, header=header)); i = j + 1; continue
        if s.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                r = lines[i].strip()
                if re.match(r'^\|[\s\-|:]+\|$', r): i += 1; continue
                cells = [c.strip() for c in re.split(r'(?<!\\)\|', r.strip('|'))]
                rows.append(cells); i += 1
            nodes.append(Node('table', rows=rows, header=True)); continue
        if s.startswith('<image'):
            src = re.search(r'name=([^"&]+)', s)
            nodes.append(Node('image', name=src.group(1) if src else '')); i += 1; continue
        if s == '$$':
            j = i + 1; buf = []
            while lines[j].strip() != '$$':
                buf.append(lines[j].strip()); j += 1
            nodes.append(Node('math', text='\n'.join(buf))); i = j + 1; continue
        if s.startswith('<page') or s.startswith('<database'):
            j = i
            while not re.search(r'</(page|database)>', lines[j]): j += 1
            i = j + 1; continue
        if s in ('<p>', '</p>'):
            i += 1; continue
        m = LISTRE.match(l)
        if m and indent_of(l) == 0:
            ordered = m.group(2)[0].isdigit()
            items = []
            while i < len(lines):
                l2 = lines[i]
                m2 = LISTRE.match(l2)
                if m2 and indent_of(l2) == 0 and (m2.group(2)[0].isdigit()) == ordered:
                    first = m2.group(3); body = []
                    i += 1
                    while i < len(lines) and (not lines[i].strip() or indent_of(lines[i]) >= 2):
                        body.append(lines[i]); i += 1
                    # trailing blank lines: stop if next nonblank is not indented
                    base = min([indent_of(b) for b in body if b.strip()] or [0])
                    body = [b[base:] for b in body]
                    items.append(Node('item', text=first, children=parse(body)))
                    # skip blank lines between items
                    k = i
                    while k < len(lines) and not lines[k].strip(): k += 1
                    if k < len(lines) and LISTRE.match(lines[k]) and indent_of(lines[k]) == 0 and \
                       LISTRE.match(lines[k]).group(2)[0].isdigit() == ordered:
                        i = k; continue
                    break
                else:
                    break
            nodes.append(Node('list', ordered=ordered, items=items)); continue
        # paragraph: until blank line or block start
        buf = [s]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(<callout|<toggle|<table|<image|\$\$|#|\||---$|<page)', lines[i].strip()) \
                and not (LISTRE.match(lines[i]) and indent_of(lines[i]) == 0):
            buf.append(lines[i].strip()); i += 1
        nodes.append(Node('p', text=' '.join(buf)))
    return nodes

# --------------------------------------------------------------- rendering
def render_table(rows, header):
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    widths = [max(plain_len(r[c]) for r in rows) for c in range(n)]
    long = sum(widths) > 75 or max(widths) > 38
    if long:
        w = [min(max(x, 6), 45) for x in widths]
        tot = sum(w)
        avail = 0.98 - 0.03 * n
        spec = ''.join(r'>{\raggedright\arraybackslash}p{' + f'{avail*x/tot:.2f}' + r'\linewidth}' for x in w)
    else:
        spec = 'l' * n
    br = r'\newline{}' if long else ' '
    out = [r'\begin{center}', r'\small', r'\begin{tabular}{' + spec + '}', r'\toprule']
    for k, r in enumerate(rows):
        cells = [inline(c, br=br) for c in r]
        if k == 0 and header:
            cells = [c if c.startswith(r'\textbf') or not c else r'\textbf{' + c + '}' for c in cells]
        out.append(' & '.join(cells) + r' \\')
        if k == 0 and header: out.append(r'\midrule')
    out += [r'\bottomrule', r'\end{tabular}', r'\end{center}']
    return '\n'.join(out)

def render_math(t):
    t = t.strip()
    if r'\tag' in t:
        return r'\begin{equation*}' + '\n' + t + '\n' + r'\end{equation*}'
    return r'\[' + '\n' + t + '\n' + r'\]'

def first_bold(children):
    """If the first paragraph starts with <b>title</b>, return (title, rest-children)."""
    if children and children[0].kind == 'p':
        m = re.match(r'^<b>(.*?)</b>\s*(?:<br\s*/>)?\s*(.*)$', children[0].text)
        if m:
            rest = m.group(2).strip()
            ch = list(children[1:])
            if rest: ch = [Node('p', text=rest)] + ch
            return m.group(1).strip(), ch
    return None, children

def render_figure(children, solution_ctx):
    img = next((c for c in children if c.kind == 'image'), None)
    caps = [c for c in children if c.kind == 'p']
    cap = ' '.join(c.text for c in caps)
    m = re.match(r'^<b>(Figure|Screenshot)\s*([SR]?[\d.]*\d)?</b>\s*[–-]\s*(.*)$', cap)
    num, captext = None, cap
    if m:
        num, captext = m.group(2), m.group(3)
    width = '0.85'
    if num:
        fn = 'Afbeeldingen/' + figfile(num)
        FIGS_USED[figfile(num)] = FIGMAP.get(num, 'MISSING')
    else:
        base = os.path.splitext(img.name)[0] if img else 'missing'
        fn = 'Afbeeldingen/' + base
        FIGS_USED[base] = '../terminal-server/' + base
        width = '0.7'
    out = [r'\begin{figure}[H]', r'\centering',
           r'\includegraphics[width=' + width + r'\linewidth]{' + fn + '}',
           r'\caption{' + inline(captext) + '}']
    if num: out.append(r'\label{fig:' + num + '}')
    out.append(r'\end{figure}')
    return '\n'.join(out)

def render(nodes, ctx):
    out = []
    for nd in nodes:
        k = nd.kind
        if k == 'p':
            t = nd.text.strip()
            if t.startswith('▸'): continue
            out.append(inline(t))
        elif k == 'hr':
            if ctx.get('inbox'): out.append(r'\tcbline')
        elif k == 'h':
            out.append(render_heading(nd, ctx))
        elif k == 'math':
            out.append(render_math(nd.text))
        elif k == 'table':
            out.append(render_table(nd.rows, nd.header))
        elif k == 'image':
            pass
        elif k == 'list':
            checklist = all(re.match(r'^\[ ?x?\]', it.text) for it in nd.items)
            env = 'enumerate' if nd.ordered else 'itemize'
            lines = [r'\begin{' + env + '}']
            for it in nd.items:
                txt = it.text
                if checklist:
                    txt = re.sub(r'^\[ ?x?\]\s*', '', txt)
                    lines.append(r'\item[$\square$] ' + inline(txt))
                else:
                    it_t = inline(txt)
                    lines.append(r'\item ' + ('{}' if it_t.startswith('[') else '') + it_t)
                if it.children:
                    lines.append(render(it.children, ctx))
            lines.append(r'\end{' + env + '}')
            out.append('\n'.join(lines))
        elif k == 'toggle':
            c2 = dict(ctx); c2['inbox'] = ctx.get('inbox')
            out.append(r'\par\medskip\noindent\textbf{Approach in Aspen Plus}\par' + '\n' + render(nd.children, c2))
        elif k == 'callout':
            out.append(render_callout(nd, ctx))
    return '\n\n'.join(x for x in out if x is not None and x != '')

def box(env, body, title=None):
    if title is None:
        return r'\begin{' + env + '}\n' + body + '\n' + r'\end{' + env + '}'
    return r'\begin{' + env + '}{' + title + '}\n' + body + '\n' + r'\end{' + env + '}'

def render_callout(nd, ctx):
    ic = nd.icon.replace('\ufe0f', '')
    c2 = dict(ctx); c2['inbox'] = True
    ch = nd.children
    if ic == '🖼':
        return render_figure(ch, ctx)
    if ic in ('👇', '✏', '🧰') or (ic == '✅' and ctx.get('page_intro')):
        return None
    if ic == '🎯':
        t, rest = first_bold(ch)
        return box('objectives', render(rest, c2))
    if ic == '📌':
        t, rest = first_bold(ch)
        return box('summary', render(rest, c2))
    if ic == '🧮':
        t, rest = first_bold(ch)
        m = re.match(r'^Example (\d+\.\d+) – (.*)$', t or '')
        extra = ''
        # source after the bold title, e.g. (<i>Haydary, Example 6.9</i>)
        if rest and rest[0].kind == 'p':
            ms = re.match(r'^(\(.*?\))\s*$', rest[0].text)
            if ms:
                extra = ' ' + inline(ms.group(1)); rest = rest[1:]
        if m:
            return box('example', render(rest, c2), inline(m.group(2)) + extra)
        title = re.sub(r'^Example\s*–\s*', '', t or '')
        return box('workedexample', render(rest, c2), inline(title) + extra)
    if ic in ('🧭', '🚀', '🛠', '❓') or (ic in ('🔑',) and ctx.get('access')):
        t, rest = first_bold(ch)
        if t:
            return box('procedure', render(rest, c2), inline(t.rstrip(':')))
        return box('procedure', render(rest, c2), 'Good to know')
    if ic == '💡' or (not ic and nd.color == 'gray_bg'):
        return box('tip', render(ch, c2))
    if ic == '⚠':
        return box('caution', render(ch, c2))
    if ic == '📝':
        t, rest = first_bold(ch)
        return render(rest, c2)
    if ic == '✅':
        return render(ch, c2)
    return box('tip', render(ch, c2))

def render_heading(nd, ctx):
    t = nd.text
    if ctx.get('stop_at_exercises') and 'Exercises and solutions' in t:
        return None
    if nd.level == 2:
        m = re.match(r'^([\dR]+\.\d+)\s+(.*)$', t)
        if m:
            return r'\section{' + inline(m.group(2)) + r'}' + '\n' + r'\label{sec:' + m.group(1) + '}'
        m = re.match(r'^(\d+)\.\s+(.*)$', t)
        if m:
            return r'\section{' + inline(m.group(2)) + '}'
        return r'\section{' + inline(t) + '}'
    if nd.level == 3:
        return r'\subsection{' + inline(t) + '}'
    return r'\subsubsection*{' + inline(t) + '}'

# --------------------------------------------------------------- pages
def load(pid):
    t = open(os.path.join(SRC, pid + '.md'), encoding='utf-8').read()
    m = re.search(r'<content>\n(.*)</content>', t, re.S)
    return m.group(1).split('\n')

def cut_after_exercises(nodes):
    out = []
    for n in nodes:
        if n.kind == 'h' and 'xercises and solutions' in n.text: break
        out.append(n)
    while out and out[-1].kind == 'hr': out.pop()
    return out

def theory(pid, title, label):
    nodes = cut_after_exercises(parse(load(pid)))
    body = render(nodes, {})
    return (f'%{"=" * 78}\n\\chapter{{{title}}}\n\\label{{{label}}}\n%{"=" * 78}\n\n' + body + '\n')

def solutions(pid):
    nodes = parse(load(pid))
    out = []
    i = 0
    # skip intro callout
    groups = []
    cur = None
    for n in nodes:
        if n.kind == 'h' and n.level == 2 and re.match(r'^(Practice exercise|Exercise)', n.text):
            cur = {'title': n.text, 'nodes': []}; groups.append(cur); continue
        if cur is not None and n.kind != 'hr':
            cur['nodes'].append(n)
    for g in groups:
        m = re.match(r'^(?:Practice exercise|Exercise) [R\d]+\.\d+ – (.*)$', g['title'])
        title = inline(m.group(1)) if m else inline(g['title'])
        prob, sol = [], []
        seen_result = False
        for n in g['nodes']:
            ic = getattr(n, 'icon', '').replace('\ufe0f', '')
            if n.kind == 'callout' and ic == '✅': seen_result = True
            if n.kind == 'toggle': seen_result = True
            (sol if seen_result else prob).append(n)
        ctx = {'inbox': False}
        FIGCTX[0] = False
        out.append(r'\begin{exercise}[' + title + ']\n' + render(prob, ctx) + '\n' + r'\end{exercise}')
        out.append(r'\begin{solution}' + '\n' + render(sol, ctx) + '\n' + r'\end{solution}')
    return '\n\n'.join(out) + '\n'

FIGS_USED = {}
P = dict(main='3ff96a8cce6f81d9830dfcb93ce4bfc8',
         L1='3ff96a8cce6f815ab49df553e341cb5f', S1='3ff96a8cce6f819ab82eddbdbea4f10c',
         L2='3ff96a8cce6f818e8744cf34629947be', S2='3ff96a8cce6f81bd8bf2e7e350ab8c9c',
         L3='3ff96a8cce6f8141b050ec0fa7949216', S3='3ff96a8cce6f81d29071f659adef2761',
         L4='3ff96a8cce6f81be8e80e6cc1e36dfe4', S4='3ff96a8cce6f81cf938cef6e9917e02f',
         R='3ff96a8cce6f8181851bc80a25b89924', SR='3ff96a8cce6f81f398ecee507149c237',
         blocks='3ff96a8cce6f814d864ed408543cfc32', access='40296a8cce6f816b9e04d00b9274dc83')

CH = [('L1', 'S1', 'Lesson1', 'Introduction to process simulation and physical properties', 'ch:L1'),
      ('L2', 'S2', 'Lesson2', 'Heat exchangers and pressure changers', 'ch:L2'),
      ('L3', 'S3', 'Lesson3', 'Distillation, absorption and sensitivity analysis', 'ch:L3'),
      ('L4', 'S4', 'Lesson4', 'Reactors, recycle and optimisation', 'ch:L4')]

HDR = '% {what} – converted from Notion on 30 Nov 2026. This file is the source from now on.\n'

def write(name, txt):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(txt)

for lp, sp, fn, title, label in CH:
    t = theory(P[lp], title, label)
    t += '\n%' + '-' * 78 + '\n\\section{Exercises and solutions}\n\\label{sec:' + lp[1] + '-exercises}\n' \
         '\\begingroup\\solutionfigures\n\\input{Solutions_' + lp + '}\n\\endgroup\n'
    write(fn + '.tex', HDR.format(what=f'Lesson {lp[1]}') + t)
    write('Solutions_' + lp + '.tex', HDR.format(what=f'Exercises and solutions of Lesson {lp[1]}') +
          '% \\begin{exercise}[title] ... \\end{exercise}   problem statement\n'
          '% \\begin{solution} ... \\end{solution}          result and approach (switch \\solutionstrue/false in main.tex)\n\n'
          + solutions(P[sp]))

# review session: chapter R
t = theory(P['R'], 'Review session -- practice for the test', 'ch:review')
t = t.replace('\\chapter{', '\\renewcommand{\\thechapter}{R}\n\\chapter{', 1)
t += '\n\\section{Practice exercises and solutions}\n\\input{Solutions_Review}\n'
write('Review.tex', HDR.format(what='Review session') + t)
write('Solutions_Review.tex', HDR.format(what='Practice exercises of the review session') + solutions(P['SR']))

# appendices
t = theory(P['blocks'], 'Overview of Aspen Plus blocks', 'ch:blocks')
write('Blocks.tex', HDR.format(what='Appendix: overview of blocks') + t)
t = render(parse(load(P['access'])), {'access': True})
t = '%' + '=' * 78 + '\n\\chapter{Access to Aspen Plus -- terminal server and computer rooms}\n\\label{ch:access}\n%' + '=' * 78 + '\n\n' + t + '\n'
write('Access.tex', HDR.format(what='Appendix: access to Aspen Plus') + t)

# preface from the toggle on the main page
nodes = parse(load(P['main']))
tog = next(n for n in nodes if n.kind == 'toggle')
pref = render(tog.children, {})
write('Preface.tex', HDR.format(what='Preface') + '\\chapter*{Preface}\n\\addcontentsline{toc}{chapter}{Preface}\n\n' + pref + '\n')

import json
json.dump(FIGS_USED, open(os.path.join(OUT, '.figs.json'), 'w'), indent=1)
print('figures used:', len(FIGS_USED))
