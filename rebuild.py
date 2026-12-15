# Update embedded initial dataset without altering the map or application logic.
import json,re,sys,time
from pathlib import Path
p=Path(__file__).resolve().parent
f=p/'index.html';d=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else p/'data.json').read_text(encoding='utf-8'))
s=f.read_text(encoding='utf-8');payload=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
s,n=re.subn(r'(<script id="initial-data" type="application/json">).*?(</script>)',lambda m:m[1]+payload+m[2],s,count=1,flags=re.S)
if n!=1:raise ValueError('Data block not found')
f.write_text(s,encoding='utf-8');sw=p/'sw.js';sw.write_text(re.sub(r"const CACHE='[^']+';",f"const CACHE='b52-mountain-{int(time.time())}';",sw.read_text()),encoding='utf-8');print('Updated index.html and cache version')
