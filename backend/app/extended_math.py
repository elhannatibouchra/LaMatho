"""Deterministic geometry and measurement for the eight Premium extensions."""
import json
import random

from .content import SOURCE, tr

METHODS = {
    'g02_properties': ('corners', 'opposite', 'inclusion'), 'g02_perimeter': ('trace', 'pairs', 'ribbon'),
    'g03_properties': ('rails', 'measure', 'hinge'), 'g03_perimeter': ('trace', 'pairs', 'ribbon'),
    'g04_properties': ('trace', 'compass', 'fold'), 'g04_measure': ('two_segments', 'fold', 'ruler'),
    'g05_cube': ('turn', 'layers', 'net'), 'g05_pyramid': ('turn', 'layers', 'net'),
    'm02_convert': ('balance', 'factor', 'reverse'), 'm03_convert': ('pour', 'ladder', 'relation'),
    'm04_convert': ('clock', 'groups60', 'chain'), 'm04_duration': ('jumps', 'minutes', 'hands'),
    'm05_square': ('tile', 'rows', 'split'), 'm05_rectangle': ('tile', 'rows', 'split'),
}
SKILLS = {
    'g02_properties': ('shape_property',), 'g02_perimeter': ('add',),
    'g03_properties': ('shape_property',), 'g03_perimeter': ('add', 'multiply'),
    'g04_properties': ('shape_property',), 'g04_measure': ('divide_exact', 'multiply'),
    'g05_cube': ('shape_property',), 'g05_pyramid': ('shape_property',),
    'm02_convert': ('unit_convert',), 'm03_convert': ('unit_convert',),
    'm04_convert': ('unit_convert',), 'm04_duration': ('subtract',),
    'm05_square': ('area_square',), 'm05_rectangle': ('area_rectangle',),
}
COURSES = {skill: skill[:3].upper() for skill in SKILLS}
FACTORS = {'m02_convert': {'kg': 1000000, 'g': 1000, 'mg': 1},
           'm03_convert': {'L': 1000, 'dL': 100, 'cL': 10, 'mL': 1},
           'm04_convert': {'h': 3600, 'min': 60, 's': 1}}
SHAPES = ('rectangle', 'rhombus', 'parallelogram', 'cube', 'square_pyramid')
PROPERTIES = ('sides', 'vertices', 'right_angles', 'parallel_pairs', 'faces', 'edges', 'square_faces', 'triangular_faces')
COUNTS = {'rectangle': {0: 4, 1: 4, 2: 4, 3: 2}, 'rhombus': {0: 4, 1: 4, 3: 2},
          'parallelogram': {0: 4, 1: 4, 3: 2}, 'cube': {1: 8, 4: 6, 5: 12, 6: 6, 7: 0},
          'square_pyramid': {1: 5, 4: 5, 5: 8, 6: 1, 7: 4}}
DATA = json.loads((SOURCE / 'premium/v1/extension.json').read_text(encoding='utf-8'))
FACTS, PAIRS = DATA['facts'], DATA['pairs']
RULES = {kind: kind for operations in SKILLS.values() for kind in operations}
SHAPE_LABELS = (tr('rectangle', 'rectangle', 'مستطيل'), tr('losange', 'rhombus', 'معين'),
                tr('parallélogramme', 'parallelogram', 'متوازي أضلاع'), tr('cube', 'cube', 'مكعب'),
                tr('pyramide à base carrée', 'square pyramid', 'هرم قاعدته مربعة'))
PROPERTY_LABELS = (tr('côtés', 'sides', 'أضلاع'), tr('sommets', 'vertices', 'رؤوس'),
                   tr('angles droits', 'right angles', 'زوايا قائمة'), tr('paires de côtés parallèles', 'pairs of parallel sides', 'أزواج من الأضلاع المتوازية'),
                   tr('faces', 'faces', 'أوجه'), tr('arêtes', 'edges', 'أحرف'),
                   tr('faces carrées', 'square faces', 'أوجه مربعة'), tr('faces triangulaires', 'triangular faces', 'أوجه مثلثة'))


def pairs(skill, level):
    units = tuple(FACTORS[skill])
    return [(units.index(a), units.index(b)) for a, b in PAIRS[skill][str(level)]]


def properties(skill, level):
    count = (1, 1, 3)[level - 1] if skill.startswith('g05') else 1
    shapes = {'g02_properties': (0,), 'g03_properties': (1, 2), 'g04_properties': (),
              'g05_cube': (3,), 'g05_pyramid': (4,)}[skill]
    return [[i] for i in range(len(FACTS.get(skill, ())))] + [
        [shape, prop, n] for shape in shapes for prop in COUNTS[SHAPES[shape]] for n in range(1, count + 1)]


def fields(kind):
    return {'shape_property': ('parameters',), 'unit_convert': ('quantity', 'origin', 'target'),
            'subtract': ('start_minute', 'end_minute'), 'add': ('length_cm', 'width_cm'),
            'area_rectangle': ('length_cm', 'width_cm'), 'area_square': ('side_cm',),
            'multiply': ('side_or_radius_cm',), 'divide_exact': ('diameter_cm',)}[kind]


