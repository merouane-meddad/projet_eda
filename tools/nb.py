"""Build + execute a notebook from a '# %%' / '# %% [markdown]' percent-format .py file.
Usage: python tools/nb.py notebooks/01_x.py   -> writes and executes notebooks/01_x.ipynb"""
import sys, re
from pathlib import Path
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

src = Path(sys.argv[1]); text = src.read_text(encoding="utf-8")
parts = re.split(r"^# %%(.*)$", text, flags=re.M)
nb = nbformat.v4.new_notebook(); cells = []
for hdr, body in zip(parts[1::2], parts[2::2]):
    body = body.strip("\n")
    if "[markdown]" in hdr:
        md = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in body.splitlines())
        cells.append(nbformat.v4.new_markdown_cell(md))
    else:
        cells.append(nbformat.v4.new_code_cell(body))
nb.cells = cells
ExecutePreprocessor(timeout=3600, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(src.parent.parent)}})
out = src.with_suffix(".ipynb"); nbformat.write(nb, out); print("wrote", out)
