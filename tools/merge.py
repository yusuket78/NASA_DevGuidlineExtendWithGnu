"""Append local Quartz pages to the fixed GNU input while retaining its font mappings."""
import re,zlib,json
from pathlib import Path
base=Path('input/GNU_Coding_Standards.pdf').read_bytes()
def number(a):return str(a).encode()
def xref(b):return int(re.findall(rb'startxref\s+(\d+)',b)[-1])
def stream(b):return zlib.decompress(b.split(b'stream\n',1)[1])
X=stream(base[xref(base):])
def entry(n):
 row=X[n*5:n*5+5]
 return row[0],int.from_bytes(row[1:4],'big'),row[4]
def lookup(n):
 t,v,j=entry(n)
 if t==1:return base[v:].split(b'endobj',1)[0].split(b'obj',1)[1].strip()
 raw=lookup(v);body=stream(raw);first=int(re.search(rb'/First\s+(\d+)',raw)[1])
 idx=list(map(int,body[:first].split()))
 assert idx[2*j]==n
 return body[first+idx[2*j+1]:first+idx[2*j+3] if 2*j+3<len(idx) else None].strip()
print(lookup(1185)[:400])
print(lookup(1148))
q=Path('work/part.pdf').read_bytes()
start=xref(q);lines=q[start:].splitlines();size=int(lines[1].split()[1]);shift=1187
loc=sorted((int(lines[2+i].split()[0]),i) for i in range(1,size))
objs={i+shift:b"null" for a,i in loc if not a};loc=[(a,i) for a,i in loc if a];loc.append((start,0))
def ref(n):return number(n)+b' 0 R'
for (a,i),(b,_) in zip(loc,loc[1:]):
 raw=q[a:b].strip()
 assert raw.startswith(number(i)+b' 0 obj') and raw.endswith(b'endobj'),(i,a,b,raw[:60],raw[-60:])
 head,sep,tail=raw.split(b'obj',1)[1][:-6].strip().partition(b'stream\n')
 objs[i+shift]=re.sub(rb'(?<!\d)(\d+)\s+0\s+R\b',lambda m:ref(int(m[1])+shift),head)+sep+tail
root=int(re.search(rb'/Root (\d+) 0 R',q[start:])[1])+shift
p=int(re.search(rb'/Pages (\d+) 0 R',objs[root])[1])
def leaves(n):
 obj=objs[n] if n in objs else lookup(n)
 if re.search(rb'/Type\s*/Page\b',obj):return [n]
 return [z for k in re.findall(rb'(\d+)\s+0\s+R',re.search(rb'/Kids\s*\[([^]]+)',obj)[1]) for z in leaves(int(k))]
pages=leaves(p)+leaves(1148)
assert len(pages)==178
top=max(objs)+1;book=top+1
for k in [p,1148]:
 obj=objs.get(k) or lookup(k)
 objs[k]=b'<< /Parent '+ref(top)+b' '+obj[2:]
objs[top]=b'<< /Type /Pages /Count 178 /Kids ['+ref(p)+b' 1148 0 R] >>'
objs[root]=b'<< /Type /Catalog /Pages '+ref(top)+b' /Outlines '+ref(book)+b' /Names 1184 0 R /PageMode /UseOutlines >>'
titles=[(i,s['name'] if i else '目次') for i,s in enumerate(json.load(open('work/layout.json')))]
titles.extend([(24,'原典 N　NASA-STD-8739.8B'),(40,'N17　表1'),(71,'N48　IV&V'),(81,'N58　付録A'),(89,'原典 G　GNU Coding Standards'),(168,'G80　GNU Free Documentation License')])
objs[book]=b'<< /Type /Outlines /Count 30 /First '+ref(book+1)+b' /Last '+ref(book+30)+b' >>'
for i,(pos,title) in enumerate(titles,1):
 n=book+i
 objs[n]=b'<< /Title <FEFF'+title.encode('utf-16be').hex().encode()+b'> /Parent '+ref(book)+(b' /Prev '+ref(n-1) if i>1 else b'')+(b' /Next '+ref(n+1) if i<30 else b'')+b' /Dest ['+ref(pages[pos])+b' /Fit] >>'
out=bytearray(base+b'\n');offsets={}
for i,obj in sorted(objs.items()):
 offsets[i]=len(out)
 out+=number(i)+b' 0 obj\n'+obj+b'\nendobj\n'
x=len(out);last=max(objs)+1;offsets[last]=x
table=b''.join(b'\x01'+offsets[i].to_bytes(3,'big')+b'\x00' if i in offsets else X[i*5:i*5+5] for i in range(last+1))
assert len(table)==5*(last+1)
out+=number(last)+b' 0 obj\n<< /Type /XRef /W [1 3 1] /Length '+number(len(table))+b' /Size '+number(last+1)+b' /Root '+ref(root)+b' /Info '+ref(int(re.search(rb'/Info (\d+) 0 R',q[start:])[1])+shift)+b' >>\nstream\n'+table+b'\nendstream\nendobj\nstartxref\n'+number(x)+b'\n%%EOF\n'
Path('output/extended.pdf').write_bytes(out)
