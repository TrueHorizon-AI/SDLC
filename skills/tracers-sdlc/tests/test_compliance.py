"""Disposable Git repositories only. No hooks or external services required."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import compliance as checker


def save(name, value):
    Path(name).write_text(json.dumps(value))


def entry(key, tier='T0', batch=None):
    return dict(id=key, items=[key], tier=tier, reason='Fixture', batch=batch or key,
                after=[], override=False)


class Plan(unittest.TestCase):
    def test_batch_boundaries(self):
        a, b = entry('a'), entry('b', batch='a')
        checker.validate([a, b])
        for changes in [dict(override=True), dict(tier='T1'), dict(items=['a']), dict(after=['c'])]:
            with self.assertRaises(ValueError):
                checker.validate([a, dict(b, **changes)])
        for tier in ('T2', 'T3'):
            with self.assertRaises(ValueError):
                checker.validate([dict(a, tier=tier), dict(b, tier=tier)])
        with self.assertRaises(ValueError):
            checker.validate([a, entry('c'), b])

    def test_policy(self):
        a, b = entry('a'), entry('b')
        policy = dict(a=dict(floor='T0', paths=['a']), b=dict(floor='T1', paths=['b'], needs=['a'], live=True))
        right = dict(b, tier='T1', after=['a'], override=True)
        checker.validate([a, right], policy)
        for change in [dict(tier='T0'), dict(after=[]), dict(override=False)]:
            with self.assertRaises(ValueError):
                checker.validate([a, dict(right, **change)], policy)
        with self.assertRaises(ValueError):
            checker.validate([a], policy)
        with self.assertRaises(ValueError):
            checker.validate([dict(a, items=['a', 'b'], tier='T1', override=True)], policy)

    def test_duplicate_field(self):
        with self.assertRaises(ValueError):
            checker.unique([('id', 'a'), ('id', 'b')])


class GitChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        checker.git('init', '-q')
        checker.git('config', 'user.name', 'Fixture')
        checker.git('config', 'user.email', 'test@example.invalid')
        checker.git('config', 'core.hooksPath', os.devnull)
        checker.git('config', 'commit.gpgsign', 'false')
        self.args = SimpleNamespace(plan='plan', policy='policy', id='a', history=None, commit=None,
                                    receipt='receipt', evidence='evidence', design=None,
                                    run=[sys.executable, '-c', 'from pathlib import Path; '
                                         'assert Path("x").read_text()=="staged" and not Path("extra").exists()'])
        self.plan = [entry('a')]
        self.policy = dict(a=dict(floor='T0', paths=['x']))
        Path('x').write_text('staged')
        checker.git('add', 'x')
        Path('extra').touch()

    def run_mode(self, mode):
        self.args.mode = mode
        save('plan', self.plan)
        save('policy', self.policy)
        return checker.evaluate(self.args)

    def verify(self):
        receipt = self.run_mode('verify')
        save('receipt', receipt)
        self.record = dict(author='dev', receipt=checker.digest(receipt))
        save('evidence', self.record)
        return receipt

    def test_staged_only_and_stale_tree(self):
        Path('x').write_text('unstaged')
        self.assertEqual(self.verify()['base'], 'EMPTY')
        self.run_mode('gate')
        checker.git('add', 'x')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.run_mode('gate')

    def test_wrong_scope(self):
        checker.git('add', 'extra')
        with self.assertRaisesRegex(ValueError, 'scope'):
            self.verify()

    def test_failed_command(self):
        self.args.run = [sys.executable, '-c', 'raise SystemExit(3)']
        with self.assertRaises(subprocess.CalledProcessError):
            self.verify()

    def test_stale_policy_plan_and_base(self):
        self.verify()
        self.policy['a']['paths'].append('y')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.run_mode('gate')
        self.verify()
        self.plan[0]['reason'] = 'new scope'
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.run_mode('gate')
        self.verify()
        checker.git('commit', '--only', '--allow-empty', '-qm', 'new base')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            self.run_mode('gate')

    def test_t1_independent_and_override(self):
        self.plan[0].update(tier='T1', override=True)
        self.verify()
        for identity in [None, 'dev']:
            save('evidence', dict(self.record, independent_pass=identity))
            with self.assertRaisesRegex(ValueError, 'independent'):
                self.run_mode('review')
        self.record.update(independent_pass='agent')
        save('evidence', self.record)
        self.run_mode('review')
        with self.assertRaisesRegex(ValueError, 'owner'):
            self.run_mode('gate')
        save('evidence', dict(self.record, owner='lead', qualified_approvals=['lead']))
        self.run_mode('gate')

    def test_t2_owner_and_receipt(self):
        self.plan[0].update(tier='T2')
        self.verify()
        self.record.update(independent_pass='agent', owner='lead', qualified_approvals=['other'])
        save('evidence', self.record)
        with self.assertRaisesRegex(ValueError, 'owner'):
            self.run_mode('gate')
        save('evidence', dict(self.record, qualified_approvals=['lead']))
        self.run_mode('gate')
        save('evidence', dict(self.record, receipt='other'))
        with self.assertRaisesRegex(ValueError, 'receipt'):
            self.run_mode('review')

    def test_t3_approval_boundary(self):
        self.plan[0].update(tier='T3')
        with self.assertRaisesRegex(ValueError, 'design'):
            self.verify()
        self.args.design = 'design'
        save('design', dict(id='a', binding=self.run_mode('plan')['binding'], owner='lead',
                            approved=True, ref='design-1'))
        self.run_mode('design')
        self.verify()
        self.record.update(independent_pass='agent', risk_owner='lead', critical_checks_pass=True)
        save('evidence', self.record)
        with self.assertRaisesRegex(ValueError, 'threat'):
            self.run_mode('review')
        self.record.update(threat_pass=True)
        save('evidence', self.record)
        self.run_mode('review')
        # Design approval, risk ownership and an independent verdict do not approve code.
        with self.assertRaisesRegex(ValueError, 'owner'):
            self.run_mode('gate')
        save('evidence', dict(self.record, qualified_approvals=['lead','other']))
        with self.assertRaisesRegex(ValueError, 'owner'):
            self.run_mode('gate')
        self.record.update(owner='lead')
        for ids in [[], ['other'], ['lead','lead'], ['lead','agent'], ['dev','lead']]:
            save('evidence', dict(self.record, qualified_approvals=ids))
            with self.assertRaises(ValueError):
                self.run_mode('gate')
        for ids in [['lead'], ['lead','other']]:
            save('evidence', dict(self.record, qualified_approvals=ids))
            self.run_mode('gate')
        # The operator can also be distinct from the technical design owner.
        save('evidence', dict(self.record, owner='operator', qualified_approvals=['operator']))
        self.run_mode('gate')
        for field, missing in [('critical_checks_pass',False), ('risk_owner',None),
                               ('independent_pass',None), ('threat_pass',False)]:
            save('evidence', dict(self.record, qualified_approvals=['lead'], **{field:missing}))
            with self.assertRaises(ValueError):
                self.run_mode('gate')

    def test_history_and_post_commit(self):
        self.plan.append(dict(entry('b'), after=['a']))
        self.policy['b'] = dict(floor='T0', paths=['y'])
        self.verify()
        checker.git('commit', '-qm', '[T0] Test')
        self.args.commit = checker.head()
        matched = self.run_mode('gate')
        self.args.commit = None
        self.args.id = 'b'
        Path('y').touch()
        checker.git('add', 'y')
        with self.assertRaisesRegex(ValueError, 'history'):
            self.verify()
        save('history', [matched])
        self.args.history = 'history'
        self.verify()
        checker.git('commit', '-qm', '[T1] Wrong tier')
        self.args.commit = checker.head()
        with self.assertRaisesRegex(ValueError, 'tier'):
            self.run_mode('gate')


if __name__ == '__main__':
    unittest.main()
