#!/bin/sh
# Download every djorion.fi post in the "radio" category (id 3916) via the WordPress REST API.
set -eu
cd "$(dirname "$0")"
# Download into a staging directory; raw/ is replaced only after every page has succeeded
new="raw/.new"
rm -rf "$new"
mkdir -p "$new"
trap 'rm -rf "$new"' EXIT
tmp="$new/page.tmp"
p=1
while :; do
  code=$(curl -sS -m 60 --retry 3 -o "$tmp" -w '%{http_code}' \
    "https://www.djorion.fi/wp-json/wp/v2/posts?categories=3916&per_page=100&page=$p&_fields=id,date,link,title,content") || {
    echo "page $p: download failed" >&2; exit 1; }
  if [ "$code" = 200 ]; then
    mv "$tmp" "$new/radio_$p.json"
  elif [ "$code" = 400 ] && [ "$p" -gt 1 ] && grep -q rest_post_invalid_page_number "$tmp"; then
    break  # past the last page
  else
    echo "page $p: unexpected HTTP $code" >&2; exit 1
  fi
  p=$((p+1)); sleep 1
done
rm -f raw/radio_*.json "$tmp"
mv "$new"/radio_*.json raw/
echo "fetched $((p-1)) pages"
