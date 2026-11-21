#!/bin/sh
# Download every djorion.fi post in the "radio" category (id 3916) via the WordPress REST API.
set -eu
cd "$(dirname "$0")"
mkdir -p raw
p=1
while :; do
  out="raw/radio_$p.json"
  code=$(curl -s -m 60 -o "$out" -w '%{http_code}' \
    "https://www.djorion.fi/wp-json/wp/v2/posts?categories=3916&per_page=100&page=$p&_fields=id,date,link,title,content")
  [ "$code" = 200 ] || { rm -f "$out"; break; }
  p=$((p+1)); sleep 1
done
echo "fetched $((p-1)) pages"
