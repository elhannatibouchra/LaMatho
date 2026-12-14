import json, pathlib, xml.etree.ElementTree as ET, re
r=pathlib.Path(__file__).resolve().parents[1]; files=list((r/'assets').rglob('*.svg'))
for f in files:
 e=ET.parse(f).getroot(); assert e.tag=='{http://www.w3.org/2000/svg}svg',f; assert 'viewBox' in e.attrib,f
 assert not re.search(r'[\u0660-\u0669\u06f0-\u06f9]',f.read_text(encoding='utf-8')),f
 assert not any(x.tag.endswith('script') for x in e.iter()),f
c=json.loads((r/'config/characters.json').read_text(encoding='utf-8')); b=json.loads((r/'config/rewards.json').read_text(encoding='utf-8'))['rewards']; assert len(b)==15 and len({x['reward_id'] for x in b})==15
assert {x['course_id'] for x in b}=={f'{p}0{i}' for p in 'NGM' for i in range(1,6)}
for x in b: assert (r/x['asset']).is_file() and set(x['title'])=={'fr','en','ar'};assert not re.search(r'[\u0660-\u0669\u06f0-\u06f9]',str(x))
assert len(files)==41,len(files);print(f'{len(files)} SVG valides ; 15 récompenses, 15 IDs cours et 3 langues vérifiés')
