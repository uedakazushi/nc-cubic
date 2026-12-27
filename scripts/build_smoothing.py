"""Typeset the self-contained smoothing text from its unique sources (v98)."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build'
NAME = 'veronese-smoothing'
SECTIONS = ('base', 'smoothing', 'transversality', 'moduli')


def prepare():
    paper = ROOT / 'papers'
    sources = [paper / 'sections' / ('determinant_' + n + '.tex') for n in SECTIONS]
    body = '\n'.join(p.read_text() for p in sources)
    body = re.sub(r'\\input\{(papers/sections/[^}]+)\}',
                  lambda m: (ROOT / m[1]).read_text(), body)
    assert r'\input{' not in body and r'\paperref' not in body
    body = re.sub(r'^% !TEX root.*$', '', body, flags=re.M)
    body = body.replace(r'\subsection{', r'\section{')
    refs = set(re.findall(r'\\(?:eqref|ref|pageref)\{([^}]+)\}', body))
    labels = re.findall(r'\\label\{([^}]+)\}', body)
    assert refs <= set(labels) and len(labels) == len(set(labels))
    keys = set(re.findall(r'\\cite(?:\[[^\]]*\])?\{([^}]+)\}', body))
    bibliography = (paper / 'references.tex').read_text()
    entries = re.split(r'(?=\\bibitem\{)', bibliography.split(r'\end{thebibliography}')[0])
    selected = {m[1]:item.strip() for item in entries
                if (m := re.match(r'\\bibitem\{([^}]+)\}', item)) and m[1] in keys}
    assert set(selected) == keys, keys - set(selected)
    assert all('NCCubic' not in k for k in keys)
    title = r"""\input{papers/common/preamble.tex}
\title{次数一 del Pezzo 三様体の Kuznetsov 成分から\\三次五様体の成分への同時平滑化}
\author{}
\date{2026年12月28日・研究稿 v98}
\begin{document}
\maketitle
\begin{abstract}
複素数体上で次数一 del Pezzo 三様体のモジュライスタックを考える。
行列式直線束の零切断の近傍に相対 smooth proper dg 圏を構成する。
零切断上では普遍三様体の Kuznetsov 成分を得る。
その外では三次五様体のモジュライへのエタール射を通じて三次五様体族の成分を得る。
Serre 関手に付随する三重積がこの二種類の成分を区別し、零切断を重複度一で検出する。
さらに普遍特殊圏を保つ直積上の同時平滑化は存在しない。
構成の要点は対称行列式の因子化の自己射代数に微分で閉じた格子を取り、
相対対角の完全性を格子の厚生成と周期の剰余分解で証明することである。
\end{abstract}
"""
    return (title + body + '\n' + entries[0] + '\n\n'.join(selected.values())
            + '\n\\end{thebibliography}\n\\end{document}\n')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    tex = OUT / (NAME + '.tex')
    tex.write_text(prepare())
    subprocess.run(['latexmk', '-lualatex', '-outdir=build', str(tex.relative_to(ROOT))],
                   cwd=ROOT, check=True)
    log = (OUT / (NAME + '.log')).read_text(errors='replace')
    for pattern in ('undefined references', 'multiply defined', 'Missing character:',
                    'undefined on input line', 'Overfull '):
        if pattern in log:
            raise RuntimeError('check ' + pattern + ' in ' + str(OUT / (NAME + '.log')))
    print('Verified stand-alone references and typesetting:', NAME)
