import json, statistics as st
s=open('template.html').read()
D=json.load(open('/home/user/RF-Stuff/Liontrust_Fund_vs_Benchmark/raw/funds.json'))
for r in D: r.pop('srcNote',None)
M=json.load(open('meta.json'))
def cnt(p): v=[r['rel'][p] for r in D if r['rel'][p] is not None]; return sum(1 for x in v if x>0),len(v),st.median(v)
b1,n1,_=cnt('y1'); b3,n3,m3=cnt('y3'); b5,n5,m5=cnt('y5')
q45=sum(1 for r in D if r.get('quart') and r['quart'].get('y5')==4); qn5=sum(1 for r in D if r.get('quart') and r['quart'].get('y5'))
fmt=lambda v:('−' if v<0 else '+')+f"{abs(v):.1f}"
rep={'__BEAT5__':str(b5),'__N5__':str(n5),'__BEAT1__':str(b1),'__N1__':str(n1),'__BEAT3__':str(b3),'__N3__':str(n3),'__MED5__':fmt(m5),'__MED3__':fmt(m3),'__Q45__':str(q45),'__QN5__':str(qn5),
     '__SPAR__':M['spAR'].replace('&','&amp;'),'__SPNOTES__':M['spNotes'].replace('&','&amp;')}
for k,v in rep.items(): s=s.replace(k,v)
dj=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
mj=json.dumps({'fr':M['fr'],'overall':M['overall']},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
s=s.replace('__DATA__',dj).replace('__META__',mj)
import re; left=re.findall(r'__[A-Z0-9]+__',s); assert not left, left
open('/home/user/RF-Stuff/Liontrust_Fund_vs_Benchmark/index.html','w').write(s)
print('built',len(s))
