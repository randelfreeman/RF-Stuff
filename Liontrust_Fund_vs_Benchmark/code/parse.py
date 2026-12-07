import json, re, sys, os
from bs4 import BeautifulSoup
out={}
for slug in [l.strip() for l in open('slugs.txt') if l.strip()]:
    p=f'pages/{slug}.html'
    if not os.path.exists(p): continue
    s=open(p,encoding='utf-8',errors='ignore').read()
    soup=BeautifulSoup(s,'lxml')
    rec={'slug':slug,'url':f'https://www.liontrust.com/funds/{slug}'}
    h1=soup.find('h1'); rec['h1']=h1.get_text(' ',strip=True) if h1 else None
    for comp,key in [('BC036CumulativePerformanceTable','cum'),('BC036DiscretePerformanceTable','disc')]:
        tabs=[]
        for div in soup.find_all('div',attrs={'data-component':comp}):
            t={'notes':[p.get_text(' ',strip=True) for p in div.find_all('p')],
               'rows':[[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])] for tr in div.find_all('tr')]}
            tabs.append(t)
        rec[key]=tabs
    # metadata from embedded json
    def grab(field):
        m=re.search(r'"'+field+r'":\{"value":"([^"]*)"',s)
        return m.group(1) if m else None
    for f in ['legacyFund_BenchmarkName','legacyFund_Sector','legacyFund_Isin','legacyFund_CitiCode','legacyFund_Name','legacyFund_LaunchDate','legacyFund_LaunchDateByAuthor','legacyFund_TypeCode','legacyFund_Currency','legacyFund_BenchmarkTypeCode']:
        rec[f]=grab(f)
    # fund size text
    m=re.search(r'Fund size[^0-9£$€]{0,200}([£$€][0-9.,]+\s?[mbMB]n?)',soup.get_text(' '))
    rec['fund_size']=m.group(1) if m else None
    out[slug]=rec
json.dump(out,open('parsed.json','w'),indent=1)
for slug,r in out.items():
    print('#',slug,'|',r['legacyFund_Name'],'| BM:',r['legacyFund_BenchmarkName'],'| Sec:',r['legacyFund_Sector'],'| ISIN',r['legacyFund_Isin'],'| size',r['fund_size'])
    for t in r['cum']:
        print('  CUM note:',(t['notes'][0][:90] if t['notes'] else ''))
        for row in t['rows']: print('   ',row)
