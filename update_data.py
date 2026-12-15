# -*- coding: utf-8 -*-
"""Convert the original Excel workbook to a JSON file for import in the app."""
import sys, json, re, math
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
            visits.append(dict(id=f'v{i}',name=name,height=h,lat=coord(lat),lon=coord(lon),small=str(note).strip()=='小百岳'))
        for i,r in enumerate(loc.iter_rows(min_row=2,max_col=8,values_only=True),2):
            number,name,_,_,lat,lon,note,h=r
            if not name or str(note).strip()!='小百岳':continue
            name=str(name).strip(); h=elevation(h)
            if h is None: h=heights.get(name)
            if h is None and name=='三汀山': h=480
            peaks.append(dict(id=f'p{i}',number=number,name=name,height=h,lat=coord(lat),lon=coord(lon)))
        return dict(version=1,peaks=peaks,visits=visits)
    finally: w.close()
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit('Usage: python update_data.py workbook.xlsm [data.json]')
    out=Path(sys.argv[2] if len(sys.argv)>2 else 'data.json')
    d=convert(sys.argv[1]);out.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(f"{len(d['peaks'])} peaks, {len(d['visits'])} visits -> {out}")
