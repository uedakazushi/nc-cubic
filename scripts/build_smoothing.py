"""Build the independent Veronese smoothing manuscript with LuaLaTeX."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
NAME = 'veronese-smoothing'

if __name__ == '__main__':
    (ROOT / 'build').mkdir(exist_ok=True)
    subprocess.run(['latexmk', '-lualatex', f'papers/{NAME}.tex'],
                   cwd=ROOT, check=True)
    log = (ROOT / 'build' / (NAME + '.log')).read_text(errors='replace')
    for pattern in ('undefined references', 'multiply defined', 'Missing character:',
                    'undefined on input line', 'LABELS NOT IMPORTED', 'Overfull '):
        if pattern in log:
            raise RuntimeError('check ' + pattern + ' in build/' + NAME + '.log')
    print('Verified stand-alone references and typesetting:', NAME)
