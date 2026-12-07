import json, re, csv, os
P=json.load(open('parsed.json'))
COLS=['m1','m3','m6','ytd','y1','y3','y5','y10','si']
def num(x):
    x=(x or '').strip().replace(',','')
    if x in ('','-','–'): return None
    try: return float(x)
    except: return None
def rowmap(r): return dict(zip(COLS,[num(v) for v in r[1:10]]))
def is_sector(label):
    return bool(re.match(r'^(IA |Off Mt |FO |FE |AIC )',label))
F=[]  # master list: franchise, user name, bbg name, bbg ticker, slug
def add(fr,name,bbg,tk,slug): F.append(dict(franchise=fr,name=name,bbgName=bbg,ticker=tk.strip(),slug=slug))
fr='Cashflow Solution (European equities)'
add(fr,'Liontrust European Dynamic Fund','LIONTRUST EUROPEAN DYNAM-II','LIOEGWI LN','european-dynamic-fund')
add(fr,'Liontrust GF European Smaller Companies','LITRUST GF EU SMLR COMP-A3AE','LGFESA3 ID','gf-european-smaller-companies-fund')
add(fr,'Liontrust GF European Strategic Equity Fund','LITRUST GF EU STRTG EQ-A4AEU','LGFGSA4 ID','gf-european-strategic-equity-fund')
add(fr,'Liontrust GF Pan European Dynamic Fund','LIONTRUST GF-EURO DYN FD-A10','LIGEDYA ID','gf-pan-european-dynamic-fund')
fr='Economic Advantage'
add(fr,'Liontrust Special Situations Fund','LIONTRUST SPECIAL SITUAT-IIN','LIOSSFI LN','special-situations-fund')
add(fr,'Liontrust UK Growth Fund','LIONTRUST UK GROWTH-IIN','LIOUKGI LN','uk-growth-fund')
add(fr,'Liontrust UK Micro Cap Fund','LIONTRUST UK MICRO CAP FD-IA','LTUMCPI LN','uk-micro-cap-fund')
add(fr,'Liontrust UK Smaller Companies Fund','LIONTRUST UK SMALLER CO-IACC','LIUSCIA LN','uk-smaller-companies-fund')
add(fr,'Liontrust Global Smaller Companies Fund','LIONTRUST GLOBAL SM COS -CAG','NEGMABA LN','global-smaller-companies-fund')
add(fr,'Liontrust GF Special Situations Fund','LIONTRUST GF SPEC SIT-A1ACEU','LUFA1EU ID','gf-special-situations-fund')
add(fr,'Liontrust GF UK Growth Fund','LIONTRUST GF UK GW-C3 AC GBP','LIUKGC3 ID','gf-uk-growth-fund')
fr='Fixed Income'
add(fr,'Liontrust Strategic Bond Fund','LIONTRUST STRATEGIC BD-B ACC','LISTBBA LN','strategic-bond-fund')
add(fr,'Liontrust MA Monthly High Income Fund','LIONT MA MONT HIGH INC-A ACC','AMMIAAN LN','ma-monthly-high-income-fund')
add(fr,'Liontrust SF Corporate Bond Fund','AV INS FD LS SU FU CR BD S14','AVACB14 LN','sustainable-future-corporate-bond-fund')
add(fr,'Liontrust SF Monthly Income Bond Fund','LINTRST SUS FTR MN IN BD-BGG','ATMIBGI LN','sustainable-future-monthly-income-bond-fund')
add(fr,'LT GF Global Short Dated Corp Bond Fund','LIONTRUS GF GLB SD CBF-C5 GB','LIARC5D ID','gf-global-short-dated-corporate-bond-fund')
add(fr,'LT GF High Yield Fund','LITRUST GF HIGH YLD BD-A1DEU','LIHYA1D ID','gf-high-yield-bond-fund')
add(fr,'LT GF Global Corporate Bond Fund','LIONTRST GF GBL CRP BF-B5 UA','LISBB5A ID','gf-global-corporate-bond-fund')
add(fr,'LT GF SF European Corporate Bond Fund','LITRUST GF SUS FUR E C-A8AEU','LISFA8A ID','gf-sustainable-future-european-corporate-bond-fund')
fr='Sustainable Investment'
add(fr,'Liontrust SF Cautious Managed Fund','LIONTRUST SUS FUT CAU MNG-2I','ALCM2NI LN','sustainable-future-cautious-managed-fund')
add(fr,'Liontrust SF Defensive Managed Fund','LIONTRUST SUS FUT DEF MNG-2I','ATSF2NI LN','sustainable-future-defensive-managed-fund')
add(fr,'Liontrust SF Managed Fund','LIONTRUST SUS FUT MNG-2 INC','NUSFMG2 LN','sustainable-future-managed-fund')
add(fr,'Liontrust SF Managed Growth Fund','LT SUSTBLE FUT MAN GWT FD-2A','NUSFAG2 LN','sustainable-future-managed-growth-fund')
add(fr,'Liontrust SF European Growth Fund','LIONTRUST SUS FUT EUR GW-2A','NUSFEG2 LN','sustainable-future-european-growth-fund')
add(fr,'Liontrust SF Global Growth Fund','LIONTRUST SUS FUT GLB GWT-2A','NUSFGG2 LN','sustainable-future-global-growth-fund')
add(fr,'Liontrust SF UK Growth Fund','LIONTRUST SUS FUT UK GW-2ACC','NUSFUK2 LN','sustainable-future-uk-growth-fund')
add(fr,'Liontrust UK Ethical Fund','LIONTRUST UK ETHICAL-2 ACC','ASUKE2A LN','uk-ethical-fund')
add(fr,'Liontrust GF SF Global Growth Fund','LITRUST-SUST FUT GB GRW-B8AU','LTFGGB8 ID','gf-sustainable-future-global-growth-fund')
add(fr,'Liontrust GF SF Multi Asset Global Fund','LNTRST GFSUST FTMLT AST-A5E','LIMAGAA ID','gf-sustainable-future-multi-asset-global-fund')
add(fr,'Liontrust GF SF Pan-European Growth Fund','LIONTRUST GF-SUS FU EUR-A1AE','LISFEA1 ID','gf-sustainable-future-pan-european-growth-fund')
add(fr,'Liontrust GF SF US Growth Fund','LIONTR GF SUS FT GW F-B8','LITGFB8 ID','gf-sustainable-future-us-growth-fund')
fr='Global Innovation (ex-Neptune)'
add(fr,'Liontrust Global Dividend Fund','LIONTRUST GLOBAL DVD -CAGBP','NEPGIBA LN','global-dividend-fund')
add(fr,'Liontrust Global Innovation Fund','LIONTRUST GLOBAL IN-CINCGBP','NEPGEBI LN','global-innovation-fund')
add(fr,'Liontrust Global Technology Fund','LIONTRUST GLB TECH FD-C ACC','NEGLBTC LN','global-technology-fund')
add(fr,'Liontrust GF Global Dividend Fund','LIONTRU GF GLB DVD FD-B5ACCU','LIOGB5A ID','gf-global-dividend-fund')
add(fr,'Liontrust GF Global Innovation Fund','LIONTRUST GF GLB INNOV-C5ACC','LIOIC5A ID','gf-global-innovation-fund')
add(fr,'Liontrust GF Global Technology Fund','LIONTRUST GF GLB TECH-C5 ACC','LIOTC5A ID','gf-global-technology-fund')
fr='Global Equities (ex-Neptune)'
add(fr,'Liontrust Balanced Fund','LIONTRUST BALANCED-B GBP ACC','LILBBGB LN','balanced-fund')
add(fr,'Liontrust China Fund','LITRUST CHINA FUND-C ACC GBP','NECHCAC LN','china-fund')
add(fr,'Liontrust EM Fund','LIONTRUST EMERGING MARKT-CAG','NEPEMCA LN','emerging-markets-fund')
add(fr,'Liontrust Global Alpha Fund','LIONTRUST GLOBAL ALPHA-CAGBP','CFORMGB LN','global-alpha-fund')
add(fr,'Liontrust India Fund','LIONTRUST INDIA-CACCGBP','NEPINDB LN','india-fund')
add(fr,'Liontrust Japan Equity Fund','LIONTRUST JAPAN EQUITY-B','LILJEBG LN','japan-equity-fund')
add(fr,'Liontrust Latin America Fund','LIONTRUST LATIN AMERICA-CAGB','NPLTAMA LN','latin-america-fund')
add(fr,'Liontrust US Opportunities Fund','LIONTRUST US OPPS-BACCGBP','CFNUSBA LN','us-opportunities-fund')
add(fr,'Liontrust GF Global Alpha Long Short Fund','LIONTR GF GL AL LN SH FN-EUR','LNTGAEU ID','gf-global-alpha-long-short-fund')
fr='Global Fundamental (ex-Majedie)'
add(fr,'Liontrust Income Fund','LIONTRUST INCOME-AACCGBP','CFNINAA LN','income-fund')
add(fr,'Edinburgh Investment Trust PLC','EDINBURGH INVESTMENT TRUST','EDIN LN','edinburgh-investment-trust-plc')
add(fr,'Liontrust UK Equity Fund','LIONTRS UK EQUITY F-XACC','MAJUKXA LN','uk-equity-fund')
fr='Multi-Asset'
add(fr,'Liontrust MA Explorer 35 Fund','PHX WLTH LT MA EXPLORER35','AWAMARP LN','ma-explorer-35-fund')
add(fr,'Liontrust MA Explorer 45 Fund','PHX WLTH LT MA EXP INC45 L','AAMAAMI LN','ma-explorer-income-45-fund')
add(fr,'Liontrust MA Explorer 60 Fund','LIONTRUS MA ACT INTER-A-ACC','ARCMIAA LN','ma-explorer-income-60-fund')
add(fr,'Liontrust MA Explorer 70 Fund','LIONTRUST MA ACT PROG-A INC','AFMBFAI LN','ma-explorer-70-fund')
add(fr,'Liontrust MA Explorer 85 Fund','LIONTRUST MA EXPLORER 85 FUN','AMACGSA LN','ma-explorer-85-fund')
add(fr,'Liontrust MA Explorer 100 Fund','LIONTRUST MA EXPLORER 100 FU','AFMDCAC LN','ma-explorer-100-fund')
add(fr,'Liontrust MA UK Equity Fund','LIONTRUST MA UK EQUITY F-RAC','MLCUKEA LN','ma-uk-equity-fund')
fr='River Global (acquired)'
add(fr,'UK Opportunities','LIONTRST UK OPPOR FUND-B GBP','RGIUOBA LN','uk-opportunities-fund')
add(fr,'UK Equity Income','LION UK EQTY INCM FUND-B GBP','RMUKEIB LN','uk-equity-income')
add(fr,'UK Listed Small Companies','LIONTRUST UK LST SC FD-B GI','RMUKSEB LN','uk-listed-smaller-companies-fund')
add(fr,'UK Micro Cap Trust','RIVER UK MICRO CAP LIMITED','RMMC LN','river-uk-micro-cap-limited')
add(fr,'UK Recovery','LIONTRUST UK RECOVERY FD-ZGA','RMUKELB LN','uk-recovery-fund')
add(fr,'RGI Global Recovery','LIONTRST GLB RECVRY FD-B GBP','RMEWREB LN','global-recovery-fund')
add(fr,'RGI Global Recovery (IE)','LIONTRST GF GBL RCVRY FD-SGA','RIVGBSA ID','gf-global-recovery-fund')
add(fr,'RGI Compound Global Equity Fund','LT COMP GBL EQT FD-BGA','RCGBEBA LN','lt-compound-global-equity-fund')
add(fr,'RGI Compound Global Equity (IE) Fund','LT COMPOUND GB EQ FD-CL BEUR','RGICGBA ID','lt-compound-global-equity-ie-fund')
add(fr,'RGI European Fund','LT CONTIENTAL EURPN FD-B GBP','ESRMEBI LN','continental-european-fund')
add(fr,'RGI Global Income and Growth','LIONTRST GBL INC&GRWT FD-BGA','RGIGFBA LN','global-income-and-growth-fund')
add(fr,'India Capital Growth Trust','INDIA CAPITAL GROWTH FND LTD','IGC LN','india-capital-growth-fund')

