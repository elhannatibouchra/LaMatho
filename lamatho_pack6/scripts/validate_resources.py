"""Offline resource checks, not an application test suite."""
import json
import re
import unicodedata
from fractions import Fraction
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
def load(path): return json.loads((ROOT/path).read_text(encoding='utf-8'))
def require(condition,message):
    if not condition: raise ValueError(message)
def validate_schema(name,data):
    schema=load(f'schemas/{name}.schema.json')
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)
def reject_oriental_digits(node):
    if isinstance(node,str):
        require(not any(unicodedata.category(ch)=='Nd' and ch not in '0123456789' for ch in node),'Non-ASCII digits in display resource')
    elif isinstance(node,dict):
        for value in node.values():reject_oriental_digits(value)
    elif isinstance(node,list):
        for value in node:reject_oriental_digits(value)

def validate_reference(ex):
    op=ex['operation']; p=ex['params']; q=ex['question']
    require(ex['source']=='reference','Unexpected reference provenance')
    if op=='read_integer':
        n=p['number'];require(type(n) is int and 0<=n<=999999,'Number outside N01 range')
        for lang in ('fr','en','ar'):require(p['number_words'][lang] in q[lang],f'Question mismatch {lang}')
        ans=n
    elif op=='place_value':
        n=p['number'];place=p['place'];require(type(n) is int and 0<=n<=999999 and place in [1,10,100,1000,10000,100000],'Invalid place value')
        ans=(n//place)%10*place
        require(all(str(n) in q[l] and str(place) in q[l] for l in q),'Place value question mismatch')
    elif op=='compose_integer':
        parts=p['parts'];require(all(type(v) is int and 0<=v<=999999 for v in parts),'Invalid composition');ans=sum(parts)
        require(ans<=999999 and all(all(str(v) in q[l] for v in parts) for l in q),'Composition question mismatch')
    elif op=='compare_integer':
        ns=p['numbers'];target=p['target']
        require(len(ns) in (2,3) and all(type(v) is int and 0<=v<=999999 for v in ns) and len(set(ns))==len(ns),'Invalid comparison numbers')
        require(target in ('min','max') or (target=='middle' and len(ns)==3),'Invalid comparison target')
        ans=min(ns) if target=='min' else max(ns) if target=='max' else sorted(ns)[1]
        require(all(all(str(v) in q[l] for v in ns) for l in q),'Comparison question mismatch')
    elif op=='shape_property':
        require(p['shape']=='square' and p['property'] in {'sides','right_angles','vertices','equal_sides'},'Unknown square property');ans=4
    elif op=='multiply':
        require(p['context']=='square_perimeter' and p['a']==4 and type(p['b']) is int and p['b']>0 and p['unit']=='cm','Invalid perimeter');ans=4*p['b']
        require(all(str(p['b']) in q[l] and 'cm' in q[l] for l in q),'Perimeter question mismatch')
    elif op=='unit_convert':
        factors={'mm':1,'cm':10,'dm':100,'m':1000,'km':1000000}
        require(p['dimension']=='length' and p['from_unit'] in factors and p['to_unit'] in factors,'Incompatible units')
        v=Fraction(p['value']);require(v>=0,'Negative length');ans=v*factors[p['from_unit']]/factors[p['to_unit']];require(ans.denominator==1,'Non-integer fixture')
        require(all(p['value'] in q[l] and p['from_unit'] in q[l] and p['to_unit'] in q[l] for l in q),'Conversion question mismatch')
    else:raise ValueError('Unsupported reference operation')
    require(ex['answer']=={'type':'integer','value':str(ans)},'Incorrect numeric answer')
    reject_oriental_digits(ex)

def validate():
    catalog=load('resources/catalog.json');validate_schema('catalog',catalog)
    entries={c['id']:c for c in catalog['courses']}
    require(len(entries)==15 and len(catalog['courses'])==15,'Duplicate course IDs')
    counts={w['id']:w['course_count'] for w in catalog['worlds']}
    require(counts=={'numeria':5,'geometria':5,'matheoria':5},'World counts')
    visited=set();active=set()
    def visit(cid):
        require(cid in entries,f'Unknown course {cid}')
        require(cid not in active,f'Cycle at {cid}')
        if cid in visited:return
        active.add(cid)
        for prev in entries[cid]['prerequisites']:visit(prev)
        active.remove(cid);visited.add(cid)
    for cid in entries:visit(cid)
    for world,n in counts.items():
        items=[c for c in entries.values() if c['world_id']==world]
        require(sorted(c['order'] for c in items)==list(range(1,n+1)),f'Invalid order {world}')
    exercise_ids=set();rewards=set();implemented=0;exercises=0
    for entry in entries.values():
        if entry['status']=='draft':
            require(entry['file'] is None,'Draft references unexpected file');continue
        path=(ROOT/'resources'/entry['file']).resolve()
        require(path.is_relative_to(ROOT/'resources'),'Unsafe path')
        course=load(path.relative_to(ROOT));validate_schema('course',course)
        require(all(course[k]==entry[k] for k in ['id','title','world_id','status']),'Catalogue mismatch')
        skills={x['id'] for x in course['skills']}
        require(len(skills)==len(course['skills']),'Duplicate skills')
        require({d['skill_id'] for d in course['diagnostics']}==skills,'Missing diagnostic')
        for d in course['diagnostics']:
            ids=[c['id'] for c in d['choices']]
            require(len(set(ids))==len(ids) and d['correct_choice_id'] in ids,'Invalid diagnostic')
        require([x['level'] for x in course['levels']]==[1,2,3],'Levels out of order')
        for lvl in course['levels']:
            require(all(x['level']==lvl['level'] for x in lvl['exercises']),'Exercise level mismatch')
            require({x['skill_id'] for x in lvl['exercises']} >= {x['id'] for x in course['skills'] if x['essential']},'Missing essential skill')
        all_ex=[x for lvl in course['levels'] for x in lvl['exercises']]+course['bonus']['exercises']
        for ex in all_ex:
            validate_schema('exercise',ex)
            require(ex['id'] not in exercise_ids,'Duplicate exercise ID');exercise_ids.add(ex['id'])
            require(ex['skill_id'] in skills,'Unknown skill')
            validate_reference(ex)
            exercises+=1
        reward=course['bonus']['reward_id'];require(reward not in rewards,'Duplicate reward');rewards.add(reward);implemented+=1
    require({c['id'] for c in entries.values() if c['status']!='draft'}=={'N01','G01','M01'},'V0.1 reference set')
    for name in ['resources/catalog.json', *[f'resources/courses/{cid}.json' for cid in ('N01','G01','M01')]]:
        reject_oriental_digits(load(name))
    manifest=load('resources/manifest.json');validate_schema('manifest',manifest)
    paths=set()
    for asset in manifest['assets']:
        path=(ROOT/asset['path']).resolve();require(path.is_relative_to(ROOT) and path.is_file(),'Missing/unsafe manifest path');require(path not in paths,'Duplicate manifest path');paths.add(path)
    api=load('contracts/openapi.json');require(api['openapi']=='3.1.0','OpenAPI version')
    models=api['components']['schemas']
    def refs(node):
        if isinstance(node,dict):
            if '$ref' in node:require(node['$ref'].startswith('#/components/schemas/') and node['$ref'].split('/')[-1] in models,'Unresolved API ref')
            for v in node.values():refs(v)
        elif isinstance(node,list):
            for v in node:refs(v)
    refs(api)
    require(not {'answer','params','explanation'} & models['PublicExercise']['properties'].keys(),'Public solution leakage')
    require('correct_choice_id' not in models['PublicDiagnosis']['properties'],'Public diagnostic leakage')
    api_catalog=models['Catalog']['properties']
    require(api_catalog['courses']['minItems']==api_catalog['courses']['maxItems']==15,'API catalog count')
    require(api_catalog['worlds']['minItems']==api_catalog['worlds']['maxItems']==3,'API world count')
    require(api_catalog['courses']['items']['properties']['id']['pattern']==load('schemas/catalog.schema.json')['properties']['courses']['items']['properties']['id']['pattern'],'API course ID mismatch')
    return {'worlds':len(counts),'catalog_courses':len(entries),'reference_courses':implemented,'reference_exercises':exercises,'api_routes':sum(len(x) for x in api['paths'].values())}
if __name__=='__main__':print(json.dumps(validate(),ensure_ascii=False,indent=2))
