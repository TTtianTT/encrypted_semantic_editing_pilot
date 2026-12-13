"""Round 30 helper (no PDF rasterizer on this system): page text of a PDF in layout mode, for a page-by-page check of the build.
usage: pdf_text.py PDF FIRST LAST OUT"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'round27'))
from symutil import require_slurm
from pypdf import PdfReader

require_slurm(); pdf, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; R = PdfReader(pdf); L = []
for p in range(a - 1, min(b, len(R.pages))):
    L.append(f'\n======== page {p + 1} ========\n' + R.pages[p].extract_text(extraction_mode='layout'))
open(out, 'w').write('\n'.join(L)); print('pages', len(R.pages))