# preferred benchmark label per fund (Liontrust stated benchmark / Key Info comparator)
PREF={'global-dividend-fund':'MSCI World','global-recovery-fund':'IA Global','uk-micro-cap-fund':'FTSE Small Cap ex Inv Co'}
# currency of user's Bloomberg class where it can be read from the description
TCUR={'LUFA1EU ID':'EUR','LIARC5D ID':'GBP','LIHYA1D ID':'EUR','LNTGAEU ID':'EUR','RIVGBSA ID':'GBP'}
LT='https://www.liontrust.com/funds/'
def pagerows(slug):
    r=P[slug]; t=r['cum'][0]; rows=t['rows'][1:]
    n=t['notes'][0] if t['notes'] else ''
    cur=re.search(r'shown in ([A-Z]{3})',n).group(1); asat=re.search(r'as at (\d\d/\d\d/\d{4})',n).group(1)
    return rows,cur,asat,n
def series(label,vals,src): d={k:v for k,v in vals.items()}; return dict(name=label,src=src,**d)

out=[]
for f in F:
    s=f['slug']; rec=dict(f); rec['url']=LT+s; rec['flags']=[]; rec['alts']=[]
    if s in ('edinburgh-investment-trust-plc','river-uk-micro-cap-limited','india-capital-growth-fund'):
        continue_later=True; out.append(rec); continue
    rows,cur,asat,note=pagerows(s)
    rec['cur']='GBP' if cur=='GBX' else cur; rec['asAt']=asat; rec['srcNote']=note
    fundrow=rows[0]; rec['ltName']=fundrow[0]; rec['fund']=rowmap(fundrow)
    q=[r for r in rows if r[0].startswith('Quartile')]
    rec['quart']={k:(int(v) if v.strip().isdigit() else None) for k,v in zip(COLS,q[0][1:10])} if q else None
    others=[r for r in rows[1:] if not r[0].startswith('Quartile')]
    secs=[r for r in others if is_sector(r[0])]; idx=[r for r in others if not is_sector(r[0])]
    rec['sector']=series(secs[0][0],rowmap(secs[0]),'page') if secs else None
    meta_bm=(P[s].get('legacyFund_BenchmarkName') or '').replace('\\u0026','&')
    pref=PREF.get(s)
    bm=None
    if pref:
        for r in others:
            if r[0].lower()==pref.lower(): bm=r
    if bm is None and idx:
        bm=next((r for r in idx if r[0].lower()==meta_bm.lower()),idx[0])
    if bm is None and secs: bm=secs[0]
    if bm is not None:
        rec['bm']=series(bm[0],rowmap(bm),'page'); rec['bmType']='sector' if is_sector(bm[0]) else ('cash' if 'Overnight' in bm[0] else 'index')
        for r in others:
            if r is not bm and r not in secs: rec['alts'].append(series(r[0],rowmap(r),'page'))
        if meta_bm and meta_bm.lower()!=bm[0].lower() and not is_sector(meta_bm) and rec['bmType']!='sector':
            rec['flags'].append(f'Liontrust lists "{meta_bm}" as benchmark; the FE table on the page shows "{bm[0]}", which is used here.')
    tc=TCUR.get(f['ticker'])
    if tc and tc!=rec['cur']:
        rec['flags'].append(f'Figures are for the primary share class in {rec["cur"]}; your Bloomberg ticker is a {tc} class, so absolute returns differ by currency/hedging. Relative-to-benchmark is like-for-like within the {rec["cur"]} table.')
    out.append(rec)

