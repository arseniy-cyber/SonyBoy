import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]; products=json.loads((r/'backend/catalog-import.json').read_text()); quote=lambda x:"'"+x.replace("'","''")+"'"; lines=['-- Import draft catalogue. Review before publishing.'];
for p in products:
 lines.append('INSERT INTO products(id,category,published,name,data) VALUES('+','.join([quote(p['id']),quote(p['category']),'0',quote(p['name']),quote(json.dumps(p,ensure_ascii=False,separators=(',',':')))])+') ON CONFLICT(id) DO NOTHING;')
(r/'backend/seed.sql').write_text('\n'.join(lines)+'\n')
