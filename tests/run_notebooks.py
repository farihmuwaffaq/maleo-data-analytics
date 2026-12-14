"""Execute all demo notebooks and report pass/fail."""
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

REPO = Path(__file__).resolve().parents[1]
NBS = sorted(REPO.glob("projects/*/notebooks/*.ipynb"))

results = []
for nb_path in NBS:
    nb = nbformat.read(nb_path, as_version=4)
    client = NotebookClient(nb, timeout=300, kernel_name="python3")
    rel = nb_path.relative_to(REPO)
    try:
        client.execute()
        nbformat.write(nb, nb_path)
        results.append((str(rel), "PASS", ""))
    except Exception as e:
        results.append((str(rel), "FAIL", str(e)[:500]))

for rel, status, err in results:
    print(f"{status} {rel}" + (f" :: {err}" if err else ""))
sys.exit(0 if all(s == "PASS" for _, s, _ in results) else 1)
