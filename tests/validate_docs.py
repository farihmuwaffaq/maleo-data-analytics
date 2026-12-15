"""Validate documentation assets: links, SVG/PNG, Mermaid syntax, bilingual coverage, secrets."""
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []

# SVG well-formed, PNG valid, Mermaid source present
svg = ROOT / "docs" / "assets" / "system-architecture.svg"
try:
    ET.parse(svg)
except ET.ParseError as e:
    errors.append(f"SVG parse: {e}")

png = ROOT / "docs" / "assets" / "system-architecture.png"
if not png.exists() or png.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
    errors.append("PNG missing or invalid")

mmd = ROOT / "docs" / "assets" / "system-architecture.mmd"
if not mmd.exists():
    errors.append("Mermaid source missing")

# Relative links and image paths in touched markdown
md_files = [ROOT / "README.md", ROOT / "README.id.md",
            ROOT / "docs" / "07-system-architecture.md", ROOT / "docs" / "07-system-architecture.id.md"]
link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
for md in md_files:
    text = md.read_text(encoding="utf-8")
    for target in link_re.findall(text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        if not (md.parent / target.split("#")[0]).resolve().exists():
            errors.append(f"{md.relative_to(ROOT)}: broken link {target}")

# READMEs embed the SVG with a relative path and keep all six projects + docs 01-06
for name in ("README.md", "README.id.md"):
    text = (ROOT / name).read_text(encoding="utf-8")
    if "docs/assets/system-architecture.svg" not in text:
        errors.append(f"{name}: missing architecture diagram embed")
    for slug in ("01-database-to-spreadsheet-automation", "02-social-media-scraping", "03-social-listening",
                 "04-competitor-benchmarking", "05-social-media-reporting", "06-kol-campaign-analysis"):
        if slug not in text:
            errors.append(f"{name}: missing project {slug}")
    for doc in ("01-overview", "02-data-sources", "03-metric-definitions", "04-reporting-workflow",
                "05-quality-control", "06-foldering-naming"):
        if f"docs/{doc}.md" not in text:
            errors.append(f"{name}: missing doc link {doc}")

# No secrets / confidential markers in new docs
secret_re = re.compile(r"(CH_PASS\s*=\s*\S+|password\s*[:=]\s*\S+|ghp_\w+|sk-\w{20,}|AKIA[0-9A-Z]{16}|BEGIN (RSA|OPENSSH) PRIVATE KEY)", re.I)
for md in md_files:
    for m in secret_re.finditer(md.read_text(encoding="utf-8")):
        errors.append(f"{md.relative_to(ROOT)}: secret-like pattern {m.group(0)[:30]}")

# Mermaid syntax via mmdc when installed; sandboxed hosts may need a Chrome path config
mmdc = shutil.which("mmdc")
if mmdc:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "arch.svg"
        cmd = [mmdc]
        cfg = Path(tempfile.gettempdir()) / "opencode" / "puppeteer.json"
        if cfg.exists():
            cmd += ["-p", str(cfg)]
        r = subprocess.run(cmd + ["-i", str(mmd), "-o", str(out)], capture_output=True, text=True)
        if r.returncode != 0 or not out.exists():
            errors.append(f"mermaid render failed: {r.stderr[-200:]}")

if errors:
    print("FAIL")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("PASS docs validation")
