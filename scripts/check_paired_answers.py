"""Verify question/answer coverage, default collapse, and fragment IDs."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parent.parent
EXPECTED=[
 (4,13,0),(9,13,0),(8,13,0),(8,12,0),(10,12,0),
 (3,12,8),(3,12,8),(0,12,8),(0,12,6)]
class Parse(HTMLParser):
 def __init__(self, text):
  super().__init__()
  self.ids=Counter()
  self.links=[]
  self.kinds=Counter()
  self.open=[]
  self.feed(text)
 def handle_starttag(self, tag, attrs):
  d=dict(attrs)
  if 'id' in d:
   self.ids[d['id']]+=1
  if tag=='a' and (d.get('href') or '').startswith('#'):
   from urllib.parse import unquote
   self.links.append(unquote(d['href'][1:]))
  if tag=='details' and 'data-answer-kind' in d:
   self.kinds[d['data-answer-kind']]+=1
   if 'open' in d:self.open.append(d)
for n,expected in enumerate(EXPECTED,1):
 page=ROOT/f'unit-{n:02d}.html'
 text=page.read_text()
 p=Parse(text)
 got=tuple(p.kinds[k] for k in ('homework','practice','supplement'))
 assert got==expected,(page.name,got,expected)
 assert not p.open,(page.name,p.open)
 assert not [k for k,count in p.ids.items() if count>1 and k.startswith(('paired-','supplement-'))],(page.name,p.ids)
 assert not [link for link in p.links if link.startswith(('paired-','supplement-')) and link not in p.ids],page.name
 for m in re.finditer(r'<li class="book-question" id="([^"]+)">(.*?)</li>\s*(?=<li class="book-question"|</ol>)',text,re.S):
  assert m[2].count('data-answer-kind=')==1,(page.name,m[1])
 assert len(re.findall(r'<li class="book-question" id="',text))==sum(expected[:2])
 print(f'{page.name}: homework={got[0]}, practice={got[1]}, supplement={got[2]}')
p=Parse((ROOT/'AM_调幅与效率.html').read_text())
assert p.kinds['topic']==2 and not p.open
print('AM topic: 2')
