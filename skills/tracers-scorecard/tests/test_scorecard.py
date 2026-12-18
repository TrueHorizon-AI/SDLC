"""Run with python3 -m unittest discover -s tests from the skill folder."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from records import REVIEW_CHECKS, build, read, summary
from scorecard import render

CFG = read(ROOT/'examples/config.json')
ALL = read(ROOT/'examples/records.json')
ONE = [r for r in ALL if r['work']=='EX-1000' and r['kind']!='evaluation']
START, PART, REVIEW, FINAL, OBS, AUDIT = ONE


def clone(event, **fields):
    return dict(deepcopy(event),id=str(uuid4()),**fields)


class Measures(unittest.TestCase):
    def test_duplicate_and_correction(self):
        self.assertEqual(build(ONE+ONE,CFG)['skipped'],6)
        a = clone(OBS)
        a['data']['defects']=7
        with self.assertRaisesRegex(ValueError,'Conflicting slot'):
            build(ONE+[a],CFG)
        b = clone(a,supersedes=[OBS['id'],a['id']])
        self.assertEqual(build(ONE+[a,b],CFG)['items'][0]['v']['defects'],1)
        with self.assertRaisesRegex(ValueError,'Conflicting content'):
            build(ONE+[dict(a,id=OBS['id'])],CFG)

    def test_candidate_audit(self):
        def score(*units):
            event=clone(AUDIT,data={'candidates':list(units)})
            return build([START,FINAL,event],CFG)['items'][0]['v']
        first=dict(slot='a',declared='T2',required='T2',grouping='coherent',traceable=True)
        second=dict(first,slot='b')
        good=score(first,second)
        for k in ['tier_recorded','tier_match','grouping','traceable']:
            self.assertEqual(good[k],1)
        for reason in ['mixed','bundled','fragmented']:
            bad=score(first,dict(second,declared='T1',grouping=reason,traceable=False))
            self.assertEqual([bad[k] for k in ['tier_recorded','tier_match','grouping','traceable']],[1,0,0,0])
        missing=score(first,dict(second,declared='missing'))
        self.assertNotIn('tier_match',missing)
        self.assertEqual(missing['tier_recorded'],0)
        partial=score(first,dict(slot='b',required='T2'))
        for k in ['tier_match','tier_recorded','traceable','grouping']:
            self.assertNotIn(k,partial)
            self.assertNotIn(k,build([dict(START,version='1.1.0'),FINAL],CFG)['items'][0]['v'])
        for units in [[],[first,dict(first,declared='T3')],[{'slot':'a'}],[dict(first,required='T4')]]:
            with self.assertRaises(ValueError):
                score(*units)

    def test_review_direction_independent_of_initial_route(self):
        high=dict(slot='a',declared='T3',required='T2')
        low=dict(slot='b',declared='T1',required='T3')
        correct=dict(slot='c',declared='T2',required='T2')
        for units,over,under in [([high,low],1,1),([correct],0,0),([high],1,0),([low],0,1)]:
            event=clone(AUDIT,data=dict(routing='correct',candidates=units))
            v=build([START,FINAL,event],CFG)['items'][0]['v']
            self.assertEqual((v['tier_over'],v['tier_under']),(over,under))
            self.assertEqual(v['tier_match'],int(not (over or under)))
            self.assertEqual(v['misroute'],0)
        for partial in [dict(slot='z',declared='missing'), dict(slot='z',declared='T1'),
                        dict(slot='z',required='T2')]:
            event=clone(AUDIT,data=dict(candidates=[high,partial]))
            v=build([START,FINAL,event],CFG)['items'][0]['v']
            for key in ('tier_under','tier_over','tier_match'):
                self.assertNotIn(key,v)

    def test_scope_weight_and_missing_data(self):
        a=dict(slot='a',declared='T3',required='T2',grouping='mixed',
               critical_scope=dict(purposes=2,unrelated=1))
        b=dict(slot='b',declared='T3',required='T3',grouping='coherent',
               critical_scope=dict(purposes=1,unrelated=0))
        def rows(*units):
            return [START,FINAL,clone(AUDIT,data=dict(candidates=list(units)))]
        items=rows(a,b,dict(slot='c',declared='T1'))
        single=[clone(r,work='different') for r in rows(b)]
        stats=summary(build(items+single,CFG))[0]
        self.assertEqual(stats['critical_extra'],(.5,2,2))
        self.assertAlmostEqual(stats['critical_share'][0],100/6)
        self.assertEqual(stats['critical_share'][1:],(2,2))
        for batch in [rows(dict(slot='x',declared='T2')),rows(a,dict(slot='x',declared='T3')),
                      rows(a,dict(slot='x',declared='missing')),rows(a,dict(slot='x',required='T3')),
                      [START,items[-1]]]:
            v=build(batch,CFG)['items'][0]['v']
            for k in ('critical_extra','critical_share'):
                self.assertNotIn(k,v)

    def test_scope_validation(self):
        a=dict(slot='a',declared='T3',critical_scope=dict(purposes=2,unrelated=1))
        invalid=[dict(a,declared='T2'),dict(a,grouping='coherent')]
        for total,extra in [(0,0),(1,1),(2,4),(2,-1),(2,True),(1.5,0)]:
            invalid.append(dict(a,critical_scope=dict(purposes=total,unrelated=extra)))
        invalid.append(dict(a,critical_scope=dict(purposes=1)))
        for unit in invalid:
            with self.assertRaises(ValueError):
                build([START,FINAL,clone(AUDIT,data=dict(candidates=[unit]))],CFG)

    def test_old_audit_can_measure_direction_without_scope(self):
        unit=dict(slot='x',declared='T3',required='T2')
        old=clone(AUDIT,version='1.3.0',data=dict(candidates=[unit]))
        v=build([START,FINAL,old],dict(CFG,version='1.3.0'))['items'][0]['v']
        self.assertEqual(v['tier_over'],1)
        self.assertNotIn('critical_extra',v)
        self.assertNotIn('critical_share',v)

    def test_review_practice(self):
        def measure(*units, final=True):
            audit=clone(AUDIT,data={'candidates':list(units)})
            data=build([START,audit]+([FINAL] if final else []),CFG)
            return summary(data)[0]
        first=dict(slot='a',grouping='mixed',traceable=True,**dict.fromkeys(REVIEW_CHECKS,'pass'))
        second=dict(first,slot='b',grouping='coherent')
        self.assertEqual(measure(first,second)['grouping'],(0,1,1))
        for key in REVIEW_CHECKS:
            for outcome,expected in [('pass',100),('fail',0),('na',100)]:
                result=measure(first,dict(second,**{key:outcome}))
                self.assertEqual(result[key],(expected,1,1))
                self.assertEqual(result['traceable'],(100,1,1))
            self.assertEqual(measure(first,dict(slot='b',declared='T1'))[key],(None,0,1))
            self.assertEqual(measure(dict(first,**{key:'na'}))[key],(None,0,1))
            self.assertEqual(measure(first,final=False)[key],(None,0,0))
            for invalid in (True,'unknown',None):
                with self.assertRaises(ValueError):
                    measure(dict(first,**{key:invalid}))

    def test_legacy_review_audit(self):
        unit=dict(slot='a',declared='T3',required='T3',grouping='coherent',traceable=True)
        old=clone(AUDIT,version='1.2.0',data={'candidates':[unit]})
        data=build([START,FINAL,old],dict(CFG,version='1.2.0'))
        self.assertEqual(summary(data)[0]['grouping'],(100,1,1))
        for key in REVIEW_CHECKS:
            self.assertEqual(summary(data)[0][key],(None,0,1))

    def test_overlap(self):
        shared = [clone(r,work='copy') for r in ONE]
        src = build(ONE,CFG)['items'][0]
        items = build(ONE+shared,CFG)['items']
        self.assertAlmostEqual(sum(i['v']['effort'] for i in items),src['v']['effort'])
        self.assertEqual(items[0]['v']['review']*2,src['v']['review'])

    def test_partial(self):
        i = build([START,FINAL],CFG)['items'][0]
        self.assertNotIn('effort',i['v'])
        self.assertNotIn('defects',i['v'])
        self.assertEqual(len(build([FINAL],CFG)['orphans']),1)
        self.assertIsNone(summary(build([START],CFG))[0]['lead'][0])
        with self.assertRaisesRegex(ValueError,'window'):
            build([START,FINAL,clone(OBS,at=FINAL['at'])],CFG)
        with self.assertRaisesRegex(ValueError,'unexpected'):
            build([dict(START,name='person')],CFG)

    def test_evaluation(self):
        event=clone(FINAL,kind='evaluation',data=dict(first_ready=PART['at'],passed=3,checks=4))
        v=build(ONE+[event],CFG)['items'][0]['v']
        self.assertEqual(v['first_pass'],0)
        self.assertEqual(v['checks_passed'],75)
        with self.assertRaises(ValueError):
            build([clone(event,data=dict(passed=2,checks=1))],CFG)

    def test_human_decisions(self):
        entries=[dict(slot='r1',outcome='clarified',unnecessary=False),
                 dict(slot='r2',outcome='technical')]
        def evaluate(ds):
            event=clone(FINAL,kind='evaluation',data=dict(human_decisions=ds))
            return build(ONE+[event],CFG)['items'][0]['v']
        self.assertNotIn('decisions',build(ONE,CFG)['items'][0]['v'])
        self.assertEqual(evaluate([])['decisions'],0)
        values=evaluate(entries)
        self.assertEqual(values['decisions'],2)
        self.assertNotIn('unnecessary',values)
        self.assertEqual(values['decision_clarified'],1)
        self.assertEqual(values['decision_technical'],1)
        self.assertEqual(values['decision_approved'],0)
        entries[1]['unnecessary']=True
        self.assertEqual(evaluate(entries)['unnecessary'],1)
        with self.assertRaisesRegex(ValueError,'decision slot'):
            evaluate(entries+[dict(slot='r1',outcome='approved')])
        with self.assertRaises(ValueError):
            evaluate([dict(slot='r1',outcome='pending')])

    def test_stable_elapsed_and_effort(self):
        def observed(**values):
            item=clone(OBS,data=values)
            return build([START,PART,REVIEW,FINAL,item],CFG)['items'][0]['v']
        clear=observed(stability='clear',rework_minutes=0)
        self.assertEqual(clear['lead'],clear['stable_time'])
        self.assertEqual(clear['effort'],clear['full_effort'])
        fixed=observed(stability='restored',last_verified=OBS['at'],rework_minutes=90)
        self.assertAlmostEqual(fixed['stable_time'],fixed['lead']+24*CFG['window_days'])
        self.assertAlmostEqual(fixed['full_effort'],fixed['effort']+1.5)
        unresolved=observed(stability='open',rework_minutes=10)
        self.assertEqual(unresolved['unstable'],1)
        self.assertNotIn('stable_time',unresolved)
        unknown=observed(defects=0)
        self.assertNotIn('unstable',unknown)
        self.assertNotIn('full_effort',unknown)
        with self.assertRaisesRegex(ValueError,'conflicts'):
            observed(stability='clear',defects=1)
        for stamp in [FINAL['at'],'2099-01-01T00:00:00Z']:
            with self.assertRaisesRegex(ValueError,'within follow-up'):
                observed(stability='restored',last_verified=stamp)
        with self.assertRaisesRegex(ValueError,'repair time'):
            observed(stability='restored')

    def test_legacy_and_current_measurements_can_coexist(self):
        old=[dict(r,version='1.0.0') for r in ONE if r['kind']!='followup']
        old.append(clone(OBS,version='1.0.0',data=dict(defects=0,failed=False)))
        data=build(old,dict(CFG,version='1.0.0'))
        self.assertNotIn('stable_time',data['items'][0]['v'])
        update=clone(FINAL,kind='evaluation',data=dict(human_decisions=[]))
        self.assertEqual(build(old+[update],CFG)['items'][0]['v']['decisions'],0)

    def test_example(self):
        data=build(ALL,CFG)
        self.assertEqual(len(data['items']),128)
        self.assertEqual(summary(data)[0]['lead'][1],62)
        with tempfile.TemporaryDirectory() as tmp:
            render(data,Path(tmp),True)
            for file in ('summary.md','scorecard.html'):
                self.assertEqual((Path(tmp)/file).read_bytes(),(ROOT/'examples'/file).read_bytes())
            self.assertNotIn('"actor"',(Path(tmp)/'scorecard.html').read_text())


class Storage(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name)
        self.app=self.home/'project'
        self.app.mkdir()

    def cli(self,*args,events=None,ok=True):
        cmd=[sys.executable,str(ROOT/'scripts/scorecard.py'),*args]
        r=subprocess.run(cmd,cwd=self.app,env=dict(os.environ,HOME=str(self.home)),
                         text=True,capture_output=True,input=json.dumps(events))
        self.assertEqual(r.returncode==0,ok,r.stderr)
        return r.stdout

    def test_personal_external_and_off(self):
        self.cli('add','-',events=ONE,ok=False)
        self.cli('init','personal','--config',str(ROOT/'assets/config.example.json'))
        self.cli('add','-',events=ONE)
        self.assertIn('0 new',self.cli('add','-',events=ONE))
        self.cli('pause')
        self.cli('add','-',events=ONE,ok=False)
        self.cli('resume')
        self.cli('report')
        self.cli('init','external','--directory',str(self.home/'external'),'--config',str(ROOT/'assets/config.example.json'))
        self.assertIn('0 items',self.cli('validate'))
        self.cli('init','disabled')
        self.cli('report',ok=False)
        self.assertFalse(list(self.app.iterdir()))

    def test_branch_merge(self):
        def git(*args):
            subprocess.run(['git','-c','user.name=Test','-c','user.email=test@example.invalid',
                            '-c','commit.gpgsign=false','-c','core.hooksPath=/dev/null',*args],
                           cwd=self.app,check=True,capture_output=True)
        def save(events):
            self.cli('add','-',events=events)
            git('add','.tracers')
            git('commit','-m','Test records')
        git('init','-b','main')
        self.cli('init','shared','--config',str(ROOT/'assets/config.example.json'))
        save(START)
        git('switch','-c','codex/part')
        save(PART)
        git('switch','main')
        save(REVIEW)
        git('merge','--no-edit','codex/part')
        save([FINAL,OBS,AUDIT])
        self.assertIn('1 items, 0 without starts',self.cli('validate'))
        self.assertEqual(len(list((self.app/'.tracers/scorecard/records').rglob('*.json'))),6)
        self.cli('report')
        self.assertFalse(list(self.app.rglob('*.html')))
