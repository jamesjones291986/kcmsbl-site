#!/usr/bin/env python3
"""Build the hosted site (docs/) from the page files in pages/.

pages/ holds each page exactly as it goes into the HomeTeamsOnline editor (a <style> block
plus HTML). This wraps each one into a full web page in docs/ for GitHub Pages
(pages.kcmsbl.com), so HTO can embed it with one <iframe> line:
  - links to other sites open in the full browser window, not inside the frame
  - the page tells HTO its height, so the frame can size itself (see embed.html)
Pages that are already full documents (start with <!DOCTYPE or <html>) get the same two
additions inside their <head>.

    python3 build.py
"""
import html
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC, OUT = ROOT / 'pages', ROOT / 'docs'
DOMAIN = 'pages.kcmsbl.com'

HEAD_EXTRA = """<script>
// Links to other sites (www.kcmsbl.com, forms) open in the full window, not inside the frame;
// links between these pages stay in the frame. Then tell the page embedding this one
// (HomeTeamsOnline) how tall it is, so the frame can fit it.
(function(){function send(){try{parent.postMessage({kcmsblHeight:document.documentElement.scrollHeight,
  page:location.pathname},'*');}catch(e){}}
 window.addEventListener('load',function(){
  [].forEach.call(document.querySelectorAll('a[href]'),function(a){if(a.host&&a.host!==location.host)a.target='_top';});
  send();});
 window.addEventListener('resize',send);setTimeout(send,800);})();
</script>"""

WRAP = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
{extra}
<style>body{{margin:0;font-family:Arial,sans-serif}}</style>
</head>
<body>
{body}
</body>
</html>
"""


def title_of(path: Path) -> str:
    return 'KCMSBL - ' + path.stem.replace('_', ' ').replace('-', ' ').title()


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    pages = sorted(p for p in SRC.rglob('*.html'))
    for p in pages:
        text = p.read_text()
        rel = p.relative_to(SRC)
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        start = text.lstrip()[:20].lower()
        if start.startswith('<!doctype') or start.startswith('<html'):
            out = text.replace('<head>', '<head>\n' + HEAD_EXTRA, 1)
        else:
            out = WRAP.format(title=html.escape(title_of(p)), extra=HEAD_EXTRA, body=text)
        dest.write_text(out)
    (OUT / 'CNAME').write_text(DOMAIN + '\n')
    (OUT / '.nojekyll').write_text('')
    links = ''.join(f'<li><a href="{r}" target="_self">{r}</a></li>'
                    for r in (str(p.relative_to(SRC)) for p in pages))
    (OUT / 'index.html').write_text(
        '<!DOCTYPE html><html><head><meta charset="UTF-8"><title>KCMSBL pages</title></head>'
        f'<body style="font-family:Arial,sans-serif"><h1>KCMSBL pages</h1><ul>{links}</ul></body></html>\n')
    print(f'built {len(pages)} pages into docs/')


if __name__ == '__main__':
    build()