byslug={r['slug']:r for r in out}
def take(slug,label):
    rows,_,_,_=pagerows(slug)
    r=next(r for r in rows if r[0]==label); return rowmap(r)
# proxies for funds with no comparator row on the Liontrust page
r=byslug['uk-opportunities-fund']
r['bm']=series('IA UK All Companies (sector proxy)',take('uk-recovery-fund','IA UK All Companies'),'proxy:'+LT+'uk-recovery-fund'); r['bmType']='sector'
r['sector']=dict(r['bm']); r['alts'].append(series('FTSE All Share (market reference)',take('special-situations-fund','FTSE All Share'),'proxy:'+LT+'special-situations-fund'))
r['flags'].append('Liontrust page shows no benchmark or sector row. IA UK All Companies (the fund\'s IA sector) is taken from the same-date FE table on the Liontrust UK Recovery page; Fidelity lists MSCI UK IMI as the comparative index (no same-date return available).')
r=byslug['continental-european-fund']
r['bm']=series('MSCI Europe ex UK (proxy)',take('european-dynamic-fund','MSCI Europe ex UK'),'proxy:'+LT+'european-dynamic-fund'); r['bmType']='index'
r['sector']=series('IA Europe Excluding UK',take('european-dynamic-fund','IA Europe Excluding UK'),'proxy:'+LT+'european-dynamic-fund')
r['flags'].append('Liontrust page shows no benchmark row. MSCI Europe ex UK and IA Europe ex UK are taken from the same-date FE table on the Liontrust European Dynamic page; Fidelity lists MSCI Europe ex UK IMI as the comparative index.')
r=byslug['lt-compound-global-equity-ie-fund']
r['bm']=series('MSCI ACWI (proxy)',take('gf-global-recovery-fund','MSCI ACWI'),'proxy:'+LT+'gf-global-recovery-fund'); r['bmType']='index'
r['flags'].append('Launched recently: only a 1-year record. No benchmark row on the page; MSCI ACWI taken from the same-date FE table on the GF Global Recovery (EUR) page.')
for s in ('global-recovery-fund','gf-global-recovery-fund','lt-compound-global-equity-fund'):
    byslug[s]['flags'].append('The MSCI ACWI row on this ex-River page is identical to the one on the EUR and USD fund pages (1y 9.8%, 3y 65.1%, 5y 70.6%), while the GBP pages of other Liontrust funds show 9.4% / 63.0% / 66.8%; the index row may not be in the fund\'s currency. Shown as published.')
