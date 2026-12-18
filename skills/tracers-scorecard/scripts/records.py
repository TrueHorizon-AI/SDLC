"""Immutable records and deterministic reconciliation. Standard library only."""
import json
import math
import re
import uuid
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.4.0'
VERSIONS = ('1.0.0', '1.1.0', '1.2.0', '1.3.0', VERSION)
DECISIONS = {
    'approved':'Approved as proposed',
    'clarified':'Approved after clarification',
    'technical':'Technical direction changed',
    'product':'Product assumption corrected',
    'defect':'Defect caught by a human'
}
BASES = ['observed', 'calculated', 'estimated', 'self-reported', 'unavailable']
STAGES = ['planning', 'implementation', 'review', 'correction']
KINDS = ['productive', 'oversight', 'avoidable', 'corrective']
RUBRIC = ['explain', 'maintain', 'recover']
SLUG = {'type':'string', 'pattern':r'^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$'}
STAMP = {'type':'string', 'format':'date-time', 'pattern':r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$'}
UID = {'type':'string','pattern':'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'}
COUNT = {'type':'integer','minimum':0,'maximum':1000000000}
FLAG = {'type':'boolean'}

def obj(fields, optional=()):
    return {'type':'object','properties':fields,'required':[k for k in fields if k not in optional],
            'additionalProperties':False}

def enum(*choices):
    return {'type':'string','enum':list(choices)}

def arr(field):
    return {'type':'array','items':field,'uniqueItems':True}

INTERVAL = obj({'stage':enum(*STAGES),'start':STAMP,'end':STAMP})
DECISION = obj({'slot':SLUG,'outcome':enum(*DECISIONS),'unnecessary':FLAG},['unnecessary'])
TIERS = ('T0','T1','T2','T3')
# Missing means unknown. Only an explicit na removes a candidate from a check.
REVIEW_CHECKS = {
    'planned': ('Independent changes identified', 'Before coding, the plan separates independent decisions, explains necessary coupling and identifies checks and reviewers.'),
    'sequenced': ('Review sequence followed', 'Work followed the dependency order and required pauses, including justified replanning before a change in direction.'),
    'scope_match': ('Review scope matched', 'The actual diff contains the intended change, its checks and essential documentation, with no extra or missing work.'),
    'presentation': ('Review ready to inspect', 'The exact change was staged for review or the reviewer received an explained, inspectable equivalent.'),
    'decision_clear': ('Decision made clear', 'The request names the behaviour, recommendation, consequence, evidence and risk the human is asked to accept for this revision.'),
    'exercised': ('Behaviour exercised', 'Evidence shows the changed workflow ran through the interface used by a person or consuming system, with an observed result.')
}
CRITICAL_SCOPE = obj({'purposes':dict(COUNT,minimum=1),'unrelated':COUNT})
CANDIDATE = obj({'slot':SLUG,'declared':enum(*TIERS,'missing'),'required':enum(*TIERS),
                 'grouping':enum('coherent','mixed','fragmented','bundled'),
                 'critical_scope':CRITICAL_SCOPE, 'traceable':FLAG, **dict.fromkeys(REVIEW_CHECKS,enum('pass','fail','na'))},
                ['declared','required','grouping','traceable','critical_scope',*REVIEW_CHECKS])
DATA = {
    'start':obj({'team':SLUG,'cohort':enum('baseline','current'),'process':SLUG,
                 'process_version':SLUG,'type':enum('feature','defect','maintenance','incident'),
                 'complexity':enum('small','medium','large','unknown'),
                 'tier':enum('T0','T1','T2','T3','unclassified'),'ai':enum('yes','no','unknown'),
                 'harness':SLUG,'model':SLUG,'review_policy':SLUG,'autonomy':SLUG},
                ['review_policy','autonomy']),
    'contribution':obj({'slot':SLUG,'actor':SLUG,'active':arr(INTERVAL),
                        'interventions':obj(dict.fromkeys(KINDS,COUNT)),
                        'ai_cents':COUNT,'infrastructure_cents':COUNT},
                       ['active','interventions','ai_cents','infrastructure_cents']),
    'validated':obj({'complete':FLAG,'waiting_minutes':COUNT},['waiting_minutes']),
    'followup':obj({'defects':COUNT,'failed':FLAG,'rework_minutes':COUNT,'debt_minutes':COUNT,
                    'remediation_cents':COUNT,'incident_cents':COUNT,
                    'stability':enum('clear','restored','open'),'last_verified':STAMP},
                   ['defects','failed','rework_minutes','debt_minutes','remediation_cents','incident_cents','stability','last_verified']),
    'evaluation':obj({'first_ready':STAMP,'agent_review_seconds':COUNT,'findings':COUNT,
                     'passed':COUNT,'checks':COUNT,'human_decisions':arr(DECISION)},
                     ['human_decisions','first_ready','agent_review_seconds','findings','passed','checks']),
    'audit':obj({'candidates':dict(arr(CANDIDATE),minItems=1),
                 'comprehension':obj(dict.fromkeys(RUBRIC,FLAG)),
                 'routing':enum('correct','under','over','new-evidence','unassessed'),
                 'escaped_risk':FLAG,'architectural_exception':FLAG},
                ['candidates','comprehension','routing','escaped_risk','architectural_exception'])
}
COMMON = {'version':enum(*VERSIONS),'id':UID,'project':SLUG,'work':SLUG,'at':STAMP,
          'basis':enum(*BASES),'ref':SLUG,'supersedes':arr(UID)}
SCHEMAS = {k:obj({**COMMON,'kind':enum(k),'data':v},['supersedes']) for k,v in DATA.items()}
SCHEMA = {'$schema':'https://json-schema.org/draft/2020-12/schema',
          'title':'TRACERS Scorecard '+VERSION,'oneOf':list(SCHEMAS.values())}
CONFIG = obj({'version':enum(*VERSIONS),'mode':enum('personal','shared','external'),
              'currency':{'type':'string','pattern':'^[A-Z]{3}$'},
              'window_days':{'type':'integer','minimum':1,'maximum':365},
              'blended_hourly_cents':COUNT,'min_sample':{'type':'integer','minimum':1,'maximum':10000},
              'expected':obj({'baseline':COUNT,'current':COUNT})},
             ['blended_hourly_cents','expected'])

def moment(s):
    return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)