def domain(skill, kind, level):
    if kind == 'shape_property':
        return {'parameters_allowed': properties(skill, level), 'shape_ids': SHAPES, 'property_ids': PROPERTIES}
    if kind == 'unit_convert':
        return {'unit_factors': FACTORS[skill], 'unit_indices': tuple(FACTORS[skill]), 'pairs_allowed': pairs(skill, level),
                'quantity_max': 9_000_000, 'must_convert_to_positive_integer': True}
    if kind == 'subtract':
        return {'start_before_end': True, 'minute_range': [0, 1439], 'duration_max': (120, 300, 600)[level - 1]}
    maximum = (12, 24, 45)[level - 1]
    if kind.startswith('area'):
        maximum = (8, 15, 30)[level - 1]
    return {'length_range': [1, maximum * (2 if kind == 'divide_exact' else 1)],
            **({'even_diameter': True} if kind == 'divide_exact' else {})}


def conversion(skill, values):
    amount, a, b = values
    units = tuple(FACTORS[skill])
    origin, target = units[a], units[b]
    factors = FACTORS[skill]
    result, rest = divmod(amount * factors[origin], factors[target])
    factor = max(factors[origin], factors[target]) // min(factors[origin], factors[target])
    return origin, target, result, rest, factor, factors[origin] > factors[target]


def validate(skill, kind, values, level):
    rules = domain(skill, kind, level)
    if kind == 'shape_property':
        valid = values in rules['parameters_allowed']
    elif kind == 'unit_convert':
        valid = (len(values) == 3 and tuple(values[1:]) in rules['pairs_allowed']
                 and 0 < values[0] <= rules['quantity_max'])
        if valid:
            _, _, result, rest, _, _ = conversion(skill, values)
            valid = not rest and 0 < result <= rules['quantity_max']
    elif kind == 'subtract':
        valid = len(values) == 2 and 0 <= values[0] < values[1] <= 1439 and values[1] - values[0] <= rules['duration_max']
    else:
        low, high = rules['length_range']
        valid = len(values) == len(fields(kind)) and all(low <= n <= high for n in values)
        if valid and kind == 'divide_exact':
            valid = values[0] % 2 == 0
    if not valid:
        raise ValueError(f'Invalid Premium domain: {skill}/{kind} level {level}')


