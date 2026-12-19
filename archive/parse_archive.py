import json,glob,html,re,sys,collections,os
D=sys.argv[1]
SEP=re.compile(r"\s+[\-‐-―−]\s+")
COLON=re.compile(r"\s+:\s+")
def split_colon(t):
  # Fallback for "Artist : Title" lines without a dash; ignores colons in parentheses, links and social posts
  if SEP.search(t) or re.search(r'://|[@#]',t): return None
  for m in COLON.finditer(t):
    if t.count('(',0,m.start())<=t.count(')',0,m.start()): return [t[:m.start()],t[m.end():]]
  return None
def txt(s): return html.unescape(re.sub(r'<[^>]+>','',s)).replace('\xa0',' ').strip()
rows=[]; posts=0
files=sorted(glob.glob(D+'/raw/radio_*.json'))
if not files: sys.exit(f'no {D}/raw/radio_*.json files; run fetch_archive.sh first (tracks.json left unchanged)')
for f in files:
  for p in json.load(open(f)):
    title=txt(p['title']['rendered'])
    c=p['content']['rendered']
    if not re.search(r'biisilist|playlist|soittolist',title,re.I) and c.count('djorion-link')<10 and len(SEP.findall(txt(c)))<10: continue
    posts+=1
    sec='?'
    blocks=re.split(r'</p>|<p[^>]*>|<h\d[^>]*>|</h\d>',c)
    for b in blocks:
      lines=re.split(r'<br\s*/?>|\n',b)
      for L in lines:
        m=re.match(r'\s*<strong>(.*?)</strong>\s*$',L)
        t=txt(L)
        if not t: continue
        colon=None if m else split_colon(t)
        if m or (not colon and '–' not in t and ' - ' not in t and len(t)<60 and not SEP.search(t)):
          if m: sec=txt(m.group(1)) or sec
          elif len(t)<45: sec=t
          continue
        parts=colon or SEP.split(t,1)
        if len(parts)!=2: continue
        a,ti=[x.strip(' "“”') for x in parts]
        a=re.sub(r'^\d{1,3}[.)]\s*','',a)
        if not a or not ti or len(a)>80 or len(ti)>120: continue
        if re.search(r'http|biisilist|YleX \d',t,re.I): continue
        rows.append(dict(date=p['date'][:10],post=title,link=p['link'],section=sec,artist=a,title=ti))
if not rows: sys.exit('no tracks parsed (tracks.json left unchanged)')
json.dump(rows,open(D+'/tracks.json','w'),ensure_ascii=False)
print('posts',posts,'rows',len(rows))
print(collections.Counter(r['section'] for r in rows).most_common(40))
