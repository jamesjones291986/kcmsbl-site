#!/usr/bin/env python3
"""Build the hosted site (docs/) from the page files in pages/.

pages/ holds each page exactly as it goes into the HomeTeamsOnline editor (a <style> block
plus HTML). This wraps each one into a full web page in docs/ for GitHub Pages
(pages.kcmsbl.com), so HTO can embed it with one <iframe> line:
  - links to other sites open in the full browser window, not inside the frame
  - the page tells HTO its height, so the frame can size itself (see embed.html)
  - the same Bootstrap stylesheet HTO loads (14px Helvetica, border-box sizing), because the
    pages were written inside HTO and look wrong without it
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
<link rel="stylesheet" href="https://www.kcmsbl.com/lib/bootstrap/css/bootstrap-3.3.5.min.css">
{extra}
<style>/* what HTO's content box gives a pasted page (measured on the live site) */
body{{margin:0;background:transparent;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:20px;color:#000}}
ul{{padding-left:0}}li{{margin-bottom:8px}}p{{margin:0 0 10px}}a{{color:#000077}}h1,h2,h3,h4,h5,h6{{font-weight:700}}</style>
</head>
<body>
{body}
</body>
</html>
"""


def title_of(path: Path) -> str:
    return 'KCMSBL - ' + path.stem.replace('_', ' ').replace('-', ' ').title()


def embed(rel: str) -> str:
    """The block to paste into an HTO custom page (Source view) for pages/<rel>."""
    return (f'<iframe class="kcmsbl-page" src="https://{DOMAIN}/{rel}" title="KCMSBL" '
            'style="width:100%;height:2400px;border:0" scrolling="no"></iframe>\n'
            '<script>window.addEventListener("message",function(e){if(e.origin!=="https://' + DOMAIN + '"'
            '||!e.data||!e.data.kcmsblHeight)return;document.querySelectorAll("iframe.kcmsbl-page").forEach('
            'function(f){if(f.contentWindow===e.source)f.style.height=(e.data.kcmsblHeight+20)+"px";});});</script>')


def write_embeds(pages):
    lines = ['# HTO embed code, one block per page', '',
             'In HomeTeamsOnline: open the custom page, click **Source** in the editor, replace everything with',
             'the block for that page, save. After that, edits here (python3 build.py, push) show up on the',
             'site by themselves. This list is rewritten by `python3 build.py`.', '']
    for p in pages:
        rel = p.relative_to(SRC).as_posix()
        lines += [f'## {rel}', '```html', embed(rel), '```', '']
    (ROOT / 'EMBEDS.md').write_text('\n'.join(lines))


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
    write_embeds(pages)
    print(f'built {len(pages)} pages into docs/ (embed code for each in EMBEDS.md)')


if __name__ == '__main__':
    build()
