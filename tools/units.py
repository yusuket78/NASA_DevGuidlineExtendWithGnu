from pathlib import Path
import re,csv,json
def layout(id):
 for i,l in enumerate(Path('work/layout/'+id+'.tsv').read_text().splitlines(),1):
  a,b,c,d,t=l.split('\t',4)
  if t.strip():yield i,float(a),float(b),float(c),float(d),t.strip()
def csvout(path,fields,rows):
 with open(path+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def flat(lines):return re.sub(r'\s+',' ',' '.join(l[-1] for l in lines))
matrix={}
for p in range(17,48):
 lines=list(layout('N%03d'%p))
 keys=[(y,t) for i,x,y,z,h,t in lines if 120<x<160 and re.fullmatch('[0-9]{3}[a-d]?',t)]
 for y,k in keys:
  sec=next((t for i,x,v,z,h,t in lines if x<100 and abs(v-y)<3),'?')
  matrix[k]=[sec,[],[]]
 for i,x,y,z,h,t in sorted(lines,key=lambda r:(-round(r[2]/4),r[1])):
  if y> (442 if p==17 else 493) or y<42 or x<165:continue
  prior=[k for v,k in keys if v>=y-3]
  if prior:key=prior[-1]
  if not prior and p==17:continue
  matrix[key][1+(x>=414)].append((p,i,t))
groups=[];sec='';titles={}
for p in range(5,81):
 for i,x,y,z,h,t in layout('G%03d'%p):
  if y>715:continue
  if t.startswith('Appendix A GNU'):break
  m=re.match(r'^([1-8](?:\.\d+){0,2}) [A-Z]',t)
  if m and h>10:
   sec=m[1];titles[sec]=t;head=True;continue
  if head and h>11:titles[sec]+=' '+t;continue
  new=head or (p==prev and (yy-y>16.7 or (104<x<106 and yy-y>14))) or (p!=prev and (x<91 and sec=='4.10' or 104<x<106 or re.search('[.!?]$',last)))
  if sec=='4.10' and x==90 and t.startswith('‘'):new=True
  if new:groups.append((sec,[]))
  groups[-1][1].append((p,i,t))
  head=False;prev=p;yy=y;last=t
if __name__=='__main__':
 for k,(s,l,r) in matrix.items(): print(k,s,flat(l)[:55],flat(r)[:14])
 print(' '.join(titles))
 for j,(s,l) in enumerate(groups,1):print(j,s,flat(l)[:65])
# Exclude table subsection headings that are not part of a requirement.
for k,(sec,left,right) in matrix.items():
 for n,(p,i,t) in enumerate(left):
  if t.startswith(('Software Cost Estimation','Software Schedules','Software Training','Software Classification Assessments','Software Assurance and Software Independent','Safety-critical Software','Automatic Generation of Software Source Code','Software Development Processes and Practices','Software Reuse','Software Cybersecurity','Software Bi-Directional Traceability','Software Requirements','Software Architecture','Software Design','Software Implementation','Software Testing','Software Operations, Maintenance, and','Software Configuration Management','Software Risk Management','Software Peer Reviews/Inspections','Software Measurements','Software Non-conformance or Defect')) and n and left[n-1][2].endswith(('.','X')):
   del left[n:];break
