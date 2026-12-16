# -*- coding: utf-8 -*-
"""Convert the original Excel workbook to a JSON file for import in the app."""
import sys, json, re, math
from datetime import date, datetime
import unicodedata
from pathlib import Path
import openpyxl

def elevation(v):
    try:
        n=float(str(v).replace(',','').strip().rstrip('mM公尺米 '))
        return n if math.isfinite(n) and n>=0 else None
    except (ValueError, TypeError): return None

def coord(v):
    if isinstance(v,(float,int)) and math.isfinite(v): return v
    s=str(v).strip().replace('˚','°').replace('∸','°').replace('′',"'")
    m=re.fullmatch(r"\s*(\d+)\s*°\s*(\d+(?:\.\d+)?)\s*['’]?\s*",s)
    if m and float(m[2])<=60: return int(m[1])+float(m[2])/60
    return None

def convert(path):
    w=openpyxl.load_workbook(path,read_only=True,data_only=True)
    try:
        loc=w[next(s for s in w.sheetnames if s.lower()=='location')]; vis=w['到訪地點']
        loc.reset_dimensions();vis.reset_dimensions()
        visits=[]; heights={}; peaks=[]
        for i,r in enumerate(vis.iter_rows(min_row=3,max_col=6,values_only=True),3):
            city,name,h,lat,lon,note=r
            if not name: continue
            name=str(name).strip(); h=elevation(h)
            if h is not None: heights.setdefault(name,h)
            visits.append(dict(id=f'v{i}',name=name,city=str(city or ''),height=h,lat=coord(lat),lon=coord(lon),small=str(note).strip()=='小百岳'))
        for i,r in enumerate(loc.iter_rows(min_row=2,max_col=8,values_only=True),2):
            number,name,_,_,lat,lon,note,h=r
            if not name or str(note).strip()!='小百岳':continue
            name=str(name).strip(); h=elevation(h)
            if h is None: h=heights.get(name)
            if h is None and name=='三汀山': h=480
            peaks.append(dict(id=f'p{i}',number=number,name=name,height=h,lat=coord(lat),lon=coord(lon)))
        def norm(s):
            return re.sub(r'\s+', '', unicodedata.normalize('NFKC', str(s)))
        def dates(value):
            if isinstance(value,(date,datetime)): return [value.strftime('%Y-%m-%d')]
            result=[]
            for y,m,d in re.findall(r'(20\d{2})[./-](\d{1,2})[./-](\d{1,2})',str(value)):
                try: result.append(date(int(y),int(m),int(d)).isoformat())
                except ValueError: pass
            return result
        history=[]; exact={}; routes=[]
        def add(name,ds,source):
            if name:
                for dt in ds: exact.setdefault(norm(name),{}).setdefault(dt,set()).add(source)
        for i,r in enumerate(w['累積攀登山岳清單及次數'].iter_rows(min_row=3,values_only=True),3):
            if r[1]: add(r[1],[d for x in r[6:] for d in dates(x)],f'累積攀登山岳清單及次數!{i}')
        for i,r in enumerate(w['B52的登山記錄'].iter_rows(min_row=3,max_col=4,values_only=True),3):
            ds=dates(r[0]); name=r[1]
            if not ds: continue
            for dt in ds: history.append(dict(date=dt,name=str(name or ''),row=i))
            routes.append((ds,[norm(x) for x in r[1:] if x],f'B52的登山記錄!{i}'))
        for sheet in ['古道記錄','古道與縱走']:
            for i,r in enumerate(w[sheet].iter_rows(min_row=3,max_col=3,values_only=True),3):
                add(r[1],dates(r[0]),f'{sheet}!{i}')
        for sheet in ['苗栗(含)以北','台中(含)以南','東部及外島']:
            for i,r in enumerate(w[sheet].iter_rows(min_row=2,max_col=8,values_only=True),2):
                add(r[4],dates(r[7]),f'{sheet}!{i}')
        overrides={'湖口老街':'2023-02-25','三坑老街':'2023-03-04','高美濕地':'2024-03-16','鹿林山':'2026-06-07','麟趾山':'2026-06-07','十寮山':'2023-03-18'}
        visits=[v for v in visits if norm(v['name'])!='福頭山南峰']
        for v in visits:
            key=norm(v['name']); found={d:set(src) for d,src in exact.get(key,{}).items()}
            for ds,fields,src in routes:
                if key=='福頭山': fields=[f.replace('福頭山南峰','') for f in fields]
                if key=='三坑老街': continue
                if any(re.search(re.escape(key)+r'(?![東西南北中主前後]峰|南南峰|東南峰|西南峰|步道|林道)',f) for f in fields):
                    for dt in ds: found.setdefault(dt,set()).add(src)
            if key in overrides: found.setdefault(overrides[key],set()).add('人工確認行程')
            v['dates']=sorted(found,reverse=True)
            v['date_sources']={d:sorted(src) for d,src in found.items()}
        return dict(version=2,peaks=peaks,visits=visits,history=history)
    finally: w.close()
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit('Usage: python update_data.py workbook.xlsm [data.json]')
    out=Path(sys.argv[2] if len(sys.argv)>2 else 'data.json')
    d=convert(sys.argv[1]);out.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(f"{len(d['peaks'])} peaks, {len(d['visits'])} visits -> {out}")
