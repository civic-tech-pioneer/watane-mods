#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""One command for the integrated demo: the watane app from main, with every mod set up to do its job.

    demo/up.py            start the demo app. The first run sets everything up once, in a home that
                          later runs keep: it installs every mod of the collection with its providers,
                          loads each page's one-click demo with its recorded answers, and readies the
                          real agents (your Claude Code, the role profiles, attitudes' access to
                          them), approves deliberation's live demo, and rates, ranks and tests
                          triage's demo board with agent roles. Later runs only start the app (or
                          drive the one already running, without a restart), reinstall what changed
                          upstream, repair what went stale (a Claude Code update), and finish
                          what an earlier run left undone (agent work skipped without Claude Code,
                          a refused role call): such a step is reported and exits non-zero. Leaves
                          the app open.
    demo/up.py --fresh    throw the kept home away and set up again
    demo/up.py --stop     quit the app
    demo/up.py --check    a fresh setup, then quit; exits non-zero on any failure (CI, which has no
                          Claude Code: the agent setup is skipped when `claude` is not found)

One step is yours, once: the judge (Jev) that deliberation and triage use needs your key in the vault
and a route for it in the gateway. The script says which is missing and what to type where; the kept
home keeps both.

The app is a driver build (watane's test driver, never a release build): the script answers its
consent questions with Approve, as the person would, in this demo home only. Everything lives in
$WATANE_DEMO (default ~/.cache/watane-demo): detached worktrees of each repo, the build, and the
app's home. Your own checkouts are only fetched, never changed. DEMO_REFS="repo=ref ..." builds a
repo at another ref (a branch under review, say); `watane=<branch>` does so for the app itself.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

COLLECTION = Path(__file__).resolve().parent.parent  # the watane-mods checkout
WATANE_REPO = Path(os.environ.get('WATANE_REPO', COLLECTION.parent / 'watane'))
WORK = Path(os.environ.get('WATANE_DEMO', Path.home() / '.cache/watane-demo'))
GITHUB = 'https://github.com/civic-tech-pioneer/'

# Repo -> ref. None is the default branch's head.
REPOS = {name: None for name in (
    'attitudes', 'rating', 'ranking', 'deliberation', 'triage', 'blog-based', 'vault', 'gateway', 'system-one',
    'agentic-harness')}  # vault and gateway: system-one's providers (system-one imports mods:gateway)
for pair in os.environ.get('DEMO_REFS', '').split():
    repo, _, ref = pair.partition('=')
    REPOS[repo] = f'origin/{ref}' if ref and not re.fullmatch(r'[0-9a-f]{40}', ref) else ref
# watane itself: main, or the branch DEMO_REFS names (a fix the demo needs before it merges).
WATANE_REF = REPOS.pop('watane', None) or 'origin/main'
# Each mod's local providers come from the `import mods:<name>` lines of its wit/world.wit
# (providers()), so a mod that gains one needs no edit here. The real agent harness (stage/agent)
# and System One take the places of the scripted mock and fake the mods' CI uses: one home holds one
# mods:agent and one mods:system-one. The demos replay recorded answers, so they need no live agent;
# real sessions need your Claude Code, and the judge needs your Jev key.
STAGED = {'agent': 'stage/agent'}  # package -> folder, where it is not mods/<package>
STAGE_PROVIDERS = {'stage/agent': ['stage/claude-code']}
# Installed in this order; each install brings along its local providers (one consent each).
INSTALL = ['mods/rating', 'mods/ranking', 'mods/deliberation', 'mods/triage', 'mods/blog-based']
SHOWCASES = ['rating', 'ranking', 'deliberation']  # the mods with a one-click demo to load
DEMO_SPACE = {'rating': 'rating-demo', 'ranking': 'ranking-films-demo', 'deliberation': 'demo-preview'}
# The agent profiles the roles run on (TECHNICAL 5 of attitudes: a role names a harness profile the
# participant approved). rating's demo declares the first three; deliberation's round roles are named
# after their profiles; rater, comparer and judge are for the frames people make (ranking's comparer
# and judge profiles, triage's rater and comparer). Each is tool-less Claude Code with one instruction:
# the item's body says what to answer, ranking's pair says only A and B.
ROLE_PROMPT = ('You fill one role for a person in watane. Each message is one work item as JSON: its '
               'title, body and refs. Do what the body asks. Reply with only the answer it asks for: '
               'no explanation, no markdown, no code fences. When the body compares A and B, answer '
               'exactly a, b or equal.')
PROFILES = ['rating-demo-rater-a', 'rating-demo-rater-b', 'rating-demo-effort', 'proposer', 'proposer-2',
            'sorter', 'rater', 'comparer', 'judge']
PROFILE = json.dumps({'backend': 'claude', 'system-prompt': {'replace': ROLE_PROMPT}}, separators=(',', ':'))
ROLE_RUNNER = 'local/attitudes'  # the mod that starts every role's agent turn
SETUP = WORK / 'setup.json'  # what the kept home already holds
# The spaces the live demos use, with each capability's approval and roles there: deliberation's
# "Explore live" opens the typed question in `demo` and runs its proposer roles (ui-src/src/Demo.tsx).
LIVE = {'deliberation': 'demo'}
JEV_KEY, JEV_HOST = 'jev.key', 'api.typesafe.ai'  # the vault's key and the gateway's route the judge uses
# Triage's board, made once on its page's own space with the agent role profiles, so the board
# opens ready: its items rated by `rater`, compared by `comparer` (triage ui-src/src/App.tsx).
BOARD_SPACE = 'default'
BOARD_PLAN = """# Demo plan

- Fix the login timeout that signs people out after five minutes
- Add a dark mode to the settings page
- Write the onboarding guide for new contributors
- Speed up search on large workspaces
- Remove the unused export to CSV button
"""


def log(message):
    print(f'· {message}', flush=True)


def run(*args, cwd=None, env=None, check=True):
    done = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if check and done.returncode:
        raise SystemExit(f'failed: {" ".join(map(str, args))}\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}')
    return done.stdout


def watane_dev(folder, *args):
    env = dict(os.environ, WATANE_HOME=str(HOME))
    out = run(str(BIN / 'watane-dev'), *args, '--json', cwd=WORK / folder, env=env, check=False)
    lines = [line for line in out.strip().splitlines() if line.startswith('{')]
    reply = json.loads(lines[-1]) if lines else {'ok': False, 'errors': [out[-500:]]}
    if not reply.get('ok'):
        raise SystemExit(f'watane-dev {" ".join(args)} in {folder}: {json.dumps(reply)[:1500]}')
    return reply.get('result')


# ------------------------------------------------------------------ sources

def source(repo):
    """Your checkout beside this collection if there is one, else a clone in WORK."""
    mine = WATANE_REPO if repo == 'watane' else COLLECTION / repo
    if (mine / '.git').exists():
        return mine
    bare = WORK / 'clones' / repo
    if not bare.exists():
        run('git', 'clone', '-q', '--no-checkout', GITHUB + repo, bare)
    return bare


def git_store(path):
    """The repository a checkout or worktree stores its objects in, as an absolute path."""
    out = run('git', '-C', path, 'rev-parse', '--path-format=absolute', '--git-common-dir', check=False)
    return Path(out.strip()).resolve() if out.strip() else None


def worktree(repo, ref, into):
    """A detached worktree at ref (default: origin's default branch), reset on every run."""
    src = source(repo)
    try:
        fetched = not subprocess.run(['git', '-C', src, 'fetch', '-q', 'origin'], capture_output=True,
                                     timeout=120).returncode
    except subprocess.TimeoutExpired:
        fetched = False
    if not fetched:
        log(f'{repo}: fetch failed (offline?), using what was fetched before')
    if ref is None:
        run('git', '-C', src, 'remote', 'set-head', 'origin', '-a', check=False)
        head = run('git', '-C', src, 'symbolic-ref', '-q', 'refs/remotes/origin/HEAD', check=False).strip()
        ref = head or 'origin/main'
    if fetched and ref.startswith('origin/'):
        # A branch DEMO_REFS names: fetch it by name, since a checkout may fetch only main.
        branch = ref.removeprefix('origin/')
        run('git', '-C', src, 'fetch', '-q', 'origin', f'+refs/heads/{branch}:refs/remotes/origin/{branch}',
            check=False)
    elif fetched and re.fullmatch(r'[0-9a-f]{40}', ref) and subprocess.run(
            ['git', '-C', src, 'cat-file', '-e', ref + '^{commit}'], capture_output=True).returncode:
        run('git', '-C', src, 'fetch', '-q', 'origin', ref, check=False)  # a pin no fetched branch holds
    sha = run('git', '-C', src, 'rev-parse', ref + '^{commit}').strip()
    if (into / '.git').exists() and git_store(into) != git_store(src):
        # A worktree of another repo (an earlier run cloned into WORK before your checkout existed,
        # or the other way round): it lacks sha, so start it afresh from src.
        log(f'{repo}: {into} belongs to another clone, recreating it')
        shutil.rmtree(into)
    if not (into / '.git').exists():
        into.parent.mkdir(parents=True, exist_ok=True)
        run('git', '-C', src, 'worktree', 'prune')
        run('git', '-C', src, 'worktree', 'add', '-q', '--detach', '--force', into, sha)
    else:
        run('git', '-C', into, 'checkout', '-q', '--detach', '--force', sha)
        run('git', '-C', into, 'clean', '-q', '-fd', '-e', 'target', '-e', 'node_modules')
    return sha


BIN = WORK / 'watane-target/debug'


def update_watane():
    """The app (driver build) and watane-dev from watane main, rebuilt when main moved."""
    sha = worktree('watane', WATANE_REF, WORK / 'watane')
    stamp = WORK / 'watane.built'
    # The crate allowlist mods build against (dev TECHNICAL, env.allowlist): a watane-dev built from
    # source finds it at dev/allowlist/vendor, which dev/scripts/vendor.sh writes by default. The
    # tree is git-ignored, so it outlives a checkout of a newer main: re-vendor whenever main moved,
    # or watane-dev refuses it (env.allowlist) once the allowlist changed.
    built = stamp.exists() and stamp.read_text() == sha
    if not built or not (WORK / 'watane/dev/allowlist/vendor').exists():
        log('watane: vendoring the crate allowlist')
        run('sh', 'dev/scripts/vendor.sh', cwd=WORK / 'watane')
    if built and (BIN / 'watane-app').exists():
        log(f'watane {WATANE_REF.removeprefix("origin/")} {sha[:8]}: already built')
        return
    log(f'watane {WATANE_REF.removeprefix("origin/")} {sha[:8]}: building the app and watane-dev (several minutes the first time)')
    env = dict(os.environ, CARGO_TARGET_DIR=str(WORK / 'watane-target'))
    run('cargo', 'build', '-q', '--locked', '-p', 'watane-app', '--features', 'driver', '-p', 'watane-dev',
        cwd=WORK / 'watane', env=env)
    stamp.write_text(sha)


def update_mods():
    """Every repo at its ref; returns repo -> commit, which decides whether the kept home reinstalls."""
    sources = {}
    for repo, ref in REPOS.items():
        sources[repo] = worktree(repo, ref, WORK / 'mods' / repo)
        log(f'{repo} {sources[repo][:8]}' + ('' if ref is None else f' ({ref})'))
    stage_harness()
    # Every mod gets installed in watane main's app, so each one's copy of the host WIT is refreshed
    # from main: copies lag by comment-only edits (the harness's did), and watane-dev refuses a provider
    # whose copy differs from its consumer's. Each copy comes from main's folder for its own version
    # (host/wit/v0.2.0/ for 0.2.0; host/wit/ is still 0.1.0), never a newer or older one.
    for copy in [*WORK.glob('mods/*/wit/deps/watane-host'), *WORK.glob('mods/*/*/wit/deps/watane-host'),
                 *WORK.glob('stage/*/wit/deps/watane-host')]:
        version = re.search(r'^package watane:host@([0-9.]+);', (copy / 'host.wit').read_text(), re.M).group(1)
        host = WORK / 'watane/host/wit' / f'v{version}'
        if not host.is_dir():
            host = WORK / 'watane/host/wit'
            if f'watane:host@{version};' not in (host / 'host.wit').read_text():
                raise SystemExit(f'{copy}: watane main has no watane:host@{version}')
        # The whole package, not only the files a copy had: watane-dev refuses a provider whose
        # watane-host folder differs in any file (the harness's has accounts.wit, attitudes' had not),
        # and a mod links the harness directly or through others (deliberation -> system-one -> vault).
        for file in host.glob('*.wit'):
            shutil.copy(file, copy / file.name)
        # 0.2.0's accounts.wit uses wasi:http, so each such copy needs the WASI 0.3 packages beside it.
        # Every mod that has them holds the same files; the harness kernel's are the ones copied.
        if version != '0.1.0':
            for wasi in (WORK / 'mods/agentic-harness/kernel/wasm/wit/deps').glob('wasi-*'):
                shutil.rmtree(copy.parent / wasi.name, ignore_errors=True)
                shutil.copytree(wasi, copy.parent / wasi.name)
    # Each mod keeps copies of its (direct and indirect) providers' WIT in wit/deps/<name>. Refresh
    # them from the mods installed here: the real kernel replaces the mock the copies came from.
    worlds = {}
    for world in [*WORK.glob('mods/*/wit/world.wit'), *WORK.glob('stage/*/wit/world.wit')]:
        package = re.search(r'^package mods:([a-z0-9-]+)@', world.read_text(), re.M)
        if package and 'mods/agentic-harness' not in str(world):
            worlds[package.group(1)] = world
    for copy in [*WORK.glob('mods/*/wit/deps/*/world.wit'), *WORK.glob('stage/*/wit/deps/*/world.wit')]:
        source = worlds.get(copy.parent.name)
        if source and source != copy:
            # The provider's whole package, not only world.wit: a provider that gained a file
            # (gateway's routes.wit) leaves a copy whose world names an interface it lacks.
            for stale in copy.parent.glob('*.wit'):
                stale.unlink()
            for file in source.parent.glob('*.wit'):
                shutil.copy(file, copy.parent / file.name)
    for folder, providers in providers_of().items():
        for provider in providers:
            watane_dev(folder, 'add', str(WORK / provider))
    return sources


def providers_of():
    """Folder (under WORK) -> the local providers watane-dev must know there, each folder after its
    own providers: `watane-dev add` copies a provider's providers along (gateway brings vault into
    system-one), so a provider must hold its own before a consumer adds it."""
    found = dict(STAGE_PROVIDERS)
    for repo in REPOS:
        world = WORK / 'mods' / repo / 'wit/world.wit'
        if repo == 'agentic-harness' or not world.exists():
            continue
        names = sorted(set(re.findall(r'^\s*import mods:([a-z0-9-]+)', world.read_text(), re.M)))
        if names:
            found[f'mods/{repo}'] = [STAGED.get(name, f'mods/{name}') for name in names]
    ordered = {}

    def visit(folder, path=()):
        if folder in path:
            raise SystemExit(f'providers form a cycle: {" -> ".join((*path, folder))}')
        if folder in found and folder not in ordered:
            for provider in found[folder]:
                visit(provider, (*path, folder))
            ordered[folder] = found[folder]
    for folder in found:
        visit(folder)
    return ordered


def stage_harness():
    """The agent kernel with its console, and the unchecked Claude Code provider, assembled as
    agentic-harness's own local install does (console/test/host/stage_e.mjs). Rebuilt when it moved."""
    harness = WORK / 'mods/agentic-harness'
    sha = run('git', '-C', harness, 'rev-parse', 'HEAD').strip()
    stamp = WORK / 'stage.built'
    if stamp.exists() and stamp.read_text() == sha:
        return
    log(f'agentic-harness {sha[:8]}: building the kernel, the Claude Code provider and the console')
    stage = WORK / 'stage'
    shutil.rmtree(stage, ignore_errors=True)
    skip = shutil.ignore_patterns('target', 'logic.wasm', 'node_modules')
    shutil.copytree(harness / 'kernel/wasm', stage / 'agent', ignore=skip)
    shutil.copytree(harness / 'provider', stage / 'claude-code', ignore=skip)
    env = dict(os.environ, AGENT_KERNEL_IDENTITY='local/agent')
    for crate, artifact, into, extra in ((harness / 'kernel', 'agent_mod', 'agent', ['-p', 'agent-mod']),
                                         (harness / 'provider/logic', 'claude_code', 'claude-code', [])):
        run('cargo', 'build', '-q', '--locked', '--release', '--target', 'wasm32-wasip2', *extra, cwd=crate, env=env)
        target = json.loads(run('cargo', 'metadata', '--no-deps', '--format-version', '1', cwd=crate))['target_directory']
        shutil.copy(Path(target) / 'wasm32-wasip2/release' / f'{artifact}.wasm', stage / into / 'logic.wasm')
    shutil.rmtree(stage / 'claude-code/logic')  # installs the prebuilt logic, which pins the kernel identity
    run('npm', 'ci', '--silent', cwd=harness / 'console')
    run('npm', 'run', 'build', cwd=harness / 'console')
    shutil.copytree(harness / 'ui', stage / 'agent/ui')
    stamp.write_text(sha)


# ------------------------------------------------------------------ the app

HOME = WORK / 'home'
FIFO, OUT, PIDS = WORK / 'app.in', WORK / 'app.out', WORK / 'app.pids'
# Front in CI too: Approve turns on only in a focused consent window (app/ui/consent.js, the
# clickjacking guard), and a hidden window never has focus.
SCREEN = 'front'


def stop_app():
    if PIDS.exists():
        for pid in PIDS.read_text().split()[:2]:
            try:
                os.killpg(int(pid), 15)
            except (ProcessLookupError, PermissionError):
                pass
        PIDS.unlink()
        time.sleep(1)


class App:
    """The app, detached so it outlives this script, driven over its stdin (app/src/driver.rs)."""

    def __init__(self, fresh):
        built = str((BIN / 'watane-app').stat().st_mtime)
        if not fresh and self.attach(built):
            return
        stop_app()
        if fresh:
            shutil.rmtree(HOME, ignore_errors=True)
            SETUP.unlink(missing_ok=True)
        HOME.mkdir(parents=True, exist_ok=True)
        FIFO.unlink(missing_ok=True)
        os.mkfifo(FIFO)
        # The keeper holds the pipe open, so the app keeps running when this script ends.
        keeper = subprocess.Popen(['sh', '-c', f'exec sleep 2147483647 > "{FIFO}"'], start_new_session=True)
        with open(FIFO) as stdin:
            app = subprocess.Popen([str(BIN / 'watane-app'), '--home', str(HOME), '--port', '0'],
                                   stdin=stdin, stdout=open(OUT, 'w'), stderr=open(WORK / 'app.log', 'w'),
                                   start_new_session=True, env=dict(os.environ, WATANE_DRIVER_SCREEN=SCREEN))
        PIDS.write_text(f'{app.pid} {keeper.pid} {built}')
        self.pipe = open(FIFO, 'w')
        self.seq, self.seen = 0, 0
        for _ in range(300):
            try:
                if self.op('eval', label='main', js="document.body.dataset.ready === 'true'") == 'true':
                    return
            except RuntimeError:
                pass
            time.sleep(0.2)
        raise SystemExit(f'the app did not start; see {WORK / "app.log"}')

    def attach(self, built):
        """Drives the app already running on this home, if it runs the current build: no restart,
        so no window comes up."""
        if not PIDS.exists():
            return False
        app, keeper, *was = PIDS.read_text().split()
        if was != [built]:
            return False
        try:
            os.kill(int(app), 0)
            os.kill(int(keeper), 0)
        except (ProcessLookupError, PermissionError):
            return False
        self.pipe = open(FIFO, 'w')
        ids = [json.loads(line).get('id', 0) for line in OUT.read_text().splitlines() if line.startswith('{')]
        self.seq, self.seen = max(ids, default=0), 0
        log('the app is already running: driving it as it is')
        return True

    def op(self, name, **fields):
        self.seq += 1
        self.pipe.write(json.dumps({'id': self.seq, 'op': name, **fields}) + '\n')
        self.pipe.flush()
        for _ in range(1200):
            for line in OUT.read_text().splitlines():
                if line.startswith('{') and json.loads(line).get('id') == self.seq:
                    reply = json.loads(line)
                    if reply.get('err'):
                        raise RuntimeError(reply['err'])
                    return reply.get('ok')
            time.sleep(0.05)
        raise RuntimeError(f'no reply to {name}')

    def approve_once(self):
        """Answer the consent the app shows now with Approve, if one is up; True if it did. Approve
        turns on only after the window held focus a moment (the clickjacking guard, app TECHNICAL
        6.3), so this turns it on, as watane's own driver tests do (app/tests/support/journey.rs),
        and the window needs no focus: it does not flash while it waits for one."""
        try:
            if not self.op('wait', label='consent', timeoutMs=500):
                return False
            if self.op('eval', label='consent', js="document.body.dataset.ready === 'true'") != 'true':
                return False
            asked = json.loads(self.op('eval', label='consent', js='document.body.innerText'))
            self.op('answer', label='consent',
                    js="document.querySelector('#approve').disabled = false; document.querySelector('#approve').click();")
            log('approved: ' + ' '.join(asked.split())[:110])
            return True
        except RuntimeError:  # the window went (answered or replaced) between two steps
            return False

    def approve_consents(self, until):
        """Approve each consent the app shows while `until` (a process) runs."""
        while until.poll() is None:
            if not self.approve_once():
                time.sleep(0.3)

    def install(self, folder):
        log(f'{folder}: installing in the app (building it and its providers)')
        command = subprocess.Popen([str(BIN / 'watane-dev'), 'install', '--json', '--home', str(HOME),
                                    '--dir', str(WORK / folder), '--wait', '1200'],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.approve_consents(command)
        out, err = command.communicate()
        lines = [line for line in out.splitlines() if line.startswith('{')]
        reply = json.loads(lines[-1]) if lines else {'ok': False, 'errors': [err[-800:]]}
        if not reply.get('ok'):
            raise SystemExit(f'install {folder}: {json.dumps(reply)[:1500]}')
        return {row['local']: row['page'] for row in reply['result']['installed'] if row.get('page')}


class Preview:
    """The preview's page calls, as the mods' own tests make them (rating/tests/role_flow.py)."""

    def __init__(self, mod, urls, mods=()):
        """`mods`: the locals this demo installed, the only identities whose declarations
        approve_declared approves (never another mod's)."""
        self.mod, self.urls, self.mods = mod, urls, {f'local/{name}' for name in mods}

    def call(self, local, fn, args):
        origin = self.urls[local]
        request = urllib.request.Request(
            f'http://localhost:{urlparse(origin).port}/call', json.dumps({'fn': fn, 'args': args}).encode(),
            headers={'Host': urlparse(origin).netloc, 'Origin': origin.rstrip('/'),
                     'Content-Type': 'application/json'})
        with urllib.request.urlopen(request) as response:
            return json.load(response)['value']

    def ok(self, local, fn, args):
        value = self.call(local, fn, args)
        if 'ok' not in value:
            raise SystemExit(f'{self.mod}: {fn} {json.dumps(args)[:300]} -> {value}')
        return value['ok']

    def approve(self, space):
        """The owner's approval of exactly what the mod declared (its first call declares it)."""
        rows = self.ok('attitudes', 'owner.access', {'space': space})
        grant = next((row for row in rows if row['identity'] == f'local/{self.mod}'), None)
        if grant is None:
            raise SystemExit(f'{self.mod}: has not declared its kinds in {space} yet')
        self.ok('attitudes', 'owner.approve', {'space': space, 'identity': grant['identity'],
                                              'reads': grant['declared-reads'], 'writes': grant['declared-writes']})

    def approve_declared(self, space):
        """Approve, for each of this demo's mods, exactly what it declared in `space`, and enable its
        roles there. Another mod's declarations stay as they are: the owner never approved them here."""
        for grant in self.ok('attitudes', 'owner.access', {'space': space}):
            if grant['identity'] not in self.mods:
                continue
            self.ok('attitudes', 'owner.approve', {'space': space, 'identity': grant['identity'],
                                                  'reads': grant['declared-reads'],
                                                  'writes': grant['declared-writes']})
        for row in self.ok('attitudes', 'api.roles', {'space': space}):
            if row.get('identity') not in self.mods:
                continue
            self.ok('attitudes', 'owner.enable-role', {'space': space, 'identity': row['identity'],
                                                      'name': row['name'], 'enabled': True})

    def until_granted(self, local, fn, args, space):
        """A call that first declares what it needs: approve that (as the owner would) and retry."""
        for _ in range(4):
            value = self.call(local, fn, args)
            if value.get('err') not in ('not_granted', 'role_disabled', 'role_missing'):
                break
            self.approve_declared(space)
        if 'ok' not in value:
            raise SystemExit(f'{self.mod}: {fn} -> {value}')
        return value['ok']

    def enable_roles(self, space):
        rows = self.ok('attitudes', 'api.roles', {'space': space})
        for row in rows:
            if row.get('identity', f'local/{self.mod}') != f'local/{self.mod}':
                continue  # another installed mod's role
            self.ok('attitudes', 'owner.enable-role', {'space': space, 'identity': f'local/{self.mod}',
                                                      'name': row['name'], 'enabled': True})

    def replay(self, space, cassette, item):
        self.ok('attitudes', 'owner.enable-role', {'space': space, 'identity': cassette['identity'],
                                                  'name': cassette['role'], 'enabled': True})
        self.ok('attitudes', 'owner.replay', {'space': space, 'identity': cassette['identity'],
                                             'name': cassette['role'], 'item': item, 'value': cassette['answer']})


def click_demo(page, preview, space, button, done):
    """Click the page's demo button, answering its owner prompts (approve the mod, enable its roles)
    on the Attitudes side as the owner would, until the page shows `done`."""
    for _ in range(4):
        target = page.get_by_role('button', name=button).first
        target.click()
        # Settled: done shows, or the button is usable again (the attempt ended) with an alert up.
        for _ in range(600):
            if page.locator(done).count() or (target.is_enabled() and page.locator('[role=alert]').count()):
                break
            page.wait_for_timeout(100)
        if page.locator(done).count():
            return
        alert = page.locator('[role=alert]').first.inner_text()
        if re.search(r'not_granted|[Aa]pprov', alert):
            preview.approve(space)
        elif re.search(r'role_disabled|[Ee]nable', alert):
            preview.enable_roles(space)
        else:
            raise SystemExit(f'{preview.mod}: demo refused: {alert}')
    raise SystemExit(f'{preview.mod}: demo still refused after approving and enabling roles: {alert}')


def seed_rating(page, preview, space):
    # Since S283 the page replays its own 36 recorded ratings into an empty space: no owner replay here.
    click_demo(page, preview, space, 'Rate twelve ideas · demo',
               '[role=status]:has-text("Demo ready"), [role=status]:has-text("already ran")')
    return '36 recorded ratings (replayed by the page)'


def seed_ranking(page, preview, space):
    # Since S284 run-demo replays the recorded comparison itself (D13): no owner replay here. Since S499
    # the page's button then asks the live comparer for one more turn, which needs a Claude Code the
    # role profiles (set up after seeding) and CI do not have: call the page's run-demo directly.
    for _ in range(4):
        value = preview.call('ranking', 'api.run-demo', {'space': space})
        if 'ok' in value:
            break
        if 'not_granted' in str(value.get('err')):
            preview.approve(space)  # its first call declared what it needs
        elif re.search(r'role_disabled|role_missing', str(value.get('err'))):
            preview.enable_roles(space)
        else:
            raise SystemExit(f'ranking: demo refused: {value}')
    else:
        raise SystemExit(f'ranking: demo still refused after approving and enabling roles: {value}')
    return '1 recorded comparison (replayed by ranking)'


def seed_deliberation(page, preview, space):
    # Since S386 the offline preview's run-demo replays the recorded proposer and judge itself, into
    # the preview space typed on the page, and opens the question: no owner replay here.
    page.fill('#preview-space', space)
    click_demo(page, preview, space, 'Start offline preview', '#govern-title')
    return 'recorded proposer and judge (replayed by the page)'


SEEDS = {'rating': seed_rating, 'ranking': seed_ranking, 'deliberation': seed_deliberation}


def seed(browser, previews):
    results = {}
    for mod, preview in previews.items():
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script('window.open = () => null')  # the demo buttons open Attitudes in a new tab
        page.goto(preview.urls[mod])
        results[mod] = SEEDS[mod](page, preview, DEMO_SPACE[mod])
        page.close()
        preview.approve('default')  # the page's own default space works too
        if errors:
            raise SystemExit(f'{mod}: page errors: {errors}')
    return results


# ------------------------------------------------------------------ the real agents and the judge

def setup_claude(app):
    """The app's Claude Code setting (app TECHNICAL 19.3), chosen as the person would in Settings. The
    app keeps the version file the link pointed at, which a Claude Code update removes: chosen again
    then. False when there is no Claude Code here (CI)."""
    found = shutil.which('claude')
    if not found:
        log('Claude Code not found on PATH: agent turns stay off')
        return False
    saved = HOME / 'app/claude.json'
    if saved.exists() and Path(json.loads(saved.read_text())['path']).exists():
        return True
    app.op('pick', paths=[found])  # the driver's answer to the file dialog
    app.op('eval', label='main', js="window.__claude = null; window.__TAURI_INTERNALS__.invoke('claude_binary_pick', {})"
           ".then(r => window.__claude = JSON.stringify(r), e => window.__claude = 'error: ' + e); null")
    for _ in range(100):
        got = json.loads(app.op('eval', label='main', js='window.__claude'))
        if got:
            if got.startswith('error'):
                raise SystemExit(f'Claude Code {found}: {got}')
            log(f'Claude Code: {json.loads(got)["path"]}')
            return True
        time.sleep(0.2)
    raise SystemExit('the app did not answer the Claude Code choice')


class Manager:
    """The agent kernel's profile manager (agentic-harness TECHNICAL 9.10), driven as its page does:
    each change is a question the app asks, which the script approves."""

    def __init__(self, app, browser, url):
        self.app, self.page = app, browser.new_page()
        self.page.goto(url + 'manager/index.html')
        self.page.wait_for_function('window.watane')

    def call(self, fn, args, asks=False):
        self.page.evaluate('([f, a]) => { window.__r = undefined; watane.call(f, a)'
                           '.then(v => window.__r = {v}, e => window.__r = {e: String(e)}); }', [fn, args])
        for _ in range(900):
            reply = self.page.evaluate('window.__r')
            if reply is not None:
                break
            if not (asks and self.app.approve_once()):
                time.sleep(0.1)
        else:
            raise SystemExit(f'agent manager: no answer to {fn}')
        value = reply.get('v') or {}
        if 'ok' not in value:
            raise SystemExit(f'agent manager: {fn} {json.dumps(args)[:200]} -> {reply}')
        return value['ok']

    def until(self, fn, args, done=lambda v: True):
        """Calls `fn` until it answers and `done` holds: an approved question takes effect only
        when the host's answer reaches the kernel, a moment after the click (9.10)."""
        for _ in range(150):
            self.page.evaluate('([f, a]) => { window.__r = undefined; watane.call(f, a)'
                               '.then(v => window.__r = {v}, e => window.__r = {e: String(e)}); }', [fn, args])
            for _ in range(100):
                reply = self.page.evaluate('window.__r')
                if reply is not None:
                    break
                time.sleep(0.05)
            value = (reply or {}).get('v') or {}
            if 'ok' in value and done(value['ok']):
                return value['ok']
            time.sleep(0.2)
        raise SystemExit(f'agent manager: {fn} never took effect (last: {reply})')

    def approve_next(self):
        """`allow` returns at once and asks after it (9.10): answer that question."""
        for _ in range(150):
            if self.app.approve_once():
                return
            time.sleep(0.2)
        raise SystemExit('agent manager: the app asked nothing')


def setup_agents(app, browser, urls):
    """The role profiles and the role runner's access to them: once, and again where one changed."""
    manager = Manager(app, browser, urls['agent'])
    # Open, put-profile and allow each return at once and ask after (9.10): answer the question,
    # then wait until the kernel holds the result.
    manager.call('manage.open', {})
    manager.approve_next()
    rows = manager.until('manage.profiles', {'after': None, 'max': 64})
    stored = {row['name']: row['digest'] for row in rows}
    for name in PROFILES:
        if name not in stored or manager.call('manage.profile', {'name': name}) != PROFILE:
            digest = manager.call('manage.put-profile', {'name': name, 'profile': PROFILE})
            if stored.get(name) != digest:
                manager.approve_next()
                manager.until('manage.profiles', {'after': None, 'max': 64},
                              lambda rows: any(r['name'] == name and r['digest'] == digest for r in rows))
            log(f'agent profile {name}: saved')
    clients = {row['identity']: row for row in manager.call('manage.clients', {'after': None, 'max': 64})}
    runner = clients.get(ROLE_RUNNER)
    if runner is None:
        # The kernel lists a client only on its own `check` (9.10, Clients); attitudes checks a
        # role's profile when a capability declares the role, which the seeded demos do.
        raise SystemExit(f'{ROLE_RUNNER} is not a client of the agent kernel yet: no role was declared')
    allowed = {row['profile'] for row in runner['allowed'] if row['standing'] == 'current'}
    for name in PROFILES:
        if name not in allowed:
            manager.call('manage.allow', {'client': ROLE_RUNNER, 'profile': name})
            manager.approve_next()
            manager.until('manage.clients', {'after': None, 'max': 64}, lambda rows: any(
                r['identity'] == ROLE_RUNNER and any(a['profile'] == name and a['standing'] == 'current'
                                                     for a in r['allowed']) for r in rows))
            log(f'{ROLE_RUNNER} may use profile {name}')
    manager.call('manage.close', {})
    manager.page.close()


def rate_board(page, board, rated, mark):
    """What the page's Run raters and Run comparer do, one session at a time (agentic-harness 9.5): each
    call is one whole agent turn and answers when the agent has (triage S538). A cell or pair another run
    still holds is left (triage F-AGT-4): a held cell is a failure, so a later run rates it; a held pair
    is passed over. `rated` holds the "subject dimension" pairs an earlier run rated, which are not rated again; `mark`
    records one just rated. Returns the failures (a refused or unanswered call): none means every item
    is rated on every dimension and the comparer ran out of pairs."""
    failures = []
    lens = {'population': 'both'}
    view = page.ok('triage', 'api.get', {'board': board, 'lens': lens})
    dims = [d['id'] for d in view['dimensions'] if d['name'] != 'holds up']
    items = [i for i in view['items'] if not i['gone']]
    for item in items:
        for dim in dims:
            key = f'{item["subject"]} {dim}'
            if key in rated:
                continue
            reply = page.call('triage', 'api.run-rater', {'board': board, 'subject': item['subject'], 'dimension': dim})
            if 'ok' not in reply:
                failures.append(f'triage: run-rater {item["subject"]} {dim} -> {reply}')
                continue
            mark(key)
    log(f'triage: {len(dims)} dimensions of {len(items)} items rated by agent raters'
        + (f', {len(failures)} refused' if failures else ''))
    if failures:
        return failures  # the comparer orders rated items: compare once they all are
    pairs, held = 0, []
    for _ in range(20):
        reply = page.call('triage', 'api.run-comparer', {'board': board, 'lens': lens, 'skip': held})
        error = str(reply.get('err', ''))
        if error == 'no-pair':
            break
        if error.startswith('claim-held:'):
            held = [*held, error.removeprefix('claim-held:')]
            continue
        if 'ok' not in reply:
            failures.append(f'triage: run-comparer -> {reply}')
            break
        pairs += 1
    log(f'triage: {pairs} pairs compared by the agent comparer')
    return failures


def setup_board(urls, done, agents, save):
    """Triage's demo board, in steps the kept home records one at a time: made; rated and ranked by
    agent roles (only with Claude Code: a home set up without it gets them on the first run with it);
    its top tested (again once the agents ordered it). A step that fails is reported and stays undone,
    so the next run retries it; a done step is not redone. Returns the failures."""
    triage = Preview('triage', urls, done['locals'])
    if not done.get('board'):
        done['board'] = triage.until_granted('triage', 'api.open-board', {
            'space': BOARD_SPACE, 'source': 'demo-plan.md', 'markdown': BOARD_PLAN,
            'rater-profile': 'rater', 'comparer-profile': 'comparer',
            'deliberation-roles': ['proposer', 'judge']}, BOARD_SPACE)
        save()
        log(f'triage: demo board {done["board"]} in "{BOARD_SPACE}"')
    board, failures = done['board'], []
    if agents and not done.get('board-agents'):
        def mark(key):
            done['board-rated'] = sorted({*done.get('board-rated', []), key})
            save()
        failures += rate_board(triage, board, set(done.get('board-rated', [])), mark)
        if not failures:
            done['board-agents'] = True
            save()
    elif not agents and not done.get('board-agents'):
        log('triage: the board waits for Claude Code to be rated and ranked (a later run does it)')
    tested = 'agents' if done.get('board-agents') else 'plain'
    if not failures and done.get('board-tested') != tested:
        # Its first "Test the top" makes deliberation declare triage's items: approve that now, so
        # the page's own Test the top runs.
        reply = triage.call('triage', 'api.test-top', {'board': board})
        if reply.get('err') == 'not_granted':
            triage.approve_declared(BOARD_SPACE)
            reply = triage.call('triage', 'api.test-top', {'board': board})
        if 'ok' in reply:
            done['board-tested'] = tested
            save()
            log('triage: its top tested' + (' (ordered by agent roles)' if tested == 'agents' else ''))
        else:
            failures.append(f'triage: test-top -> {reply}')
    return failures


def judge_steps(urls):
    """What the judge (Jev) still needs from the person, as lines to print; none when it is ready. The
    vault holds the key and the gateway's route adds it to the request (system-one F-KEY-1), so this
    asks those two mods, as their own pages do. Neither ever returns the key's value."""
    page, steps = Preview('system-one', urls), []
    enter_key = f'Vault > Open: key {JEV_KEY}, value your Jev key, Save'
    try:
        keys = page.ok('vault', 'manage.list', None)
        if not any(row['key'] == JEV_KEY and row['source'] != 'missing' for row in keys):
            steps.append(enter_key)
    except urllib.error.HTTPError as refused:
        if b'not_granted' not in refused.read():
            raise
        # A new install leaves the vault's environment grant off (the person ticks it), and its key
        # list needs it (vault#26). Turning it on is theirs, so say so.
        steps.append('Vault: turn on its WATANE_VAULT_ environment access under "What it may do" (its key list needs it)')
        steps.append(f'{enter_key}, unless the page lists it')
    routes = page.ok('gateway', 'routes.list', None)
    if not any(row['host'] == JEV_HOST and f'{{{JEV_KEY}}}' in row['value'] for row in routes):
        steps.append(f'Gateway > Open: host {JEV_HOST}, header Authorization, value template Bearer {{{JEV_KEY}}}, Save')
    return steps


def main():
    if '--stop' in sys.argv:
        stop_app()
        log('app stopped')
        return
    check = '--check' in sys.argv
    WORK.mkdir(parents=True, exist_ok=True)
    fresh = check or '--fresh' in sys.argv or not SETUP.exists() or not (HOME / 'home.json').exists()
    done = {} if fresh else json.loads(SETUP.read_text())
    update_watane()
    sources = update_mods()
    app = App(fresh)
    port = json.loads((HOME / 'run.json').read_text())['port']
    try:
        if done.get('sources') != sources:
            log('installing the mods' + ('' if fresh else ' that changed upstream'))
            locals_ = set(done.get('locals', []))
            for folder in INSTALL:
                locals_ |= set(app.install(folder))
            done.update(sources=sources, locals=sorted(locals_))
            SETUP.write_text(json.dumps(done, indent=1))
        urls = {local: f'http://{local}.localhost:{port}/' for local in done['locals']}
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch()
            except Exception:
                run(sys.executable, '-m', 'playwright', 'install', 'chromium')
                browser = playwright.chromium.launch()
            if not done.get('seeded'):  # seeding twice would duplicate the demos
                previews = {mod: Preview(mod, urls) for mod in SHOWCASES}
                done['seeded'] = seed(browser, previews)
                SETUP.write_text(json.dumps(done, indent=1))
            # The role profiles before anything that runs a role (the live demo, the board's raters);
            # after seeding, whose declared roles make attitudes a client of the agent kernel.
            agents = setup_claude(app)
            if agents:
                setup_agents(app, browser, urls)
            if not done.get('live'):
                for mod, space in LIVE.items():
                    preview = Preview(mod, urls)
                    preview.approve(space)
                    preview.enable_roles(space)
                    log(f'{mod}: approved and its roles enabled in "{space}" (its live demo)')
                done['live'] = True
                SETUP.write_text(json.dumps(done, indent=1))
            failures = setup_board(urls, done, agents, lambda: SETUP.write_text(json.dumps(done, indent=1)))
            judge_todo = judge_steps(urls)
            browser.close()
    except BaseException:
        if check:
            stop_app()
        raise
    print()
    for mod in SHOWCASES:
        print(f'  {mod:<13} {urls[mod]}   demo space "{DEMO_SPACE[mod]}": {done["seeded"][mod]}')
    for local, url in urls.items():
        if local not in SHOWCASES:
            print(f'  {local:<13} {url}')
    print(f'\n  Agents: {"ready (role profiles: " + ", ".join(PROFILES) + ")" if agents else "off (no Claude Code)"}')
    if judge_todo:
        print('  Judge: not ready. Once, in the app (this home keeps it), Mods (⇧⌘M) >')
        for step in judge_todo:
            print(f'         {step}')
    else:
        print('  Judge: key and route set')
    if failures:
        print('\n  Not done (the next run retries it):')
        for failure in failures:
            print(f'    {failure}')
        if check:
            stop_app()
        raise SystemExit(1)
    if check:
        stop_app()
        log('check passed; app stopped')
    else:
        print('\n  The watane app is open: Mods (⇧⌘M) > a tile > Open. Next time, demo/up.py only starts it.')
        print('  Quit with: demo/up.py --stop. Start over with: demo/up.py --fresh')


if __name__ == '__main__':
    main()