def check(value,schema,where='record'):
    typ=schema['type']
    expected={'integer':int,'boolean':bool,'string':str,'array':list,'object':dict}
    if type(value) is not expected[typ]:
        raise ValueError(f'{where} must be {typ}')
    if typ=='object':
        missing=set(schema['required'])-value.keys()
        if missing:
            raise ValueError(f'{where} missing {sorted(missing)}')
        if value.keys()-schema['properties'].keys():
            raise ValueError(f'{where} unexpected fields, only use the published schema')
        for name,entry in value.items():
            check(entry,schema['properties'][name],where+'.'+name)
    elif typ=='array':
        if len(value)<schema.get('minItems',0):
            raise ValueError(f'{where} must not be empty')
        if len({canonical(e) for e in value})!=len(value):
            raise ValueError(f'{where} contains a duplicate')
        for i,entry in enumerate(value):
            check(entry,schema['items'],f'{where}[{i}]')
    elif typ=='string':
        if ('pattern' in schema and not re.fullmatch(schema['pattern'],value)) or (
                'enum' in schema and value not in schema['enum']):
            raise ValueError(f'{where} outside the allowed values')
        if 'format' in schema:
            moment(value)
    elif typ=='integer' and not schema['minimum']<=value<=schema['maximum']:
        raise ValueError(f'{where} out of range')

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)

def parse(s):
    def pairs(entries):
        d=dict(entries)
        if len(d)!=len(entries):
            raise ValueError('Duplicate JSON key')
        return d
    return json.loads(s,object_pairs_hook=pairs)

def read(p):
    return parse(Path(p).read_text(encoding='utf8'))

def key(r):
    return r['project'],r['work'],r['kind'],r['data'].get('slot','')

