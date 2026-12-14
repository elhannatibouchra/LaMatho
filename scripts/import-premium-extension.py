"""Import the authored Stage 5 files and encode their server-side checks."""
import hashlib
import json
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / 'LaMatho_Pack_3_V2_Premium/lamatho_pack3_v2'
KNOWLEDGE = ROOT / 'LaMatho_Pack_5_Premium/lamatho_pack5_premium'
OUTPUT = ROOT / 'content/premium/v1'
COURSES = {'G02', 'G03', 'G04', 'G05', 'M02', 'M03', 'M04', 'M05'}
PROPERTIES = ('sides', 'vertices', 'right_angles', 'parallel_pairs', 'faces', 'edges', 'square_faces', 'triangular_faces')
SHAPES = ('rectangle', 'rhombus', 'parallelogram', 'cube', 'square_pyramid')
UNITS = {'m02_convert': ('kg', 'g', 'mg'), 'm03_convert': ('L', 'dL', 'cL', 'mL'), 'm04_convert': ('h', 'min', 's')}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(name, data):
    (OUTPUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def encode(spec, facts):
    skill, kind, p = (spec[key] for key in ('skill_id', 'operation', 'params'))
    if 'fact_id' in p:
        values = [list(facts[skill]).index(p['fact_id'])]
    elif kind == 'shape_property':
        values = [SHAPES.index(p['shape']), PROPERTIES.index(p['property']), p['count']]
    elif kind == 'unit_convert':
        units = UNITS[skill]
        values = [int(p['value']), units.index(p['from_unit']), units.index(p['to_unit'])]
    elif kind == 'subtract':
        values = [p['start_minute'], p['end_minute']]
    elif kind in {'add', 'area_rectangle'}:
        values = [p['length'], p['width']]
    elif kind == 'area_square':
        values = [p['side']]
    elif kind == 'multiply':
        values = [p['b']]
    elif kind == 'divide_exact':
        values = [p['a']]
    else:
        raise ValueError(kind)
    return {'skill': skill, 'kind': kind, 'values': values, 'context': 0}


def main():
    manifest = read(OUTPUT / 'manifest.json')
    paths = set(manifest['sha256'])
    concepts = {}
    for course in sorted(COURSES):
        copyfile(ROOT / 'lamatho_pack3/content/courses' / f'{course}.json', ROOT / 'content/courses' / f'{course}.json')
        for level in (1, 2, 3):
            name = f'lessons/{course}/level-{level}.json'
            target = OUTPUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(LESSONS / name, target)
            paths.add(name)
            concepts.update({(course, row['id']): row for row in read(target)['concepts']})
    checks = [row for row in read(LESSONS / 'private/lesson_checks.json') if row['course_id'] in COURSES]
    facts, pairs = {}, {}
    for row in checks:
        skill = row['example']['skill_id']
        params = row['example']['params']
        concept = concepts[row['course_id'], row['concept_id']]
        if 'fact_id' in params:
            practice = concept['practice']
            entry = {key: practice[key] for key in ('question', 'choices')}
            entry.update(answer=row['practice_answer'], hint=concept['introduction'], explanation=concept['recap'])
            facts.setdefault(skill, {}).setdefault(params['fact_id'], entry)
        if 'from_unit' in params:
            pair = [params['from_unit'], params['to_unit']]
            bucket = pairs.setdefault(skill, {}).setdefault(str(row['level']), [])
            if pair not in bucket:
                bucket.append(pair)
    for row in checks:
        for field in ('example', 'practice'):
            row[f'{field}_candidate'] = encode(row[field], facts)
        row['runtime_status'] = 'supported'
    for name, rows in [('checks.json', checks), ('coverage.json', read(LESSONS / 'coverage.json')),
                       ('index.json', read(KNOWLEDGE / 'index.json'))]:
        existing = [row for row in read(OUTPUT / name) if row['course_id'] not in COURSES]
        write(name, existing + [row for row in rows if row['course_id'] in COURSES])
    for row in read(OUTPUT / 'index.json'):
        if row['course_id'] in COURSES:
            name = row['file']
            target = OUTPUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(KNOWLEDGE / name, target)
            paths.add(name)
    write('extension.json', {'facts': facts, 'pairs': pairs})
    paths.add('extension.json')
    manifest['courses'] = sorted(set(manifest['courses']) | COURSES)
    manifest['sha256'] = {name: hashlib.sha256((OUTPUT / name).read_bytes()).hexdigest() for name in sorted(paths)}
    write('manifest.json', manifest)


if __name__ == '__main__':
    main()
