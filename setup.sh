#!/bin/sh
# Restore the Snowy Skips site generator next to this checkout.
# Usage: git clone -b source <repo> <base>/srcpkg && sh <base>/srcpkg/setup.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
BASE=${SITE_BASE:-$(dirname "$HERE")}
rm -rf "$BASE/site" && cp -r "$HERE/site" "$BASE/site"
python3 -c "import json,sys; d=json.load(open('$HERE/blobmap.json')); json.dump({k:'$HERE/'+v for k,v in d.items()}, open('/tmp/blobmap.json','w'))"
echo "Ready. Build: cd $BASE/site && LIVE=1 python3 build_site.py && python3 -I gen_towns.py && python3 -I gen_pages.py  (output: $BASE/website-live/)"
