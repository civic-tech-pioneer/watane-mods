#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""One command for the integrated demo: the watane app from main, with the latest mods installed in it.

    demo/up.py            build what changed, start the watane app on a fresh home, install rating,
                          ranking and deliberation in it (with attitudes, the scripted agent and the
                          system-one fake they use), approve each mod in attitudes, run each page's
                          one-click demo with its recorded agent answers, and leave the app open
    demo/up.py --stop     quit the app
    demo/up.py --check    the same, then quit; exits non-zero on any failure (CI)

The app is a driver build (watane's test driver, never a release build): the script approves the
install consents in it, as the person would. Everything lives in $WATANE_DEMO (default
~/.cache/watane-demo): detached worktrees of each repo, the build, and the app's home. Your own
checkouts are only fetched, never changed.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

COLLECTION = Path(__file__).resolve().parent.parent  # the watane-mods checkout
WATANE_REPO = Path(os.environ.get('WATANE_REPO', COLLECTION.parent / 'watane'))
WORK = Path(os.environ.get('WATANE_DEMO', Path.home() / '.cache/watane-demo'))
GITHUB = 'https://github.com/civic-tech-pioneer/'

# Repo -> ref. None is the default branch's head.
REPOS = {name: None for name in (
    'attitudes', 'rating', 'ranking', 'deliberation', 'triage', 'blog-based', 'system-one', 'agentic-harness')}
# system-one moved to watane:host@0.2.0 (async-first M1, S355) while the mods that import it are
# still on 0.1.0, and a 0.1.0 mod cannot link a 0.2.0 provider. Hold it at its last 0.1.0 commit
# until async-first R, when every mod is on 0.2.0 and the demo is unpinned.
REPOS['system-one'] = '495a699f839e1b2feca4dc1b772d1c25d1f6deeb'
# agentic-harness moved its kernel and Claude Code provider to watane:host@0.2.0 in #286 (S424); hold
# it at the commit before, for the same reason, until async-first R.
REPOS['agentic-harness'] = 'b74b19bbdd318db260b47e3e0d1c3be41550900d'
# Each mod's local providers come from the `import mods:<name>` lines of its wit/world.wit
# (providers()), so a mod that gains one needs no edit here. The real agent harness (stage/agent)
# and System One take the places of the scripted mock and fake the mods' CI uses: one home holds one
# mods:agent and one mods:system-one. The demos replay recorded answers, so they need no live agent;
# real sessions need your Claude Code, and System One needs your judge key.
STAGED = {'agent': 'stage/agent'}  # package -> folder, where it is not mods/<package>
STAGE_PROVIDERS = {'stage/agent': ['stage/claude-code']}
# Installed in this order; each install brings along its local providers (one consent each).
INSTALL = ['mods/rating', 'mods/ranking', 'mods/deliberation', 'mods/triage', 'mods/blog-based']
SHOWCASES = ['rating', 'ranking', 'deliberation']  # the mods with a one-click demo to load
DEMO_SPACE = {'rating': 'rating-demo', 'ranking': 'ranking-films-demo', 'deliberation': 'demo-preview'}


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
    run('git', '-C', src, 'fetch', '-q', 'origin')
    if ref is None:
        run('git', '-C', src, 'remote', 'set-head', 'origin', '-a', check=False)
        head = run('git', '-C', src, 'symbolic-ref', '-q', 'refs/remotes/origin/HEAD', check=False).strip()
        ref = head or 'origin/main'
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
    sha = worktree('watane', 'origin/main', WORK / 'watane')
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
        log(f'watane main {sha[:8]}: already built')
        return
    log(f'watane main {sha[:8]}: building the app and watane-dev (several minutes the first time)')
    env = dict(os.environ, CARGO_TARGET_DIR=str(WORK / 'watane-target'))
    run('cargo', 'build', '-q', '--locked', '-p', 'watane-app', '--features', 'driver', '-p', 'watane-dev',
        cwd=WORK / 'watane', env=env)
    stamp.write_text(sha)


def update_mods():
    for repo, ref in REPOS.items():
        sha = worktree(repo, ref, WORK / 'mods' / repo)
        log(f'{repo} {sha[:8]}' + ('' if ref is None else ' (pinned)'))
    stage_harness()
    # Every mod gets installed in watane main's app, so each one's copy of the host WIT is refreshed
    # from main: copies lag by comment-only edits (the harness's did), and watane-dev refuses a provider
    # whose copy differs from its consumer's.
    host = WORK / 'watane/host/wit/host.wit'
    for copy in [*WORK.glob('mods/*/wit/deps/watane-host/host.wit'), *WORK.glob('mods/*/*/wit/deps/watane-host/host.wit'),
                 *WORK.glob('stage/*/wit/deps/watane-host/host.wit')]:
        shutil.copy(host, copy)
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
            shutil.copy(source, copy)
    for folder, providers in providers_of().items():
        for provider in providers:
            watane_dev(folder, 'add', str(WORK / provider))


def providers_of():
    """Folder (under WORK) -> the local providers watane-dev must know there, in REPOS order."""
    found = dict(STAGE_PROVIDERS)
    for repo in REPOS:
        world = WORK / 'mods' / repo / 'wit/world.wit'
        if repo == 'agentic-harness' or not world.exists():
            continue
        names = sorted(set(re.findall(r'^\s*import mods:([a-z0-9-]+)', world.read_text(), re.M)))
        if names:
            found[f'mods/{repo}'] = [STAGED.get(name, f'mods/{name}') for name in names]
    return found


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
        for pid in PIDS.read_text().split():
            try:
                os.killpg(int(pid), 15)
            except (ProcessLookupError, PermissionError):
                pass
        PIDS.unlink()
        time.sleep(1)


class App:
    """The app, detached so it outlives this script, driven over its stdin (app/src/driver.rs)."""

    def __init__(self):
        stop_app()
        shutil.rmtree(HOME, ignore_errors=True)  # a fresh demo every run: seeding twice would duplicate it
        HOME.mkdir(parents=True)
        FIFO.unlink(missing_ok=True)
        os.mkfifo(FIFO)
        # The keeper holds the pipe open, so the app keeps running when this script ends.
        keeper = subprocess.Popen(['sh', '-c', f'exec sleep 2147483647 > "{FIFO}"'], start_new_session=True)
        with open(FIFO) as stdin:
            app = subprocess.Popen([str(BIN / 'watane-app'), '--home', str(HOME), '--port', '0'],
                                   stdin=stdin, stdout=open(OUT, 'w'), stderr=open(WORK / 'app.log', 'w'),
                                   start_new_session=True, env=dict(os.environ, WATANE_DRIVER_SCREEN=SCREEN))
        PIDS.write_text(f'{app.pid} {keeper.pid}')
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

    def approve_consents(self, until):
        """Approve each install consent the app shows, as the person would, while `until` runs."""
        while until.poll() is None:
            if not self.op('wait', label='consent', timeoutMs=500):
                continue
            for _ in range(100):  # the button turns on after a short delay
                try:
                    if self.op('eval', label='consent', js="String(!document.querySelector('#approve').disabled)") == '"true"':
                        self.op('eval', label='consent', js="document.querySelector('#approve').click(); null")
                        break
                except RuntimeError:
                    break
                time.sleep(0.1)
            time.sleep(1)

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

    def __init__(self, mod, urls):
        self.mod, self.urls = mod, urls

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
    raise SystemExit(f'{preview.mod}: demo still refused after approving and enabling roles')


def seed_rating(page, preview, space):
    # Since S283 the page replays its own 36 recorded ratings into an empty space: no owner replay here.
    click_demo(page, preview, space, 'Rate twelve ideas · demo',
               '[role=status]:has-text("Demo ready"), [role=status]:has-text("already ran")')
    return '36 recorded ratings (replayed by the page)'


def seed_ranking(page, preview, space):
    # Since S284 the page replays its own recorded comparison (D13): no owner replay here.
    click_demo(page, preview, space, 'Rank fifteen films', '[role=status]:has-text("Recorded comparer")')
    return '1 recorded comparison (replayed by the page)'


def seed_deliberation(page, preview, space):
    # Since S386 the offline preview's run-demo replays the recorded proposer and judge itself, into
    # the preview space typed on the page, and opens the question: no owner replay here.
    page.fill('#preview-space', space)
    click_demo(page, preview, space, 'Start offline preview', '#govern-title')
    return 'recorded proposer and judge (replayed by the page)'


SEEDS = {'rating': seed_rating, 'ranking': seed_ranking, 'deliberation': seed_deliberation}


def seed(previews):
    from playwright.sync_api import sync_playwright
    results = {}
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Exception:
            run(sys.executable, '-m', 'playwright', 'install', 'chromium')
            browser = playwright.chromium.launch()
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
        browser.close()
    return results


def main():
    if '--stop' in sys.argv:
        stop_app()
        log('app stopped')
        return
    check = '--check' in sys.argv
    WORK.mkdir(parents=True, exist_ok=True)
    update_watane()
    update_mods()
    app = App()
    try:
        urls = {}
        for folder in INSTALL:
            urls.update(app.install(folder))
        previews = {mod: Preview(mod, urls) for mod in SHOWCASES}
        results = seed(previews)
    except BaseException:
        if check:
            stop_app()
        raise
    print()
    for mod in SHOWCASES:
        print(f'  {mod:<13} {urls[mod]}   space "{DEMO_SPACE[mod]}": {results[mod]}')
    for local, url in urls.items():
        if local not in SHOWCASES:
            print(f'  {local:<13} {url}')
    if check:
        stop_app()
        log('check passed; app stopped')
    else:
        print('\n  The watane app is open with these mods installed: Mods (⇧⌘M) > a tile > Open.')
        print('  Type a demo space into its Space field to see the demo. Quit with: demo/up.py --stop')


if __name__ == '__main__':
    main()
