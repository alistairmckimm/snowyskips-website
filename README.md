# Snowy Skips website — generator source (branch `source`)

Not served by GitHub Pages (Pages serves `main`). This branch holds the scripts and images that build the site.

1. `sh setup.sh` — restores <base>/site and /tmp/blobmap.json
2. Build: `cd <base>/site && LIVE=1 python3 build_site.py && python3 -I gen_towns.py && python3 -I gen_pages.py`
2b. Transport page: `python3 tools/transport_page.py <base>/website-live && python3 tools/add_transport_nav.py <base>/website-live`
3. Deploy: clone `main` to <base>/repo, delete everything except .git, .nojekyll, README.md, copy <base>/website-live/* in, commit, push.

- `site/project/*.dc.html` — page sections
- `site/gen_pages.py` — splits into pages, FAQ, articles (`mains[...]`, `PAGES`, `META`), sitemap
- `site/gen_towns.py`, `site/towns.py` — town pages
- After editing source, commit back to this branch.
