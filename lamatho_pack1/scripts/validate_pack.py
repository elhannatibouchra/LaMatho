from pathlib import Path
import json, re, xml.etree.ElementTree as ET
P=Path(__file__).resolve().parents[1]
def load(p): return json.loads((P/p).read_text(encoding="utf-8"))
def check():
 m=load('resources/manifest.json'); paths=[a['path'] for a in m['assets']]; assert len(paths)==len(set(paths)); assert all((P/p).is_file() for p in paths); assert set(paths)=={p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file() and p.name!='manifest.json' and '__pycache__' not in p.parts}
 ids=[]; svg_count=0; assert m['version']=='1.1.0'; assert len(load('config/asset_metadata.json')['optional_decor'])==15
 for w in ('numeria','geometria','matheoria'):
  c=load(f'config/{w}.json'); assert c['id']==w and len(c['points_of_interest'])==5; assert [s['min_percent'] for s in c['stages']]==[0,25,50,75]
  assert all(l['parallax']==1 for l in c['layers']); assert all(l['asset'].endswith('.webp') for l in c['layers'])
  for l in c['layers']+[s for s in c['stages'] if s['asset']]: assert (P/l['asset']).is_file()
  for poi in c['points_of_interest']:
   ids.append(poi['course_id']); assert (P/poi['asset']).is_file(); assert set(poi['label'])=={'fr','en','ar'}; assert 0<poi['x']<1 and 0<poi['y']<1
   h=poi['hitbox']; assert min(h.values())>=0 and h['x']+h['width']<=1 and h['y']+h['height']<=1
 assert ids==[f'{p}{i:02d}' for p in 'NGM' for i in range(1,6)]
 assert [x['course_id'] for w in ('numeria','geometria','matheoria') for x in load(f'config/{w}.json')['points_of_interest'] if x['availability']=='reference']==['N01','G01','M01']
 for p in P.rglob('*.svg'):
  t=p.read_text(encoding='utf-8'); e=ET.fromstring(t); assert e.attrib.get('viewBox'); assert not re.search(r'<(?:script|foreignObject)\b|\son\w+\s*=|(?:href|src)\s*=',t,re.I); svg_count+=1
 for p in list(P.rglob('*.json'))+list(P.rglob('*.svg')): assert not re.search('[\u0660-\u0669\u06f0-\u06f9]',p.read_text(encoding='utf-8'))
 print(f'OK: {len(ids)} POI, 3 scenes, {svg_count} SVG, 3 cours de reference, chiffres ASCII, manifeste et chemins.')
if __name__=='__main__':check()