def validate(r):
    if not isinstance(r,dict) or not isinstance(r.get('kind'),str) or r['kind'] not in SCHEMAS:
        raise ValueError('Unknown record kind')
    check(r,SCHEMAS[r['kind']])
    if r['kind']=='audit' and 'candidates' in r['data']:
        units=r['data']['candidates']
        if len({u['slot'] for u in units})!=len(units):
            raise ValueError('Use one entry per candidate slot')
        if any(len(u)==1 for u in units):
            raise ValueError('Omit candidates without observations')
        for unit in units:
            scope=unit.get('critical_scope')
            if scope is None:
                continue
            if unit.get('declared')!='T3':
                raise ValueError('Only reviews presented as T3 can record critical scope')
            if scope['unrelated']>=scope['purposes']:
                raise ValueError('Count at least one primary review purpose')
            if scope['unrelated'] and unit.get('grouping')=='coherent':
                raise ValueError('Unrelated purposes contradict coherent grouping')
    if r['kind']=='followup':
        d=r['data']
        state=d.get('stability')
        if ('last_verified' in d)!=(state=='restored'):
            raise ValueError('Only restored outcomes require a last verified repair time')
        if state=='clear' and any(d.get(k) for k in ('defects','failed','rework_minutes')):
            raise ValueError('Clear stability conflicts with corrective work or failures')
    if r['kind']=='evaluation':
        d=r['data']
        decisions=d.get('human_decisions',[])
        if len({entry['slot'] for entry in decisions})!=len(decisions):
            raise ValueError('Use one result per human decision slot')
        if ('checks' in d)!=('passed' in d) or ('checks' in d and not 0<=d['passed']<=d['checks']) or d.get('checks')==0:
            raise ValueError('Supply a positive check count and a valid number passed')
        if d.get('first_ready',r['at'])>r['at']:
            raise ValueError('Evaluation predates first candidate')
    if r['id'] in r.get('supersedes',[]):
        raise ValueError('Cannot supersede itself')
    if r['kind'] in ('audit','followup','evaluation') and not r['data']:
        raise ValueError('Omit an empty observation')
    for i in r['data'].get('active',[]):
        if not i['start'] < i['end'] <= r['at']:
            raise ValueError('Intervals must be positive and end by record time')
    if r['kind']=='contribution' and r['basis']=='unavailable' and len(r['data'])>2:
        raise ValueError('Omit unavailable values')
    if r['basis']=='unavailable' and r['kind']!='contribution':
        raise ValueError('Only a contribution placeholder can be unavailable')

def reconcile(records):
    """Return active observations. Stop on ambiguous merges, never pick last writer."""
    by_id={}
    for r in records:
        validate(r)
        if r['id'] in by_id and by_id[r['id']]!=r:
            raise ValueError('Conflicting content for ID '+r['id'])
        by_id[r['id']]=r
    hidden=set()
    for ident,r in by_id.items():
        for old in r.get('supersedes',[]):
            if old not in by_id or key(by_id[old])!=key(r):
                raise ValueError('Correction must reference existing IDs in the same slot: '+ident)
            hidden.add(old)
    seen=set()
    def visit(ident,path):
        if ident in path:
            raise ValueError('Cyclic correction')
        if ident not in seen:
            for old in by_id[ident].get('supersedes',[]):
                visit(old,path|{ident})
            seen.add(ident)
    active={}
    for ident in sorted(by_id):
        visit(ident,set())
        if ident in hidden:
            continue
        r=by_id[ident]
        k=key(r)
        if k in active:
            a=active[k]
            if any(a.get(f)!=r.get(f) for f in ['at','basis','data','ref']):
                raise ValueError('Conflicting slot '+('/'.join(k))+'. Supersede all heads: '+a['id']+' '+ident)
            continue
        active[k]=r
    return list(active.values()),len(records)-len(active)

