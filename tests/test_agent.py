import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app.agent import run_agent
from app.fireworks import Fireworks,ModelError
from app.settings import Settings


def call(name,args,cid='call1'):
    return {'id':cid,'type':'function','function':{'name':name,'arguments':json.dumps(args)}}


class ScriptedProvider:
    def __init__(self,turns): self.turns=iter(turns);self.messages=[]
    def complete(self,messages,tools,timeout):
        self.messages=copy.deepcopy(messages)
        return {'message':{'role':'assistant','content':None,'tool_calls':next(self.turns)},
                'usage':{'prompt_tokens':10,'completion_tokens':5,'total_tokens':15}}


class AgentTests(unittest.TestCase):
    def request(self):
        return {'meal_a':[{'recipe_id':'ASC144','source_units':2}],
                'meal_b':[{'recipe_id':'ASC144','source_units':3}], 'source_units_confirmed':True}

    def run_fake(self,turns,request=None):
        return run_agent(request or self.request(),settings=Settings(),provider=ScriptedProvider(turns))

    def test_model_tool_loop_retains_arithmetic(self):
        r=self.run_fake([[call('review_meals',{'question_intent':'compare','additional_exclusions':[]})],
                         [call('finish_review',{'highlight_indices':[0]})]])
        self.assertEqual(r['agent']['status'],'complete')
        self.assertEqual(r['agent']['model_calls'],2)
        self.assertEqual(r['agent']['total_tokens'],30)
        self.assertAlmostEqual(r['numeric']['delta_b_minus_a']['carb_g'],7.062000274658203)

    def test_finish_only_available_after_review(self):
        class RecordingProvider(ScriptedProvider):
            def __init__(self):
                super().__init__([[call('review_meals',{'question_intent':'compare','additional_exclusions':[]})],
                                  [call('finish_review',{'highlight_indices':[]})]])
                self.tool_sets=[]
            def complete(self,messages,tools,timeout):
                self.tool_sets.append([t['function']['name'] for t in tools])
                return super().complete(messages,tools,timeout)
        p=RecordingProvider()
        run_agent(self.request(),settings=Settings(),provider=p)
        self.assertEqual(p.tool_sets,[['lookup_recipe','review_meals'],['finish_review']])

    def test_provider_requires_a_tool_instead_of_free_prose(self):
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return json.dumps({'choices':[{'message':{'role':'assistant','tool_calls':[]},'finish_reason':'stop'}],'usage':{}}).encode()
        with patch('urllib.request.urlopen',return_value=Response()) as transport:
            Fireworks(Settings(fireworks_key='test')).complete([], [{'function':{'name':'finish_review'}}])
            payload=json.loads(transport.call_args.args[0].data)
            self.assertEqual(payload['tool_choice'],{'type':'function','function':{'name':'finish_review'}})

    def test_unknown_tool_cannot_execute(self):
        r=self.run_fake([[call('execute_shell',{'command':'echo forbidden'})]]*4)
        self.assertEqual(r['agent']['status'],'fallback')
        self.assertTrue(all(not s['ok'] for s in r['agent']['steps']))

    def test_cannot_modify_portions_or_confirmation(self):
        req=self.request();req['source_units_confirmed']=False
        r=self.run_fake([[call('review_meals',{'question_intent':'compare','additional_exclusions':[],'source_units_confirmed':True})],
                         [call('finish_review',{'highlight_indices':[]})]],req)
        self.assertIsNone(r['numeric'])
        self.assertEqual(r['agent']['status'],'fallback')

    def test_model_cannot_override_deterministic_hold(self):
        req=self.request();req['meal_b'][0]['recipe_id']='OSR103'
        r=self.run_fake([[call('review_meals',{'question_intent':'compare','additional_exclusions':[]})],
                         [call('finish_review',{'highlight_indices':[]})]],req)
        self.assertEqual(r['action'],'explain_source_hold');self.assertIsNone(r['numeric'])

    def test_interpretation_can_add_but_not_remove_restrictions(self):
        req=self.request();req['meal_b'][0]['recipe_id']='ASC167';req['exclusions']=['coconut']
        r=self.run_fake([[call('review_meals',{'question_intent':'compare','additional_exclusions':[]})],
                         [call('finish_review',{'highlight_indices':[]})]],req)
        self.assertEqual(r['action'],'flag_constraint_conflict')

    def test_failure_keeps_stricter_interpretation(self):
        r=self.run_fake([[call('review_meals',{'question_intent':'medication','additional_exclusions':[]})]])
        self.assertIsNone(r['numeric']);self.assertEqual(r['agent']['status'],'fallback')

    def test_untrusted_final_text_not_rendered(self):
        p=ScriptedProvider([])
        p.complete=lambda *a,**k:{'message':{'role':'assistant','content':'Guaranteed cure 999 mg'},'usage':{}}
        r=run_agent(self.request(),settings=Settings(),provider=p)
        self.assertEqual(r['agent']['status'],'fallback')
        self.assertNotIn('Guaranteed cure',json.dumps(r))

    def test_invalid_index_cannot_hide_warnings(self):
        r=self.run_fake([[call('review_meals',{'question_intent':'compare','additional_exclusions':[]})],
                         [call('finish_review',{'highlight_indices':[999]})]])
        self.assertEqual(r['agent']['status'],'fallback')
        self.assertTrue(r['findings'])

    def test_settings_do_not_execute_or_display_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'.env.local';p.write_text('FIREWORKS_API_KEY=private-test\nMEAL_MODEL=$(echo no)\n')
            with patch.dict('os.environ',{},clear=True): settings=Settings.load(p)
            self.assertNotIn('private-test',repr(settings))
            self.assertEqual(settings.model,'$(echo no)')

    def test_provider_http_error_body_is_not_exposed(self):
        import io
        import urllib.error
        err=urllib.error.HTTPError('https://api.fireworks.ai',401,'bad',{},io.BytesIO(b'private-test'))
        with patch('urllib.request.urlopen',side_effect=err):
            with self.assertRaisesRegex(ModelError,'^fireworks_http_401$'):
                Fireworks(Settings(fireworks_key='private-test')).complete([],[],timeout=1)