def local_values(skill, kind, level):
    rules = domain(skill, kind, level)
    if kind == 'shape_property':
        return random.choice(rules['parameters_allowed'])
    if kind == 'unit_convert':
        a, b = random.choice(rules['pairs_allowed'])
        _, _, _, _, factor, multiply = conversion(skill, [1, a, b])
        cap = min((8, 14, 35)[level - 1], rules['quantity_max'] // factor)
        return [random.randint(1, cap) * (1 if multiply else factor), a, b]
    if kind == 'subtract':
        duration = random.randint(5, rules['duration_max'])
        start = random.randrange(1440 - duration)
        return [start, start + duration]
    _, high = rules['length_range']
    if kind == 'divide_exact':
        return [2 * random.randint(2, high // 2)]
    if len(fields(kind)) == 2:
        return sorted((random.randint(2, high), random.randint(2, high)), reverse=True)
    return [random.randint(2, high)]


def variant(candidate):
    skill, kind, values = candidate.skill, candidate.kind, candidate.values
    if kind == 'shape_property':
        if len(values) == 1:
            return 'shape_property_' + tuple(FACTS[skill])[values[0]]
        return f'shape_property_{SHAPES[values[0]]}_{PROPERTIES[values[1]]}'
    if kind == 'unit_convert':
        origin, target, *_ = conversion(skill, values)
        return f'unit_convert_{origin}_{target}'
    return kind


def clock(minutes):
    return f'{minutes // 60:02}:{minutes % 60:02}'


def render(candidate, fill, rng):
    skill, kind, v = candidate.skill, candidate.kind, candidate.values
    course = COURSES[skill]
    scene = {'kind': 'extended', 'course': course}
    choices = []
    if kind == 'shape_property' and len(v) == 1:
        key = tuple(FACTS[skill])[v[0]]
        fact = FACTS[skill][key]
        scene.update(fact_id=key, angle=candidate.context * 8)
        choices = list(fact['choices'])
        rng.shuffle(choices)
        return {**fact, 'choices': choices, 'answer_type': 'choice', 'interaction': scene}
    if kind == 'shape_property':
        shape, prop, count = v
        answer = COUNTS[SHAPES[shape]][prop] * count
        scene.update(shape=SHAPES[shape], property=PROPERTIES[prop], count=count, angle=candidate.context * 8)
        question = fill(tr('Combien de {p} pour {n} × {s} ?', 'Count the {p} in {n} × {s}.', 'كم عدد {p} في {n} × {s}؟'),
                        p=PROPERTY_LABELS[prop], s=SHAPE_LABELS[shape], n=count)
        hint = tr('Compte sur une seule figure, puis prends le même nombre pour chaque figure.',
                  'Count on one figure first, then use that number for every figure.', 'عدّ في شكل واحد أولا، ثم خذ العدد نفسه لكل شكل.')
        equation = f'{count} × {COUNTS[SHAPES[shape]][prop]} = {answer}'
    elif kind == 'unit_convert':
        origin, target, answer, _, factor, multiply = conversion(skill, v)
        scene.update(units=list(FACTORS[skill]), **{'from': origin, 'to': target}, value_before=v[0], factor=factor)
        question = fill(tr('Convertis {n} {a} en {b}.', 'Convert {n} {a} to {b}.', 'حوّل {n} {a} إلى {b}.'), n=v[0], a=origin, b=target)
        larger, smaller = (origin, target) if multiply else (target, origin)
        hint = fill(tr('Utilise cette équivalence : 1 {a} = {n} {b}.', 'Use the relation 1 {a} = {n} {b}.', 'استعمل العلاقة 1 {a} = {n} {b}.'),
                    a=larger, n=factor, b=smaller)
        equation = f'{v[0]} {"×" if multiply else "÷"} {factor} = {answer} {target}'
    elif kind == 'subtract':
        start, end = v
        answer = end - start
        scene.update(points=v)
        question = fill(tr('De {a} à {b}, combien de minutes passent ?', 'How many minutes pass from {a} to {b}?', 'كم دقيقة تمر من {a} إلى {b}؟'), a=clock(start), b=clock(end))
        hint = tr('Avance jusqu’à la prochaine heure ronde si tu la traverses, puis compte les minutes restantes.',
                  'If you cross a whole hour, count to that hour first, then count the remaining minutes.', 'إذا مررت بساعة كاملة، عدّ الدقائق إليها أولا ثم عدّ الدقائق الباقية.')
        equation = f'{end} − {start} = {answer} min'
    elif kind.startswith('area'):
        a, b = v[0], v[-1]
        answer = a * b
        scene.update(length=a, width=b, unit='cm')
        question = fill(tr('Quelle aire en cm² couvre cette figure de {a} cm sur {b} cm ?',
                           'What is the area in cm² of this {a} cm by {b} cm figure?', 'ما مساحة هذا الشكل بالسنتيمتر المربع إذا كان بعداه {a} cm و{b} cm؟'), a=a, b=b)
        hint = tr('Compte les cases d’une rangée, puis multiplie par le nombre de rangées.',
                  'Count the tiles in one row and multiply by the number of rows.', 'عدّ المربعات في صف واحد ثم اضرب في عدد الصفوف.')
        equation = f'{a} × {b} = {answer} cm²'
    elif course == 'G04':
        diameter = 2 * v[0] if kind == 'multiply' else v[0]
        radius = diameter // 2
        answer = diameter if kind == 'multiply' else radius
        scene.update(unit='cm', **{'radius' if kind == 'multiply' else 'diameter': v[0]})
        prompt = (tr('Le rayon mesure {n} cm. Quel est le diamètre en cm ?', 'The radius is {n} cm. What is the diameter in cm?', 'نصف القطر {n} cm. كم يبلغ القطر بالسنتيمتر؟') if kind == 'multiply' else
                  tr('Le diamètre mesure {n} cm. Quel est le rayon en cm ?', 'The diameter is {n} cm. What is the radius in cm?', 'القطر {n} cm. كم يبلغ نصف القطر بالسنتيمتر؟'))
        question = fill(prompt, n=v[0])
        hint = tr('Un diamètre passe par le centre et réunit 2 rayons.', 'A diameter passes through the centre and joins 2 radii.', 'القطر يمر بالمركز ويتكون من نصفي قطر.')
        equation = f'{radius} × 2 = {diameter} cm' if kind == 'multiply' else f'{diameter} ÷ 2 = {radius} cm'
    else:
        a, b = v[0], v[-1]
        answer = 2 * (a + b)
        shape = 'rhombus' if kind == 'multiply' else 'rectangle' if course == 'G02' else 'parallelogram'
        scene.update(shape=shape, lengths=[a, b, a, b], unit='cm')
        question = tr('Quel est le périmètre en cm de cette figure ?', 'What is the perimeter of this figure in cm?', 'ما محيط هذا الشكل بالسنتيمتر؟')
        hint = tr('Suis tout le contour. Additionne la longueur de chaque côté une seule fois.',
                  'Follow the whole outline. Add the length of each side once.', 'اتبع المحيط كاملا واجمع طول كل ضلع مرة واحدة.')
        equation = f'{a} + {b} + {a} + {b} = {answer} cm'
    return {'question': question, 'answer': str(answer), 'answer_type': 'integer', 'choices': choices,
            'hint': hint, 'explanation': tr(equation, equation, equation), 'interaction': scene}