# ID, display name, unit, statistic, direction (+1 larger is better), scope, definition.
METRICS = [
 ('lead','Time to verified delivery','h','median',-1,'Delivery','Hours from acceptance to validation in the target environment.'),
 ('stable_time','Time to stable outcome','h','median',-1,'Delivery','Acceptance to validation or final verified repair holding through follow-up. Check unresolved work alongside this median.'),
 ('unstable','Unresolved at window close','%','rate',-1,'Delivery','Share of assessed outcomes still affected by an unresolved issue at the follow-up cutoff.'),
 ('full_effort','Effort including rework','h','mean',-1,'Delivery','Active human hours through validation plus attributable rework through the window, including unresolved outcomes.'),
 ('effort','Human effort','h','mean',-1,'Attention','Active person-hours per outcome, with concurrent work apportioned.'),
 ('review','Active review','min','mean',-1,'Attention','Human review minutes per outcome. Excludes time waiting.'),
 ('defects','Escaped defects','%','rate',-1,'Quality','Share with one or more confirmed defects during follow-up.'),
 ('failure','Change failures','%','rate',-1,'Quality','Share requiring recovery, an urgent fix or rollback during follow-up.'),
 ('rework','Rework','min','mean',-1,'Quality','Corrective minutes during follow-up, after validation.'),
 ('understanding','Comprehension','%','rate',1,'Understanding','Sampled handoffs passing explanation, maintenance and recovery.'),
 ('avoidable','Avoidable interruptions','/item','mean',-1,'Autonomy','Questions answerable from available evidence, per outcome.'),
 ('cost','Total cost','money','mean',-1,'Economics','Blended labour, AI, infrastructure, remediation and incident cost per outcome.'),
 ('tier_recorded','Tier recorded','%','rate',1,'Routing','Every audited candidate has an explicit effective tier. Missing labels fail. Unknown records are excluded.'),
 ('tier_match','Effective tier correct','%','rate',1,'Routing','All declared tiers match independent assessment of the actual changes. Requires a label and assessment for every candidate. Read with Tier recorded.'),
 ('tier_over','Overclassified at review','%','rate',-1,'Routing','Validated outcomes with at least one candidate above its independently assessed tier. All tiers must be known. Both directions can occur together.'),
 ('tier_under','Underclassified at review','%','rate',-1,'Routing','Validated outcomes with at least one candidate below its independently assessed tier. All tiers must be known. Compare with escaped risk.'),
 ('critical_extra','Unrelated purposes in T3 reviews','/item','mean',-1,'Routing','Mean count of separable purposes outside the intended scope across all reviews presented as T3 per measured outcome. Exclude necessary tests, evidence and documentation.'),
 ('critical_share','Unrelated share of T3 reviews','%','mean',-1,'Routing','For each outcome, divide unrelated purposes by all purposes in reviews presented as T3. Average these percentages across outcomes with complete counts. Measures scope, not time.'),
 ('grouping','Correct grouping','%','rate',1,'Routing','All changes form coherent units. Separable tiers stay apart, related risk stays visible and mandatory reviews are individual.'),
 ('traceable','Review tied to revision','%','rate',1,'Routing','Every review or summary identifies the exact patch and base or commit verified. A match does not imply approval.'),
 *((key,label,'%','rate',1,'Review practice',description)
   for key,(label,description) in REVIEW_CHECKS.items()),
 ('misroute','Initial misclassification','%','rate',-1,'Routing','Under- or over-classified at the time of the original decision.'),
 ('escaped','Escaped risk','%','rate',-1,'Routing','Audits finding a material risk missed before release.'),
 ('debt','Maintenance effort','min','mean',-1,'Maintenance','Minutes attributable to existing architecture during follow-up.'),
 ('exception','Architecture exceptions','%','rate',-1,'Maintenance','Sampled outcomes with a documented deviation from architecture policy.'),
 ('wait','Waiting for review','min','median',-1,'Attention','Elapsed waiting minutes, excluding active review.'),
 ('planning','Planning','min','mean',0,'Attention','Active planning minutes per outcome.'),
 ('implementation','Implementation','min','mean',0,'Attention','Active implementation minutes per outcome.'),
 ('correction','Corrective work','min','mean',-1,'Attention','Active correction minutes before validation.'),
 ('interruptions','All interventions','/item','mean',0,'Autonomy','All four classes of human intervention, excluding routine updates.'),
 ('productive','Productive input','/item','mean',0,'Autonomy','Decisions that changed or clarified the solution.'),
 ('oversight','Required oversight','/item','mean',0,'Autonomy','Required reviews without a substantive redirect.'),
 ('corrective','Corrective input','/item','mean',-1,'Autonomy','Redirects after a misunderstanding or unsuitable approach.'),
 ('autonomous','No avoidable intervention','%','rate',1,'Autonomy','Share with no avoidable interruption. Required reviews still apply.'),
 ('ai_cost','AI spend','money','mean',0,'Economics','Recorded inference and tooling spend per outcome.'),
 ('over','Initial overclassification','%','rate',-1,'Routing','Share of assessed routes that were too high given what was known.'),
 ('under','Initial underclassification','%','rate',-1,'Routing','Share of assessed routes that were too low.'),
 ('ready','Time to first candidate','min','median',-1,'Verification','Elapsed minutes from acceptance to the first candidate ready for review.'),
 ('agent_review','Agent review time','min','mean',0,'Verification','Independent agent review minutes across rounds. Excludes queues and human review.'),
 ('findings','Review findings','/item','mean',0,'Verification','Distinct confirmed issues found by independent review before validation.'),
 ('first_pass','First-pass acceptance','%','rate',1,'Verification','Share of outcomes passing all agreed independent checks on the first candidate.'),
 ('checks_passed','First-pass checks','%','mean',1,'Verification','Mean share of independent checks passed on the first candidate, weighting each outcome equally.'),
 ('decisions','Human decisions','/item','mean',0,'Human decisions','Completed human decisions per validated item with a complete record. Each reviewer decision counts once.'),
 *[('decision_'+key,label,'/item','mean',0,'Human decisions',
    'Mean decisions per measured item. '+label+'. Unchanged approval can still provide valuable oversight.')
   for key,label in DECISIONS.items()],
 ('unnecessary','Unnecessary human referrals','/item','mean',-1,'Human decisions','Independently assessed avoidable referrals per item. Overlaps the primary outcomes. Only fully assessed items with decisions count.'),
 ('discovery','New evidence','%','rate',0,'Routing','Legitimate reassessments following new evidence.'),
]
def allocate(groups):
    """Sweep independent actor timelines. Split concurrent seconds across items, then stages."""
    events=defaultdict(list)
    for item,rows in groups.items():
        for r in rows:
            d=r['data']
            for a in d.get('active',[]):
                for sign,field in [(1,'start'),(-1,'end')]:
                    events[d['actor']].append((moment(a[field]),item,a['stage'],sign))
    totals=defaultdict(lambda:defaultdict(float))
    for ticks in events.values():
        live=defaultdict(lambda:defaultdict(int))
        last=None
        for when,item,stage,sign in sorted(ticks):
            if live and when!=last:
                minutes=(when-last).total_seconds()/60/len(live)
                for work,stages in live.items():
                    for job in stages:
                        totals[work][job]+=minutes/len(stages)
            slots=live[item]
            slots[stage]+=sign
            if not slots[stage]:
                del slots[stage]
            if not slots:
                del live[item]
            last=when
    return totals

