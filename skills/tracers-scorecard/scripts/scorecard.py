"""Local scorecard CLI. No Git, network, telemetry or external packages."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import uuid
from pathlib import Path
from records import ROOT, VERSION, CONFIG, METRICS, build, check, parse, read, summary, validate


def write(path, content, exclusive=False):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile('w', encoding='utf8', dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(content)
            f.close()
            if exclusive:
                os.link(temp, path)
            else:
                os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def dump(obj):
    return json.dumps(obj, indent=2, sort_keys=True) + '\n'


def render(data, out, demo=False):
    values = dict(data, demo=demo)
    template = (ROOT/'assets/scorecard.html').read_text(encoding='utf8')
    encoded = json.dumps(values, sort_keys=True, separators=(',', ':'), allow_nan=False).replace('<',r'\u003c')
    lines = ['# TRACERS engineering scorecard' + (' · Synthetic example' if demo else ''),
             '',f"Method v{VERSION} · {data['currency']} · {data['window']}-day follow-up · Minimum sample {data['minimum']}",
             '', 'Counts show measured / validated. Rates use measured outcomes. A dagger marks a small sample.',
             'Missing evidence stays unavailable. Total cost includes estimated labour. Compare similar work and inspect safety alongside speed.',
             '',f"Pending groups without starts: {len(data['orphans'])}. Duplicate or superseded records: {data['skipped']}."]
    for cohort in ('baseline','current'):
        items = [i for i in data['items'] if i['cohort']==cohort]
        eligible = (data['expected'] or {}).get(cohort,'unknown')
        lines.append(f"\n**{cohort.title()}** · {len(items)} recorded / {eligible} eligible · {sum(not i['end'] for i in items)} open")
    pending=[(i['project']+'/'+i['work'],g.split()[-1]) for i in data['items']
             for g in i['gaps'] if g.startswith('Follow-up due')]
    if pending:
        lines.append('\n**Follow-up pending** · '+str(len(pending))+' outcomes. Earliest due '+min(t for _,t in pending)+'.')
    lines.extend(['','| Metric | Statistic | Baseline | Current |','|---|---|---:|---:|'])
    groups = summary(data)
    for k,name,unit,stat,*_ in METRICS:
        cells = []
        for group in groups:
            value,n,total = group[k]
            label = '—' if value is None else f'{value:.2f}' + ('†' if n<data['minimum'] else '')
            cells.append(f'{label} ({n}/{total})')
        lines.append('| '+' | '.join([name+' ('+(data['currency'] if unit=='money' else unit)+')',stat,*cells])+' |')
    lines.extend(['','Check unresolved share and coverage alongside time to stability. Each median uses its own measured sample.',
                  'Review practice counts a validated outcome once when all applicable candidates are assessed. All must pass for success. Unknown or wholly inapplicable outcomes are excluded.',
                  'Review overclassification and underclassification flag any candidate error in each direction. Both can occur in one outcome. Initial routing is separate.',
                  'T3 scope counts unrelated purposes per outcome and averages each outcome’s unrelated percentage. Only complete T3 samples qualify. Read both alongside escaped risk.',
                  'Human decisions count each person’s completed checkpoint once. Unnecessary referrals can overlap the five primary outcomes.'])
    write(out/'scorecard.html',template.replace('__DATA__',encoded))
    write(out/'summary.md','\n'.join(lines)+'\n')
    print(out/'scorecard.html',out/'summary.md',sep='\n')


def append(store, cfg, source):
    obj = parse(sys.stdin.read()) if source=='-' else read(source)
    batch = obj if isinstance(obj,list) else [obj]
    if not batch:
        raise ValueError('No records supplied')
    for event in batch:
        if not isinstance(event,dict):
            raise ValueError('Expected JSON objects')
        event.setdefault('version',VERSION)
        event.setdefault('id',str(uuid.uuid4()))
        validate(event)
    rows = load(store)
    build(rows+batch,cfg)
    ids = {r['id'] for r in rows}
    count = 0
    for r in batch:
        if r['id'] in ids:
            continue
        at = r['at']
        path = store/'records'/at[:4]/at[5:7]/(r['id']+'.json')
        write(path,dump(r),True)
        ids.add(r['id'])
        count += 1
        print('Added',r['id'])
    print(count,'new records')


def load(store):
    rows = []
    for file in sorted((store/'records').rglob('*.json')):
        r = read(file)
        validate(r)
        if file.stem!=r['id']:
            raise ValueError('Filename must match record ID in '+str(file))
        rows.append(r)
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,default=Path.cwd())
    sub = p.add_subparsers(dest='cmd',required=True)
    init = sub.add_parser('init')
    init.add_argument('mode',choices=['personal','shared','external','disabled'])
    init.add_argument('--directory',type=Path)
    init.add_argument('--config',type=Path,help='Initial settings for a new store')
    sub.add_parser('add').add_argument('input',help='Event, array of events, or - for stdin')
    for cmd in ('validate','pause','resume','status'):
        sub.add_parser(cmd)
    sub.add_parser('report').add_argument('--out-dir',type=Path)
    sub.add_parser('demo').add_argument('--out-dir',type=Path,required=True)
    a = p.parse_args()
    if a.cmd=='demo':
        return render(build(read(ROOT/'examples/records.json'),read(ROOT/'examples/config.json')),a.out_dir,True)
    project = a.project.resolve(strict=True)
    if not project.is_dir():
        raise ValueError('Select a project directory')
    private = Path.home()/'.tracers-scorecard'/hashlib.sha256(os.fsencode(project)).hexdigest()[:24]
    pref = private/'preference.json'
    if project in private.resolve().parents or private.resolve()==project:
        raise ValueError('Choose a project outside the private scorecard directory hierarchy')
    if a.cmd=='init':
        if a.mode=='disabled':
            write(pref,dump(dict(mode='disabled')))
            return print('Disabled. Existing records retained.')
        if (a.mode=='external') != bool(a.directory):
            raise ValueError('Supply --directory only for external mode')
        if a.directory and not a.directory.is_absolute():
            raise ValueError('External directory must be absolute')
        store = (a.directory or (project/'.tracers/scorecard' if a.mode=='shared' else private/'data')).resolve()
        if a.mode=='external' and (store==project or project in store.parents):
            raise ValueError('External store must be outside this project')
        if a.mode=='shared' and project not in store.parents:
            raise ValueError('Shared directory resolves outside project')
        path = store/'config.json'
        if path.exists() and a.config:
            raise ValueError('Existing configuration retained. Omit --config to use it.')
        if not path.exists():
            if not a.config:
                raise ValueError('New store requires --config with agreed currency and methodology')
            cfg = read(a.config)
            cfg['mode'] = a.mode
            check(cfg,CONFIG,'config')
            write(path,dump(cfg),True)
        cfg = read(path)
        check(cfg,CONFIG,'config')
        if cfg['mode']!=a.mode:
            raise ValueError('Storage preference and config disagree')
        write(pref,dump(dict(mode=a.mode,store=str(store),paused=False)))
    local = read(pref) if pref.exists() else {'mode':'unset'}
    if a.cmd in ('status','init'):
        print(dump(local))
        if a.cmd=='status' and local.get('store') and not local.get('paused'):
            from datetime import datetime, timezone
            store = Path(local['store'])
            data = build(load(store),read(store/'config.json'))
            now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            for item in data['items']:
                for gap in item['gaps']:
                    if gap.startswith('Follow-up due') and gap.split()[-1]<=now:
                        print('Outstanding',item['project'],item['work'],gap)
        if not pref.exists() and (project/'.tracers/scorecard/config.json').exists():
            print('Existing shared store available. Local opt-in required.')
        return
    if local['mode'] in ('unset','disabled'):
        raise ValueError('Tracking is '+local['mode'])
    if a.cmd in ('pause','resume'):
        local['paused'] = a.cmd=='pause'
        write(pref,dump(local))
        return print('Paused' if local['paused'] else 'Resumed')
    store = Path(local['store'])
    cfg = read(store/'config.json')
    check(cfg,CONFIG,'config')
    if cfg['mode']!=local['mode']:
        raise ValueError('Store mode changed')
    if a.cmd=='add':
        if local['paused']:
            raise ValueError('Tracking paused')
        return append(store,cfg,a.input)
    data = build(load(store),cfg)
    print(len(data['items']),'items,',len(data['orphans']),'without starts,',data['skipped'],'duplicate or superseded')
    if a.cmd=='report':
        render(data,a.out_dir or private/'reports'/local['mode'])


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,TypeError) as exc:
        sys.exit('Scorecard: '+str(exc))