byslug['global-recovery-fund']['flags'].append('Official comparator per Liontrust Key Information is the IA Global sector; MSCI ACWI shown as a secondary reference.')
byslug['ma-explorer-income-60-fund']['flags'].append('Mapped by name: your Bloomberg description shows the former MA Active Intermediate name; Liontrust now calls it MA Explorer Income 60.')
byslug['ma-explorer-70-fund']['flags'].append('Mapped by name: your Bloomberg description shows the former MA Active Progressive name.')
byslug['gf-global-short-dated-corporate-bond-fund']['flags'].append('Liontrust\'s page metadata still names this fund "Liontrust GF Absolute Return Bond".')
for s in ('gf-global-corporate-bond-fund','gf-sustainable-future-multi-asset-global-fund'):
    byslug[s]['flags'].append('No index benchmark on the page; compared with its FE peer-sector average.')
byslug['gf-european-strategic-equity-fund']['flags'].append('Long/short fund: MSCI Europe shown as stated benchmark; HFRX Equity Hedge also published (see alternates).')
byslug['gf-global-alpha-long-short-fund']['flags'].append('Long/short fund benchmarked to cash (SOFR).')

# Investment trusts (AIC, as at 04/12/2026) — NAV total return
AIC='https://www.theaic.co.uk/companydata/'
def tr(y1,y3,y5,y10=None): return dict(m1=None,m3=None,m6=None,ytd=None,y1=y1,y3=y3,y5=y5,y10=y10,si=None)
FTSE=take('special-situations-fund','FTSE All Share'); DNSC=take('uk-listed-smaller-companies-fund','Deutsche Numis Smaller Companies plus AIM (excluding investment companies)')
r=byslug['edinburgh-investment-trust-plc']; r.update(url=AIC+'edinburgh-investment-trust/performance',cur='GBP',asAt='04/12/2026',ltName='Edinburgh Investment Trust (NAV total return)',fund=tr(14.4,46.2,70.5,103.3),quart=None,trust=True,
  sector=series('AIC UK Equity Income (NAV TR)',tr(18.0,54.6,64.7,132.0),'aic'),bm=series('FTSE All Share',FTSE,'proxy:'+LT+'special-situations-fund'),bmType='index',
  alts=[series('Share price total return',tr(13.6,49.2,73.6,97.2),'aic'),series('Morningstar UK (AIC index)',tr(16.8,61.7,76.5,128.8),'aic')])
