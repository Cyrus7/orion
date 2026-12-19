import json,glob,html,re,sys,collections,os
D=sys.argv[1]
SEP=re.compile(r"\s+[\-‐-―−]\s+")
COLON=re.compile(r"\s+:\s+")
def split_outside(sep,t):
  # Split at the first separator outside parentheses: "A (Feat. B – C) – Title"
  for m in sep.finditer(t):
    if t.count('(',0,m.start())<=t.count(')',0,m.start()): return [t[:m.start()],t[m.end():]]
  return None
def split_dash(t):
  # With unbalanced parentheses, fall back to the first dash
  return split_outside(SEP,t) or (SEP.split(t,1) if SEP.search(t) and t.count('(')!=t.count(')') else None)
def split_colon(t):
  # Fallback for "Artist : Title" lines without a separating dash; ignores links and social posts
  if split_dash(t) or re.search(r'://|[@#]',t): return None
  return split_outside(COLON,t)
INVISIBLE=re.compile('[\u200b-\u200d\u2028\u2060\ufeff]')
DATE=re.compile(r'\W*(\d{1,2}\.\s*)?\d{1,2}\.\d{4}\b')  # "25.01.2013 – XmiX: Mat Zo": link to another show
HOURS=re.compile(r'\d{1,2}:\d{2}(\s*[\-‐-―−]\s*\d{1,2}:\d{2})?')
TIMESTAMP=re.compile(r'^\s*\d{1,2}:\d{2}\s+(?=\w)')  # "00:53 Artist – Title" in mix tracklists
NOT_ARTIST=re.compile(r'xmix|areena|uudelleenkuuntelu|toivo (musaa|biisi).*|kesäspecial #\d+',re.I)
def split_index(t):
  # -> (list number or None, is it certain, is it bare ("4 X", not "4. X"), text without it)
  m=re.match(r'[\s*]*(\d{1,3})(?:\s*[.)]\s*|:\s+|-\s+|\s+[\-‐-―−]\s+(?=.*\s[\-‐-―−]\s))(?=\S)',t)
  if m: return int(m[1]),True,False,t[m.end():]
  m=re.match(r'\s*(0\d|\d{1,2}(?=\s{2}|\t))\s+(?=\S)',t)
  if m: return int(m[1]),True,True,t[m.end():]
  m=re.match(r'\s*(\d{1,2})\s+(?=\S)',t)
  if m: return int(m[1]),False,True,t[m.end():]
  return None,False,False,t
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
    found=[]  # (list number, is it certain, is it bare, line without the number, line, section)
    blocks=re.split(r'</?(?:p|h\d|li|ul|ol)(?:\s[^>]*)?>',c)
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
        t=INVISIBLE.sub('',t).strip()
        if DATE.match(t) or re.search(r'http|biisilist|YleX \d',t,re.I): continue
        t=TIMESTAMP.sub('',t)
        found.append((*split_index(t),t,sec))
    for i,(n,sure,_,rest,t,sec) in enumerate(found):
      # "4 Strings" is an artist, "4 Tomcraft" between 3 and 5 is a list number
      near=[x[0] for x in found[max(0,i-2):i]+found[i+1:i+3] if x[2]]
      numbered=n is not None and (sure or n-1 in near or n+1 in near)
      if numbered: t=rest
      parts=split_dash(t) or split_colon(t)
      if not parts: continue
      a,ti=[x.strip(' "“”') for x in parts]
      if not a or not ti or HOURS.fullmatch(a) or NOT_ARTIST.fullmatch(a) or ti.strip('.')=='Yle Areena': continue
      # Long unnumbered lines are prose; numbered ones are mashup credits
      if not numbered and (len(a)>80 or len(ti)>120): continue
      rows.append(dict(date=p['date'][:10],post=title,link=p['link'],section=sec,artist=a,title=ti))
if not rows: sys.exit('no tracks parsed (tracks.json left unchanged)')
json.dump(rows,open(D+'/tracks.json','w'),ensure_ascii=False)
print('posts',posts,'rows',len(rows))
print(collections.Counter(r['section'] for r in rows).most_common(40))
