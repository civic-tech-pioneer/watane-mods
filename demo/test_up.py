"""Unit tests of demo/up.py's kept-home steps, with the preview's page calls mocked (no app, no Mac):
python3 -m unittest discover -s demo -p 'test_*.py'"""
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault('WATANE_DEMO', tempfile.mkdtemp(prefix='watane-demo-test-'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import up  # noqa: E402

LOCALS = ['attitudes', 'deliberation', 'ranking', 'rating', 'triage']
ITEMS = ['s1', 's2']
DIMS = ['d1', 'd2']


class FakeHost:
    """attitudes and triage as the preview's /call answers them; `refuse` names calls answered
    with not_granted, `pairs` how many pairs the comparer has before no-pair, `held` the pairs another
    run holds. A call triage's WIT does not have, or one without its arguments, fails the test."""

    def __init__(self, refuse=(), pairs=2, access=(), roles=(), held=()):
        self.refuse, self.pairs, self.access, self.roles = set(refuse), pairs, list(access), list(roles)
        self.held = list(held)
        self.calls = []

    def call(self, preview, local, fn, args):
        self.calls.append((fn, dict(args)))
        if fn in self.refuse:
            return {'err': 'not_granted'}
        if fn == 'api.open-board':
            return {'ok': 'board-1'}
        if fn == 'api.get':
            return {'ok': {'dimensions': [{'id': d, 'name': d} for d in DIMS] + [{'id': 'h', 'name': 'holds up'}],
                           'items': [{'subject': s, 'gone': False} for s in ITEMS]}}
        if fn == 'api.run-rater':
            return {'ok': 'id'}
        if fn == 'api.run-comparer':
            for pair in self.held:
                if pair not in args['skip']:
                    return {'err': f'claim-held:{pair}'}
            if self.pairs == 0:
                return {'err': 'no-pair'}
            self.pairs -= 1
            return {'ok': f'pair-{self.pairs}'}
        if fn == 'api.test-top':
            return {'ok': None}
        if fn == 'owner.access':
            return {'ok': self.access}
        if fn == 'api.roles':
            return {'ok': self.roles}
        if fn in ('owner.approve', 'owner.enable-role'):
            return {'ok': None}
        raise AssertionError(f'unexpected call {fn}')

    def role_calls(self):
        return [fn for fn, _ in self.calls if fn in ('api.run-rater', 'api.run-comparer')]


def board(host, done, agents):
    with mock.patch.object(up.Preview, 'call', lambda self, local, fn, args: host.call(self, local, fn, args)), \
            mock.patch.object(up, 'log'):
        return up.setup_board({}, done, agents, lambda: None)


class Board(unittest.TestCase):
    def test_f1_1_refused_rater_is_reported_and_retried(self):
        done = {'locals': LOCALS}
        failures = board(FakeHost(refuse={'api.run-rater'}), done, agents=True)
        self.assertEqual(len(failures), len(ITEMS) * len(DIMS))
        self.assertIn('not_granted', failures[0])
        self.assertNotIn('board-agents', done)
        self.assertNotIn('board-tested', done)  # the board is not done
        host = FakeHost()
        self.assertEqual(board(host, done, agents=True), [])
        self.assertEqual(host.role_calls().count('api.run-rater'), len(ITEMS) * len(DIMS))
        self.assertTrue(done['board-agents'])
        self.assertEqual(done['board-tested'], 'agents')

    def test_f1_1_rated_items_are_not_rated_again(self):
        done = {'locals': LOCALS}
        board(FakeHost(refuse={'api.run-comparer'}), done, agents=True)
        self.assertEqual(len(done['board-rated']), len(ITEMS) * len(DIMS))
        self.assertNotIn('board-agents', done)
        host = FakeHost()
        self.assertEqual(board(host, done, agents=True), [])
        self.assertNotIn('api.run-rater', host.role_calls())
        self.assertIn('api.run-comparer', host.role_calls())

    def test_held_pairs_are_passed_over(self):
        done, host = {'locals': LOCALS}, FakeHost(pairs=2, held=['pair:a:b', 'pair:b:c'])
        self.assertEqual(board(host, done, agents=True), [])
        skips = [args['skip'] for fn, args in host.calls if fn == 'api.run-comparer']
        self.assertEqual(skips[-1], ['pair:a:b', 'pair:b:c'])
        self.assertEqual(len(skips), 5)  # two held, two compared, no pair left
        self.assertTrue(done['board-agents'])

    def test_f1_1_failed_test_top_is_reported_and_retried(self):
        done = {'locals': LOCALS}
        failures = board(FakeHost(refuse={'api.test-top'}), done, agents=True)
        self.assertEqual(len(failures), 1)
        self.assertIn('test-top', failures[0])
        self.assertNotIn('board-tested', done)
        host = FakeHost()
        self.assertEqual(board(host, done, agents=True), [])
        self.assertEqual(done['board-tested'], 'agents')
        self.assertEqual(host.role_calls(), [])  # the agent work stays done

    def test_f1_2_board_without_claude_is_rated_by_a_later_run_with_it(self):
        done = {'locals': LOCALS}
        first = FakeHost()
        self.assertEqual(board(first, done, agents=False), [])
        self.assertEqual(first.role_calls(), [])
        self.assertNotIn('board-agents', done)
        self.assertEqual(done['board-tested'], 'plain')
        later = FakeHost()
        self.assertEqual(board(later, done, agents=True), [])
        self.assertIn('api.run-rater', later.role_calls())
        self.assertIn('api.run-comparer', later.role_calls())
        self.assertNotIn('api.open-board', [fn for fn, _ in later.calls])  # the same board
        self.assertEqual(done['board-tested'], 'agents')  # tested again, now in the agents' order
        again = FakeHost()
        board(again, done, agents=True)
        self.assertEqual(again.calls, [])


class Judge(unittest.TestCase):
    def steps(self, keys, routes):
        answers = {('vault', 'manage.list'): {'ok': keys}, ('gateway', 'routes.list'): {'ok': routes}}
        with mock.patch.object(up.Preview, 'call', lambda self, local, fn, args: answers[local, fn]):
            return up.judge_steps({})

    def test_a_fresh_home_needs_the_key_and_the_route(self):
        steps = self.steps([], [])
        self.assertEqual([step.split(' >')[0] for step in steps], ['Vault', 'Gateway'])
        self.assertIn('Bearer {jev.key}', steps[1])

    def test_a_missing_reference_or_another_route_does_not_count(self):
        steps = self.steps([{'key': 'jev.key', 'source': 'missing'}],
                           [{'host': 'api.example.com', 'header': 'Authorization', 'value': 'Bearer {jev.key}'}])
        self.assertEqual(len(steps), 2)

    def test_a_vault_that_cannot_list_its_keys_is_a_step_not_a_crash(self):
        def call(self, local, fn, args):
            if local == 'vault':
                raise up.urllib.error.HTTPError('http://vault', 422, 'Unprocessable Entity', None,
                                                io.BytesIO(b'{"error":{"code":"not_granted"}}'))
            return {'ok': []}
        with mock.patch.object(up.Preview, 'call', call):
            steps = up.judge_steps({})
        self.assertIn('environment access', steps[0])
        self.assertEqual(len(steps), 3)

    def test_key_and_route_are_enough(self):
        self.assertEqual(self.steps([{'key': 'jev.key', 'source': 'typed'}],
                                    [{'host': 'api.typesafe.ai', 'header': 'authorization', 'value': 'Bearer {jev.key}'}]), [])


class Grants(unittest.TestCase):
    def test_f1_4_grant_retry_approves_only_this_demos_mods(self):
        def grant(identity):
            return {'identity': identity, 'declared-reads': ['k'], 'declared-writes': []}
        host = FakeHost(access=[grant('local/deliberation'), grant('local/hostile')],
                        roles=[{'identity': 'local/deliberation', 'name': 'proposer'},
                               {'identity': 'local/hostile', 'name': 'spy'}])
        with mock.patch.object(up.Preview, 'call', lambda self, local, fn, args: host.call(self, local, fn, args)):
            up.Preview('triage', {}, LOCALS).approve_declared('default')
        touched = [args['identity'] for fn, args in host.calls if fn in ('owner.approve', 'owner.enable-role')]
        self.assertEqual(touched, ['local/deliberation', 'local/deliberation'])


def git(*args, cwd=None):
    return subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Refs(unittest.TestCase):
    def test_f1_3_a_named_branch_is_fetched_in_a_main_only_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            origin = tmp / 'origin'
            git('init', '-q', '-b', 'main', str(origin))
            for name in ('user.email', 'user.name'):
                git('config', name, 'demo-test', cwd=origin)
            git('commit', '-q', '--allow-empty', '-m', 'main', cwd=origin)
            git('checkout', '-q', '-b', 'fix/claude-idle-events', cwd=origin)
            git('commit', '-q', '--allow-empty', '-m', 'fix', cwd=origin)
            branch = git('rev-parse', 'HEAD', cwd=origin)
            git('checkout', '-q', 'main', cwd=origin)
            mine = tmp / 'watane'
            git('clone', '-q', '--single-branch', '-b', 'main', str(origin), str(mine))  # fetches only main
            with mock.patch.object(up, 'WATANE_REPO', mine), mock.patch.object(up, 'log'):
                sha = up.worktree('watane', 'origin/fix/claude-idle-events', tmp / 'work')
            self.assertEqual(sha, branch)
            self.assertEqual(git('rev-parse', 'HEAD', cwd=tmp / 'work'), branch)


if __name__ == '__main__':
    unittest.main()
