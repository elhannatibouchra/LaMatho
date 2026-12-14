import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validate_resources import validate,validate_schema,load,validate_reference,reject_oriental_digits
from jsonschema import ValidationError
class TestResources(unittest.TestCase):
    def test_catalog_and_reference(self):
        self.assertEqual(validate(),{'worlds':3,'catalog_courses':15,'reference_courses':3,'reference_exercises':60,'api_routes':15})
    def test_missing_translation_rejected(self):
        c=load('resources/courses/N01.json');del c['intro']['ar']
        with self.assertRaises(ValidationError):validate_schema('course',c)
    def test_invalid_level_rejected(self):
        c=load('resources/courses/N01.json');c['levels'][0]['level']=4
        with self.assertRaises(ValidationError):validate_schema('course',c)
    def test_invalid_choice_rejected(self):
        ex=load('resources/courses/N01.json')['levels'][0]['exercises'][0];ex['answer']={'type':'choice','value':'a'}
        with self.assertRaises(ValidationError):validate_schema('exercise',ex)
    def test_public_api_does_not_expose_private_answers(self):
        a=load('contracts/openapi.json')['components']['schemas']
        self.assertFalse({'answer','explanation','params'} & set(a['PublicExercise']['properties']))
        self.assertNotIn('correct_choice_id',a['PublicDiagnosis']['properties'])
    def test_all_three_initial_courses(self):
        c=load('resources/catalog.json'); self.assertEqual({x['id'] for x in c['courses'] if x['status']=='reference'},{'N01','G01','M01'})
    def test_reject_oriental_digits(self):
        for text in ('١٢٣','۱۲۳'):
            with self.assertRaises(ValueError):reject_oriental_digits({'ar':text})
        c=load('resources/courses/M01.json');c['intro']['ar']='١٢٣'
        with self.assertRaises(ValidationError):validate_schema('course',c)
    def test_wrong_numeric_answer_rejected(self):
        for cid in ('N01','G01','M01'):
            ex=load(f'resources/courses/{cid}.json')['levels'][0]['exercises'][0];ex['answer']['value']='9999999'
            with self.assertRaises(ValueError):validate_reference(ex)
    def test_wrong_comparison_rejected(self):
        c=load('resources/courses/N01.json')
        for lvl in c['levels']:
            for ex in lvl['exercises']:
                if ex['operation']=='compare_integer':
                    validate_reference(ex)
                    ex['answer']['value']='9999999'
                    with self.assertRaises(ValueError):validate_reference(ex)
    def test_invalid_length_unit(self):
        ex=load('resources/courses/M01.json')['levels'][0]['exercises'][0];ex['params']['to_unit']='kg'
        with self.assertRaises(ValueError):validate_reference(ex)
    def test_all_levels_have_five_exercises_and_bonus(self):
        for cid in ('N01','G01','M01'):
            c=load(f'resources/courses/{cid}.json');self.assertTrue(all(len(l['exercises'])>=5 for l in c['levels']));self.assertTrue(c['bonus']['exercises'])
if __name__=='__main__':unittest.main()