r['flags'].append('Investment trust: fund figures are NAV total return from the AIC (Morningstar data). Benchmark FTSE All-Share return is the same-date FE figure from the Liontrust Special Situations page. liontrust.com redirects this trust to its own site.')
r=byslug['river-uk-micro-cap-limited']; r.update(url=AIC+'river-uk-micro-cap/performance',cur='GBP',asAt='04/12/2026',ltName='River UK Micro Cap (NAV total return)',fund=tr(11.5,62.1,-6.3,114.5),quart=None,trust=True,
  sector=series('AIC UK Smaller Companies (NAV TR)',tr(14.5,39.4,9.0,96.9),'aic'),bm=series('Deutsche Numis Smaller Cos + AIM ex ICs (proxy)',DNSC,'proxy:'+LT+'uk-listed-smaller-companies-fund'),bmType='index',
  alts=[series('Share price total return',tr(19.3,71.0,-9.3,103.2),'aic'),series('Morningstar UK Small Cap (AIC index)',tr(12.2,43.0,19.4,72.5),'aic')])
r['flags'].append('Investment trust: NAV total return from the AIC. The trust reports against a Numis smaller-companies-plus-AIM index; the closest same-date figure is FE\'s Deutsche Numis Smaller Cos plus AIM ex ICs from the Liontrust UK Listed Smaller Companies page (proxy).')
r=byslug['india-capital-growth-fund']; r.update(url=AIC+'india-capital-growth-fund/performance',cur='GBP',asAt='04/12/2026',ltName='India Capital Growth Fund (NAV total return)',fund=tr(12.6,20.3,58.0,140.0),quart=None,trust=True,
  sector=series('AIC India/Indian Subcontinent (NAV TR)',tr(4.3,12.8,25.2,90.9),'aic'),bm=series('Morningstar India (AIC index, proxy)',tr(1.0,15.0,35.9,173.2),'aic'),bmType='index',
  alts=[series('Share price total return',tr(12.7,16.1,63.6,173.3),'aic')])
