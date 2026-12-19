# djorion.fi radio archive

Snapshot of every post in the djorion.fi `radio` category (1289 posts, 2008-01 to 2026-11, fetched 2026-11-21).

- `raw/radio_N.json` — WordPress REST API pages (100 posts each: id, date, link, title, content HTML)
- `tracks.json` — parsed track rows: `{date, post, link, section, artist, title}` (~40k rows from 953 playlist posts)
- `fetch_archive.sh` — re-download `raw/`
- `parse_archive.py` — rebuild `tracks.json`: `python3 parse_archive.py .`

`section` is the playlist heading the track sat under (e.g. `DJ Orion`, `Demokratiaraidat`, `XmiX – <name>`, hour headers in older formats); it is heuristic, not normalized.
