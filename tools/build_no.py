"""Build no/index.html (Norwegian page) from index.html.

Run after every change to index.html:  python tools/build_no.py
The Norwegian texts come from the T.no table in index.html, so only edit them there.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

# --- Norwegian strings from the T.no table in the page script ---
block = re.search(r"const T = \{\s*no: \{(.*?)\n  \}\n\};", src, re.S).group(1)
NO = {k: json.loads(v) for k, v in re.findall(r'"([\w-]+)":\s*("(?:[^"\\]|\\.)*")', block)}

HEAD_NO = {
    "title": "BIMEasy (beta) · rask IFC-viewer og modellkontroll for Windows, uten nett",
    "description": "BIMEasy åpner flere IFC-modeller samtidig, finner kollisjoner og for små avstander, sammenligner versjoner, tar ut mengder og viser en 2D-plan med PDF under. Uten nett, for Windows. Gratis å bruke nå.",
    "og:title": "BIMEasy · IFC-viewer og modellkontroll for Windows",
    "og:description": "Samle IFC-modeller, finn kollisjoner og avstander, sammenlign versjoner, 2D-plan med PDF, BCF. Uten nett, for Windows.",
}

out = src
out = out.replace('<html lang="en">', '<html lang="nb">', 1)
out = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(HEAD_NO["title"], quote=False), out, count=1, flags=re.S)
out = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(HEAD_NO["description"]), out, count=1)
out = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(HEAD_NO["og:title"]), out, count=1)
out = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(HEAD_NO["og:description"]), out, count=1)
out = out.replace('<link rel="canonical" href="https://bimeasy.no/">', '<link rel="canonical" href="https://bimeasy.no/no/">', 1)
out = out.replace('<meta property="og:url" content="https://bimeasy.no/">', '<meta property="og:url" content="https://bimeasy.no/no/">', 1)
out = out.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="website">\n<meta property="og:locale" content="nb_NO">', 1)

# --- texts and alt texts ---
def text_sub(m):
    key = m.group(3)
    return m.group(1) + html.escape(NO[key], quote=False) + m.group(5) if key in NO else m.group(0)
out = re.sub(r'(<(\w+)\b[^>]*\bdata-i18n="([\w-]+)"[^>]*>)(.*?)(</\2>)', text_sub, out, flags=re.S)

def alt_sub(m):
    tag, key = m.group(0), m.group(1)
    if key not in NO:
        return tag
    return re.sub(r'\balt="[^"]*"', 'alt="%s"' % html.escape(NO[key]), tag, count=1)
out = re.sub(r'<img\b[^>]*\bdata-i18n-alt="([\w-]+)"[^>]*>', alt_sub, out)

# --- show Norwegian release notes, hide English ---
out = re.sub(r'(<\w+\b[^>]*data-block="no"[^>]*?) hidden>', r'\1>', out)
out = re.sub(r'(<\w+\b[^>]*data-block="en"[^>]*?)>', r'\1 hidden>', out)

# --- language buttons: NO is this page, EN goes to the English page ---
out = out.replace('data-lang="en" aria-pressed="true"', 'data-lang="en" aria-pressed="false"', 1)
out = out.replace('data-lang="no" aria-pressed="false"', 'data-lang="no" aria-pressed="true"', 1)

# --- relative links up one folder ---
out = re.sub(r'\b(src|href)="(?!https?:|#|/|mailto:|data:)([^"]+)"', r'\1="../\2"', out)

# --- script: this page is always Norwegian; EN opens the English page ---
start_logic = re.search(r'document\.querySelectorAll\("\.langs button"\)\.forEach\(b => b\.addEventListener.*?setLang\(start\);', out, re.S)
out = out.replace(start_logic.group(0),
    'document.querySelectorAll(".langs button").forEach(b => b.addEventListener("click", () => {\n'
    '  try { localStorage.setItem("lang", b.dataset.lang); } catch (e) { /* storage is optional */ }\n'
    '  if (b.dataset.lang === "en") location.href = "../";\n'
    '}));', 1)

out = out.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<!-- Generated from index.html by tools/build_no.py. Do not edit by hand. -->', 1)
(ROOT / "no").mkdir(exist_ok=True)
(ROOT / "no" / "index.html").write_text(out, encoding="utf-8")
missing = sorted(set(re.findall(r'data-i18n="([\w-]+)"', src)) - set(NO))
print("no/index.html written; keys without Norwegian text:", missing)
