# KCMSBL site pages

League pages (rules, league info, join the league, champions, playoffs, World Series) hosted
on GitHub Pages at **https://pages.kcmsbl.com** and embedded into the HomeTeamsOnline site
(www.kcmsbl.com) with one `<iframe>` line per page. Change a page here, push, and the HTO page
shows the new version. No re-pasting.

## Layout
- `pages/` - each page exactly as it would go into the HTO editor (edit these)
- `docs/` - built site that GitHub Pages serves (don't edit; run the build)
- `build.py` - wraps `pages/` into full web pages in `docs/`, adds `CNAME`
- `embed.html` - the line(s) to paste into an HTO custom page

## Update a page
```
python3 build.py
git add -A && git commit -m "..." && git push
```
GitHub Pages updates in about a minute.

## Setup (once)
- GitHub: Settings > Pages > Deploy from a branch > `main` / `/docs`; Custom domain
  `pages.kcmsbl.com`; Enforce HTTPS.
- Namecheap (kcmsbl.com > Advanced DNS): CNAME, host `pages`, value `jamesjones291986.github.io`.
