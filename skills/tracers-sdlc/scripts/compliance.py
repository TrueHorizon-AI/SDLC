"""TRACERS Git evidence checks. See references/compliance.md for the trust boundary."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'Duplicate JSON field')
    return result


def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8'), object_pairs_hook=unique)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def label(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', value)


def labels(values):
    return isinstance(values, list) and all(map(label, values)) and len(values) == len(set(values))


TIERS = ('T0', 'T1', 'T2', 'T3')


def validate(plan, policy=None):
    """Structural checks alone cannot establish completeness or the right tier."""
    require(isinstance(plan, list) and plan, 'Expected a nonempty ordered plan')
    commits, items, batches = {}, {}, {}
    errors = []
    for c in plan:
        require(isinstance(c, dict) and set(c) == set('id items tier batch after override reason'.split()),
                'Expected id, items, tier, batch, after, override and reason')
        cid = c['id']
        require(label(cid) and label(c['batch']) and cid not in commits, 'Invalid ID or duplicate candidate')
        require(c['tier'] in TIERS and type(c['override']) is bool and
                isinstance(c['reason'], str) and c['reason'].strip(), f'{cid} needs a tier, override flag and rationale')
        require(labels(c['after']) and labels(c['items']) and c['items'], f'{cid} invalid item or dependency list')
        if not set(c['after']) <= commits.keys():
            errors.append(f'{cid} has missing or later prerequisites')
        for item in c['items']:
            if item in items:
                errors.append(f'{item} appears in multiple commits')
            items[item] = c
        batch = batches.setdefault(c['batch'], [])
        if batch and batch[-1] is not plan[len(commits)-1]:
            errors.append(f"{c['batch']} reopens a closed batch")
        batch.append(c)
        commits[cid] = c
    for key, batch in batches.items():
        if len(batch) > 1 and (len({c['tier'] for c in batch}) > 1 or
                               any(c['tier'] >= 'T2' or c['override'] for c in batch)):
            errors.append(f'{key} mixes tiers or bundles mandatory reviews')
    if policy is not None:
        require(isinstance(policy, dict) and policy, 'Expected a protected work inventory')
        if set(items) != set(policy):
            errors.append('Inventory mismatch ' + ', '.join(sorted(set(items) ^ set(policy))))
        for item, rule in policy.items():
            require(label(item) and isinstance(rule, dict) and
                    set(rule) <= {'floor', 'paths', 'needs', 'live', 'unit', 'group'} and
                    rule.get('floor') in TIERS and type(rule.get('live', False)) is bool and
                    labels(rule.get('needs', [])) and set(rule.get('needs', [])) <= policy.keys() and
                    label(rule.get('unit', item)) and label(rule.get('group', item)), f'Invalid policy for {item}')
            paths = rule.get('paths')
            require(isinstance(paths, list) and paths and all(isinstance(p, str) and p and
                    not p.startswith('/') and '..' not in p.split('/') for p in paths), f'{item} needs scoped paths')
            if item not in items:
                continue
            c = items[item]
            if c['tier'] < rule['floor']:
                errors.append(f"{item} below {rule['floor']} minimum")
            if rule.get('live') and not c['override']:
                errors.append(f'{item} missing mandatory override')
            for dep in rule.get('needs', []):
                if dep not in items or items[dep]['id'] not in c['after']:
                    errors.append(f'{item} missing dependency on {dep}')
        if set(items) == set(policy):
            for c in plan:
                if len({policy[i].get('unit', i) for i in c['items']}) > 1:
                    errors.append(c['id'] + ' combines independent scopes')
            for name, batch in batches.items():
                if len(batch) > 1 and len({policy[i].get('group', i) for c in batch for i in c['items']}) > 1:
                    errors.append(name + ' combines unrelated work')
    require(not errors, ' | '.join(errors))
    return commits


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args])


def head():
    result = subprocess.run(['git', 'rev-parse', '--verify', '--quiet', 'HEAD'], capture_output=True)
    if result.returncode == 1:
        git('symbolic-ref', 'HEAD')
        return 'EMPTY'
    result.check_returncode()
    return result.stdout.decode().strip()


def revision(commit=None):
    if commit:
        require(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}', commit), 'Use full commit ID')
        oid, *parents = git('rev-list', '--parents', '-1', commit).decode().split()
        require(oid == commit and len(parents) <= 1, 'Expected a single-parent or root commit')
        return (parents or ['EMPTY'])[0], git('rev-parse', commit+'^{tree}').decode().strip()
    return head(), git('write-tree').decode().strip()


def paths(base, tree):
    if base == 'EMPTY':
        raw = git('ls-tree', '-r', '-z', '--name-only', tree)
    else:
        raw = git('diff-tree', '--no-commit-id', '--no-renames', '--name-only', '-r', '-z', base, tree)
    return sorted(x.decode() for x in raw.split(b'\0') if x)


def run_snapshot(tree, command):
    """Export raw Git blobs. No untracked inputs, archive attributes, links or filters."""
    require(command and all(isinstance(x, str) for x in command), 'Missing trusted verification command')
    with tempfile.TemporaryDirectory() as tmp:
        for row in git('ls-tree', '-rz', tree).split(b'\0'):
            if not row:
                continue
            meta, name = row.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Use manual verification for links or submodules')
            path = Path(tmp) / name.decode()
            require(path.resolve().is_relative_to(Path(tmp).resolve()) and not path.exists(), 'Unsafe or colliding path')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git('cat-file', 'blob', oid))
            path.chmod(int(mode, 8) & 0o777)
        env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_') and k != 'PWD'}
        subprocess.run(command, cwd=tmp, env=env, stdout=sys.stderr, check=True, timeout=900)

def decisions(candidate, receipt, evidence, final):
    """Identity and verdicts must come from an independently authenticated source."""
    require(evidence.get('receipt') == digest(receipt), 'Evidence for another receipt')
    author = evidence.get('author')
    require(label(author), 'Missing author')
    tier = candidate['tier']
    if tier >= 'T1':
        reviewer = evidence.get('independent_pass')
        require(label(reviewer) and reviewer != author, 'Missing independent passing verdict')
    if tier == 'T3':
        require(receipt['design']['owner'] != author and
                label(evidence.get('risk_owner')) and evidence.get('threat_pass') is True and
                evidence.get('critical_checks_pass') is True, 'T3 design, risk, threat or critical evidence missing')
    if not final:
        return
    humans = evidence.get('qualified_approvals', [])
    require(labels(humans) and author not in humans and evidence.get('independent_pass') not in humans,
            'Approvals must be distinct from author and agent')
    if tier == 'T3':
        require(len(humans) >= 2 and evidence.get('outside_approver') in humans,
                'T3 needs two qualified approvers including an outside reviewer')
    if tier == 'T2' or candidate['override']:
        require(evidence.get('owner') in humans, 'Required owner approval missing')


def evaluate(args):
    plan = read(args.plan)
    policy = read(args.policy) if args.policy else None
    commits = validate(plan, policy)
    binding = digest([plan, policy])
    if args.mode == 'plan':
        return dict(status='inventory checked' if policy else 'structure only', binding=binding)
    require(policy is not None and args.id in commits, 'Supply --policy and a planned --id')
    require(not args.commit or args.mode == 'gate', 'Use --commit only with gate')
    candidate = commits[args.id]
    if args.mode == 'design' or candidate['tier'] == 'T3':
        require(candidate['tier'] == 'T3' and args.design, 'T3 requires a protected design decision')
        design = read(args.design)
        require(design.get('binding') == binding and design.get('id') == args.id and
                design.get('approved') is True and label(design.get('owner')) and label(design.get('ref')),
                'Missing or stale technical owner design approval')
    else:
        design = None
    if args.mode == 'design':
        return dict(status='design decision matched', id=args.id, binding=binding)
    require(git('rev-parse','--is-shallow-repository').strip() == b'false', 'Full history required')
    require(not git('rev-parse', '--show-prefix').strip(), 'Run from the repository root')
    if not args.commit:
        require(not Path(git('rev-parse','--git-path','MERGE_HEAD').decode().strip()).exists(),
                'Merge candidates require manual review')
    base, tree = revision(args.commit)
    prior = plan[:plan.index(candidate)]
    history = read(args.history) if args.history else []
    require(isinstance(history, list) and len(history) == len(prior), 'Expected verified history for preceding candidates')
    previous = None
    for c, row in zip(prior, history):
        oid = row['commit']
        require(row['binding'] == binding and row['id'] == c['id'] and row['status'] == 'commit matched'
                and isinstance(oid, str) and re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', oid),
                'Missing or stale prior gate')
        parent, actual = revision(oid)
        require((parent, actual) == (row['base'], row['tree']), 'Prior commit mismatch')
        if previous:
            require(previous != oid, 'Repeated prior commit')
            git('merge-base', '--is-ancestor', previous, oid)
        previous = oid
    if previous:
        require(base != 'EMPTY', 'Prior commits absent')
        git('merge-base', '--is-ancestor', previous, base)
    changed = paths(base, tree)
    scopes = [set(policy[item]['paths']) for item in candidate['items']]
    require(changed and set(changed) <= set.union(*scopes) and all(s.intersection(changed) for s in scopes),
            'Empty, missing or out-of-scope change')
    facts = dict(binding=binding, id=args.id, tier=candidate['tier'], design=design, base=base, tree=tree, paths=changed)
    if args.mode == 'verify':
        require(args.run, 'Supply --run followed by the trusted runner command')
        run_snapshot(tree, args.run)
        require(revision() == (base, tree), 'Git changed during verification')
        require(binding == digest([read(args.plan), read(args.policy)]), 'Plan or policy changed during checks')
        return dict(facts, status='verified', command=args.run)
    require(args.receipt and args.evidence, 'Supply trusted --receipt and --evidence')
    receipt = read(args.receipt)
    require(receipt.get('status') == 'verified' and receipt.get('command') and
            all(receipt.get(k) == v for k, v in facts.items()), 'Stale or invalid verification receipt')
    evidence = read(args.evidence)
    decisions(candidate, receipt, evidence, args.mode == 'gate')
    require(revision(args.commit) == (base, tree), 'Git changed during gate')
    if args.commit:
        msg = git('log', '-1', '--format=%B', args.commit).decode()
        subject = msg.split('\n', 1)[0]
        trailers = git('log', '-1', '--format=%(trailers:key=TRACERS-Tier,valueonly)', args.commit).decode().split()
        prefix = re.match(r'^\[(T[0-3])\]', subject)
        tags = ([prefix[1]] if prefix else []) + trailers
        require((tags and set(tags) == {candidate['tier']}) or
                (not tags and evidence.get('linked_commit') == args.commit),
                'Commit tier absent or conflicting')
        return dict(facts, status='commit matched', commit=args.commit)
    return dict(facts, status='ready for decision' if args.mode == 'review' else 'pre-commit evidence matched')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['plan', 'design', 'verify', 'review', 'gate'])
    parser.add_argument('plan')
    for option in ('policy', 'id', 'design', 'history', 'receipt', 'evidence', 'commit'):
        parser.add_argument('--'+option)
    parser.add_argument('--run', nargs=argparse.REMAINDER)
    try:
        result = evaluate(parser.parse_args())
        if result['status'] == 'verified':
            print('Receipt SHA-256 '+digest(result), file=sys.stderr)
        print(json.dumps(result, sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as err:
        print(json.dumps(dict(status='blocked', reason=str(err))), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