r['flags'].append('Investment trust: NAV total return from the AIC. The trust\'s benchmark is MSCI India SMID from 1 Jan 2026 (BSE MidCap before); no same-date figure was available, so the AIC\'s Morningstar India index is used as a proxy.')

# S&P Capital IQ price cross-check (adjusted close, GBP, price return only)
SP={'edinburgh-investment-trust-plc':dict(p0=8.86,p1=8.12,p3=6.67,p5=6.21),'india-capital-growth-fund':dict(p0=1.95,p1=1.75,p3=1.70,p5=1.20),'river-uk-micro-cap-limited':dict(p0=2.54,p1=2.13,p3=1.48,p5=2.80)}
for s,v in SP.items():
    byslug[s]['spx']={k:round((v['p0']/v['p'+k[1]]-1)*100,1) for k in ('y1','y3','y5')}
# derived
for r in out:
    f=r['fund']; b=r.get('bm') or {}; sct=r.get('sector') or {}
    r['rel']={k:(round(f[k]-b[k],1) if f.get(k) is not None and b.get(k) is not None else None) for k in ('y1','y3','y5')}
    r['relSec']={k:(round(f[k]-sct[k],1) if f.get(k) is not None and sct.get(k) is not None else None) for k in ('y1','y3','y5')}
json.dump(out,open('/home/user/RF-Stuff/Liontrust_Fund_vs_Benchmark/raw/funds.json','w'),indent=1)
with open('/home/user/RF-Stuff/Liontrust_Fund_vs_Benchmark/Liontrust_fund_vs_benchmark.csv','w',newline='') as fh:
    w=csv.writer(fh)
    w.writerow(['Franchise','Fund (your list)','Bloomberg ticker','Liontrust/AIC name','Currency','As at','Benchmark','Benchmark type','Fund 1y %','Fund 3y %','Fund 5y %','Bmk 1y %','Bmk 3y %','Bmk 5y %','Rel 1y pp','Rel 3y pp','Rel 5y pp','Sector','Sector 1y %','Sector 3y %','Sector 5y %','Quartile 1y','Quartile 3y','Quartile 5y','Source URL','Flags'])
    for r in out:
        q=r.get('quart') or {}; s=r.get('sector') or {}
        w.writerow([r['franchise'],r['name'],r['ticker'],r['ltName'],r['cur'],r['asAt'],r['bm']['name'],r['bmType'],r['fund']['y1'],r['fund']['y3'],r['fund']['y5'],r['bm']['y1'],r['bm']['y3'],r['bm']['y5'],r['rel']['y1'],r['rel']['y3'],r['rel']['y5'],s.get('name'),s.get('y1'),s.get('y3'),s.get('y5'),q.get('y1'),q.get('y3'),q.get('y5'),r['url'],' | '.join(r['flags'])])
print(len(out))
for r in out: print(f"{r['franchise'][:14]:14s} {r['name'][:42]:42s} {r['cur']} BM={r['bm']['name'][:38]:38s} F={r['fund']['y1']},{r['fund']['y3']},{r['fund']['y5']} B={r['bm']['y1']},{r['bm']['y3']},{r['bm']['y5']} R={r['rel']['y1']},{r['rel']['y3']},{r['rel']['y5']}")
