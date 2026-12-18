"""Rebuild the synthetic dataset and report. Does not configure a project."""
from datetime import datetime,timedelta
from random import Random
from uuid import uuid5,NAMESPACE_URL
from records import ROOT,VERSION,build,SCHEMA,CONFIG
from scorecard import write,dump,render


def generate():
    rows = []
    for c,cohort in enumerate(['baseline','current']):
        for j in range(64):
            rng = Random(700*j+c)
            index = j%8
            project = ['Billing','Orders'][index%2]
            work = 'EX-'+str(1000+c*100+j)
            begin = datetime(2026,5+3*c,4,8)+timedelta(days=7*(j//8)+index//2,hours=index%2)
            def add(kind,at,data,basis='observed'):
                ref = kind+'-'+work+'-'+data.get('slot','0')
                rows.append(dict(project=project,work=work,kind=kind,at=iso(at),basis=basis,
                                 data=data,ref=ref,version=VERSION,id=str(uuid5(NAMESPACE_URL,ref))))
            tier = [1,2,0,1,2,3,1,2][index]
            scale = tier+1
            add('start',begin,dict(team=['North','South'][(j//8+index)%2],cohort=cohort,
                    process=['TeamFlow','TRACERS'][c],process_version=['2.1','1.0.27'][c],
                    type=['feature','defect','maintenance','feature','defect','incident','maintenance','feature'][index],
                    complexity=['small','small','medium','large'][tier],tier='T'+str(tier),
                    harness=['Orbit','Relay'][int(j%3==0)],model=['Quartz','Slate'][int(j%5==0)],
                    ai='yes',review_policy=['PR','staged'][c],autonomy='assisted'))
            if j in [58,63] or (c and j==62):
                continue
            delay = rng.randint(30,120)+scale*130-c*scale*35
            end = begin+timedelta(minutes=delay)
            for p in range(2):
                stages = [('planning',rng.randint(4,9)*scale),('implementation',rng.randint(18,36)*scale-c*7*scale),
                          ('correction',rng.randint(0,6)*scale)] if p==0 else [('review',rng.randint(6,11)*scale-c*2*scale)]
                active = []
                tick = begin+timedelta(minutes=5 if not p else delay-12*scale)
                for stage,minutes in stages:
                    if minutes:
                        finish = tick+timedelta(minutes=minutes)
                        active.append(dict(stage=stage,start=iso(tick),end=iso(finish)))
                        tick = finish
                d = dict(slot='part'+str(p),actor='seat'+str(2*index+p),active=active,
                         interventions=dict(productive=int(p==0 and index>3),oversight=int(p and tier>0),
                           avoidable=int(p==0 and rng.random()<[.46,.19][c]),corrective=int(p and j%8==3)),
                         ai_cents=rng.randint(10,65)*scale*(1+c),infrastructure_cents=25*scale)
                if j%21==12 and p==0:
                    del d['active']
                add('contribution',tick,d,('self-reported' if j%13==7 else 'estimated' if j%17==5 else 'observed'))
            add('validated',end,dict(complete=j%26!=8,waiting_minutes=rng.randint(10,36)+scale*(24-c*12)))
            if j%8!=6:
                count=2 if tier==3 else int(tier>=2 or (tier==1 and j%5==0))
                categories=['approved','clarified','approved','technical','product','defect','approved']
                decisions=[dict(slot='review-'+str(i+1),outcome=categories[(j+i+c)%len(categories)],
                                unnecessary=tier==1 and j%2==1) for i in range(count)]
                add('evaluation',end,dict(human_decisions=decisions,first_ready=iso(begin+timedelta(minutes=delay-13*scale)),
                    agent_review_seconds=60*scale+5*(j%7),findings=int(j%4==2),
                    checks=10,passed=10-int(j%(4+c)==0)))
            if j%10!=3:
                fail = (j+2)%(17+6*c)==0
                issue = j%(12+3*c)==1
                needs_repair=fail or issue or j%5==0
                state='clear' if not needs_repair else ('open' if j%15==0 else 'restored')
                repair={'last_verified':iso(end+timedelta(hours=3+12*(j%11)))} if state=='restored' else {}
                add('followup',end+timedelta(days=14),dict(failed=fail,defects=int(issue),
                    stability=state,**repair,rework_minutes=10*needs_repair+40*issue+70*fail,debt_minutes=rng.randint(3,12)*scale,
                    incident_cents=9000*fail,remediation_cents=1000*needs_repair+4000*issue+7000*fail))
            if j%6!=4:
                under = tier<=1 and j%(19-14*c)==0
                route = 'under' if under else ('over' if tier>1 and j%17==1 else 'new-evidence' if j%13==3 else 'correct')
                audit = dict(routing=route,escaped_risk=under and j%2==0,architectural_exception=j%14==2)
                actual = 'T'+str(tier)
                expected = 'T'+str(tier+1 if under else tier-1 if route=='over' else tier)
                audit['candidates']=[dict(slot='patch1',declared='missing' if j%11==4 else actual,
                    required=expected,grouping='mixed' if j%9==2 else 'coherent',traceable=j%7!=1)]
                # Illustrative audit judgements. Preserve the original delivery sample.
                patch = audit['candidates'][0]
                multiple = tier >= 2 and j % 3 != 0
                live = expected in ('T2','T3')
                def result(ok):
                    return 'pass' if ok else 'fail'
                patch.update(planned=result(j % (5+c) != 1) if multiple else 'na',
                             sequenced=result(j % (4+3*c) != 1) if multiple else 'na',
                             scope_match=result(j % 13 != 0),
                             presentation=result(j % (6+c) != 3) if live else 'na',
                             decision_clear=result(j % (5+2*c) != 2) if live else 'na',
                             exercised=result(j % (7+c) != 1) if tier else 'na')
                if multiple and patch['grouping']=='coherent':
                    audit['candidates'].append(dict(slot='patch2',declared=actual,required=expected,
                        grouping='coherent',traceable=True,planned='pass',sequenced='pass',
                        scope_match='pass',presentation='pass' if live else 'na',
                        decision_clear='pass' if live else 'na',exercised='pass'))
                # Sample the review scope independently of the initial ticket label.
                if tier==3 and patch['declared']=='T3':
                    extra = int(patch['grouping']=='mixed' or j%16==5 and not c)
                    patch['critical_scope']=dict(purposes=1+extra,unrelated=extra)
                    if extra:
                        patch.update(grouping='mixed',scope_match='fail')
                    for unit in audit['candidates'][1:]:
                        unit['critical_scope']=dict(purposes=1,unrelated=0)
                if j==13 and len(audit['candidates'])>1:
                    # A lower-risk prerequisite was included in the critical review process.
                    audit['candidates'][1]['required']='T2'
                if j%10==3:
                    del patch['exercised']
                if j%4!=0:
                    audit['comprehension'] = dict(explain=j%19!=0,maintain=True,recover=j%(5+3*c)!=1)
                add('audit',end+timedelta(days=3),audit)
    return rows


def iso(t):
    return t.strftime('%Y-%m-%dT%H:%M:%SZ')


if __name__=='__main__':
    out = ROOT/'examples'
    cfg = dict(version=VERSION,mode='personal',currency='USD',min_sample=10,window_days=14)
    write(ROOT/'assets/config.example.json',dump(cfg))
    write(ROOT/'references/record.schema.json',dump(SCHEMA))
    write(ROOT/'references/config.schema.json',dump(CONFIG))
    cfg.update(expected={'baseline':68,'current':70},blended_hourly_cents=6000)
    rows = generate()
    write(out/'config.json',dump(cfg))
    write(out/'records.json',dump(rows))
    render(build(rows,cfg),out,True)