def build(records,cfg):
    check(cfg,CONFIG,'config')
    active,skipped=reconcile(records)
    groups=defaultdict(list)
    refs={}
    for r in active:
        if r['kind']=='contribution':
            ref=r['project'],r['work'],r['ref']
            if ref in refs:
                raise ValueError('Repeated contribution reference in '+r['work']+' across slots')
            refs[ref]=r
        groups[key(r)[:2]].append(r)
    totals=allocate(groups)
    items=[]
    orphans=[]
    for item,rows in sorted(groups.items()):
        project,work=item
        records_by_kind={r['kind']:r for r in rows}
        if 'start' not in records_by_kind:
            orphans.append(project+'/'+work)
            continue
        start=records_by_kind['start']
        final=records_by_kind.get('validated')
        obs=records_by_kind.get('followup')
        audit=records_by_kind.get('audit')
        evaluation=records_by_kind.get('evaluation')
        parts=[r for r in rows if r['kind']=='contribution']
        begin=start['at']
        end=final['at'] if final else None
        ident=project+'/'+work
        for r in rows:
            if r['at']<begin or (end and r['kind']=='contribution' and r['at']>end):
                raise ValueError(ident+' has an observation outside its valid interval')
            if any(x['start']<begin for x in r['data'].get('active',[])):
                raise ValueError(ident+' activity predates acceptance')
        if end and obs and (moment(obs['at'])-moment(end)).total_seconds()<86400*cfg['window_days']:
            raise ValueError(ident+' follow-up window has not elapsed at the supplied observation time')
        v,b={},{}
        def put(k,n,*records,extra=()):
            v[k]=round(float(n),8)
            b[k]=sorted({r['basis'] for r in records}|set(extra)|{'calculated'})
        gaps=[]
        if end:
            put('lead',(moment(end)-moment(begin)).total_seconds()/3600,start,final)
            if 'waiting_minutes' in final['data']:
                put('wait',final['data']['waiting_minutes'],final)
            attested=parts and final['data']['complete']
            def known(k):
                return attested and all(k in r['data'] for r in parts)
            if known('active'):
                for stage in STAGES:
                    put(stage,totals[item][stage],final,*parts)
                put('effort',sum(totals[item].values())/60,final,*parts)
            if known('interventions'):
                for kind in KINDS:
                    put(kind,sum(r['data']['interventions'][kind] for r in parts),final,*parts)
                put('interruptions',sum(v[k] for k in KINDS),final,*parts)
                put('autonomous',v['avoidable']==0,final,*parts)
            if known('ai_cents'):
                put('ai_cost',sum(r['data']['ai_cents'] for r in parts)/100,final,*parts)
            if not attested:
                gaps.append('Contribution coverage unconfirmed')
            if obs:
                od=obs['data']
                if 'effort' in v and 'rework_minutes' in od:
                    put('full_effort',v['effort']+od['rework_minutes']/60,final,obs,*parts)
                state=od.get('stability')
                if state:
                    put('unstable',state=='open',final,obs)
                    if state=='open':
                        gaps.append('Unresolved at follow-up cutoff')
                    else:
                        verified=moment(od.get('last_verified',end))
                        if state=='restored' and not moment(end)<verified<=moment(end)+timedelta(days=cfg['window_days']):
                            raise ValueError('Last verified repair must fall within follow-up')
                        put('stable_time',(verified-moment(begin)).total_seconds()/3600,start,final,obs)
                else:
                    gaps.append('Stability unassessed')
                for k,f in [('rework','rework_minutes'),('debt','debt_minutes'),('failure','failed')]:
                    if f in od:
                        put(k,od[f],obs)
                if 'defects' in od:
                    put('defects',od['defects']>0,obs)
                if ('effort' in v and 'ai_cost' in v and known('infrastructure_cents')
                        and 'blended_hourly_cents' in cfg and 'remediation_cents' in od and 'incident_cents' in od):
                    cents=(v['effort']*cfg['blended_hourly_cents']+od['remediation_cents']+
                           od['incident_cents']+sum(r['data']['infrastructure_cents'] for r in parts))
                    put('cost',cents/100+v['ai_cost'],final,obs,*parts,extra=['estimated'])
            else:
                due=(moment(end)+timedelta(days=cfg['window_days'])).strftime('%Y-%m-%dT%H:%M:%SZ')
                gaps.append('Follow-up due '+due)
            if evaluation:
                ed=evaluation['data']
                if 'human_decisions' in ed:
                    decisions=ed['human_decisions']
                    put('decisions',len(decisions),evaluation)
                    for outcome in DECISIONS:
                        put('decision_'+outcome,sum(d['outcome']==outcome for d in decisions),evaluation)
                    if decisions and all('unnecessary' in d for d in decisions):
                        put('unnecessary',sum(d['unnecessary'] for d in decisions),evaluation)
                if 'first_ready' in ed:
                    if not begin<=ed['first_ready']<=end:
                        raise ValueError('First candidate outside delivery interval')
                    put('ready',(moment(ed['first_ready'])-moment(begin)).total_seconds()/60,start,evaluation)
                if 'agent_review_seconds' in ed:
                    put('agent_review',ed['agent_review_seconds']/60,evaluation)
                if 'findings' in ed:
                    put('findings',ed['findings'],evaluation)
                if 'checks' in ed:
                    put('first_pass',ed['passed']==ed['checks'],evaluation)
                    put('checks_passed',100*ed['passed']/ed['checks'],evaluation)
            if audit:
                ad=audit['data']
                units=ad.get('candidates',[])
                if units:
                    if all('declared' in u for u in units):
                        present=all(u['declared']!='missing' for u in units)
                        put('tier_recorded',present,audit)
                        if present and all('required' in u for u in units):
                            differences=[TIERS.index(u['declared'])-TIERS.index(u['required']) for u in units]
                            put('tier_match',not any(differences),audit)
                            put('tier_over',max(differences)>0,audit)
                            put('tier_under',min(differences)<0,audit)
                        if present:
                            critical=[u for u in units if u['declared']=='T3']
                            if critical and all('critical_scope' in u for u in critical):
                                scopes=[u['critical_scope'] for u in critical]
                                extra=sum(scope['unrelated'] for scope in scopes)
                                total=sum(scope['purposes'] for scope in scopes)
                                put('critical_extra',extra,audit)
                                put('critical_share',100*extra/total,audit)
                    if all('grouping' in u for u in units):
                        put('grouping',all(u['grouping']=='coherent' for u in units),audit)
                    if all('traceable' in u for u in units):
                        put('traceable',all(u['traceable'] for u in units),audit)
                    for field in REVIEW_CHECKS:
                        results = {u.get(field) for u in units} - {'na'}
                        if results and None not in results:
                            put(field, results == {'pass'}, audit)
                if 'comprehension' in ad:
                    put('understanding',all(ad['comprehension'].values()),audit)
                if 'escaped_risk' in ad:
                    put('escaped',ad['escaped_risk'],audit)
                if 'architectural_exception' in ad:
                    put('exception',ad['architectural_exception'],audit)
                if ad.get('routing','unassessed')!='unassessed' and start['data']['tier']!='unclassified':
                    route=ad['routing']
                    for k,f in [('over','over'),('under','under'),('discovery','new-evidence')]:
                        put(k,route==f,audit)
                    put('misroute',route in ('over','under'),audit)
            else:
                gaps.append('No audit sample')
        else:
            gaps.append('Awaiting target validation')
        timeline=[{k:r[k] for k in ('at','kind','basis','ref')} for r in sorted(rows,key=lambda r:r['at'])]
        items.append(dict(start['data'],project=project,work=work,begin=begin,end=end,
                          n=len(parts),v=v,b=b,gaps=gaps,timeline=timeline,
                          candidates=audit['data'].get('candidates',[]) if audit else []))
    expected=cfg.get('expected')
    if expected and any(sum(i['cohort']==k for i in items)>expected[k] for k in expected):
        raise ValueError('Recorded starts exceed the declared eligible population. Reconcile the denominator.')
    return {'version':VERSION,'items':items,'metrics':METRICS,'orphans':orphans,'skipped':skipped,
            'expected':expected,'minimum':cfg['min_sample'],'window':cfg['window_days'],'currency':cfg['currency']}

def summary(data):
    out=[]
    for cohort in ('baseline','current'):
        rows=[i for i in data['items'] if i['cohort']==cohort and i['end']]
        group={}
        for k,name,unit,stat,sign,area,desc in METRICS:
            vals=sorted(i['v'][k] for i in rows if k in i['v'])
            n=len(vals)
            result=None
            if n:
                result=((vals[n//2]+vals[(n-1)//2])/2 if stat=='median'
                        else sum(vals)/n*(100 if stat=='rate' else 1))
            group[k]=(result,n,len(rows))
        out.append(group)
    return out
