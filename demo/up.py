#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""One command for the showcase demo: latest watane, latest mods, providers wired, grants given, demos loaded.

    demo/up.py            build what changed, start the rating, ranking and deliberation previews
                          in fresh homes, approve each mod, run each page's one-click demo and
                          replay its recorded agent answers, then print the links
    demo/up.py --stop     stop the previews
    demo/up.py --check    the same as a plain run, then stop; exits non-zero on any failure (CI)

Everything lives in $WATANE_DEMO (default ~/.cache/watane-demo): detached worktrees of each repo,
one watane home per preview. Your own checkouts are only fetched, never changed.
Set WATANE_DEMO_PREBUILT=1 to use the watane and watane-dev already on PATH (CI uses a release).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

COLLECTION = Path(__file__).resolve().parent.parent  # the watane-mods checkout
WATANE_REPO = Path(os.environ.get('WATANE_REPO', COLLECTION.parent / 'watane'))
WORK = Path(os.environ.get('WATANE_DEMO', Path.home() / '.cache/watane-demo'))
GITHUB = 'https://github.com/civic-tech-pioneer/'

# Repo -> ref. None is the default branch's head. The P12 mock stays at the ref the mods' CI pins:
# newer mocks carry a host WIT whose comments differ from attitudes' copy, and watane-dev then refuses
# the pair ("provider dependency differs"). Drop the pin once the two copies agree again.
REPOS = {
    'attitudes': None,
    'rating': None,
    'ranking': None,
    'deliberation': None,
    'system-one': None,
    'agentic-harness': '949037da583178af4e94df53125c97a0da9daca3',
}
# Folder -> the providers watane-dev must know there (folders under WORK/mods), as the mods' CI adds them.
PROVIDERS = {
    'attitudes': ['agentic-harness/mock'],
}
# Showcase mod -> its providers; each gets a preview.
SHOWCASES = {
    'rating': ['attitudes'],
    'ranking': ['attitudes'],
    'deliberation': ['attitudes', 'agentic-harness/mock', 'system-one/fake'],
}
DEMO_SPACE = {'rating': 'rating-demo', 'ranking': 'ranking-films-demo', 'deliberation': 'demo'}


def log(message):
    print(f'· {message}', flush=True)


def run(*args, cwd=None, env=None, check=True):
    done = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    if check and done.returncode:
        raise SystemExit(f'failed: {" ".join(map(str, args))}\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}')
    return done.stdout


def watane_dev(mod, *args):
    env = dict(os.environ, WATANE_HOME=str(WORK / f'home-{mod}'))
    out = run('watane-dev', *args, '--json', cwd=WORK / 'mods' / mod, env=env, check=False)
    lines = [line for line in out.strip().splitlines() if line.startswith('{')]
    reply = json.loads(lines[-1]) if lines else {'ok': False, 'errors': [out[-500:]]}
    if not reply.get('ok'):
        raise SystemExit(f'watane-dev {" ".join(args)} in {mod}: {json.dumps(reply)[:1500]}')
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


def worktree(repo, ref, into):
    """A detached worktree at ref (default: origin's default branch), reset on every run."""
    src = source(repo)
    run('git', '-C', src, 'fetch', '-q', 'origin')
    if ref is None:
        run('git', '-C', src, 'remote', 'set-head', 'origin', '-a', check=False)
        head = run('git', '-C', src, 'symbolic-ref', '-q', 'refs/remotes/origin/HEAD', check=False).strip()
        ref = head or 'origin/main'
    sha = run('git', '-C', src, 'rev-parse', ref + '^{commit}').strip()
    if not (into / '.git').exists():
        into.parent.mkdir(parents=True, exist_ok=True)
        run('git', '-C', src, 'worktree', 'prune')
        run('git', '-C', src, 'worktree', 'add', '-q', '--detach', '--force', into, sha)
    else:
        run('git', '-C', into, 'checkout', '-q', '--detach', '--force', sha)
        run('git', '-C', into, 'clean', '-q', '-fd', '-e', 'target', '-e', 'node_modules')
    return sha


def update_watane():
    if os.environ.get('WATANE_DEMO_PREBUILT'):
        log(f'watane from PATH: {run("watane-dev", "--version").strip()}')
        return
    sha = worktree('watane', 'origin/main', WORK / 'watane')
    stamp = WORK / 'watane.built'
    if stamp.exists() and stamp.read_text() == sha and shutil.which('watane-dev') and shutil.which('watane'):
        log(f'watane main {sha[:8]}: already installed')
        return
    log(f'watane main {sha[:8]}: building watane and watane-dev (a few minutes the first time)')
    env = dict(os.environ, CARGO_TARGET_DIR=str(WORK / 'watane-target'))
    for crate in ('host', 'dev'):
        run('cargo', 'install', '-q', '--locked', '--path', crate, cwd=WORK / 'watane', env=env)
    stamp.write_text(sha)


def update_mods():
    for repo, ref in REPOS.items():
        sha = worktree(repo, ref, WORK / 'mods' / repo)
        log(f'{repo} {sha[:8]}' + ('' if ref is None else ' (pinned)'))
    mock = WORK / 'mods/agentic-harness/mock/wit/world.wit'
    shutil.copy(mock, WORK / 'mods/attitudes/wit/deps/agent/world.wit')  # as the mods' CI does
    for folder, providers in PROVIDERS.items():
        for provider in providers:
            watane_dev(folder, 'add', str(WORK / 'mods' / provider))


# ------------------------------------------------------------------ previews

def stop_all():
    for mod in SHOWCASES:
        if (WORK / 'mods' / mod).exists():
            env = dict(os.environ, WATANE_HOME=str(WORK / f'home-{mod}'))
            run('watane-dev', 'serve', '--stop', '--json', cwd=WORK / 'mods' / mod, env=env, check=False)


def start(mod):
    home = WORK / f'home-{mod}'
    shutil.rmtree(home, ignore_errors=True)  # a fresh demo every run: seeding twice would duplicate it
    home.mkdir(parents=True)
    for provider in SHOWCASES[mod]:
        watane_dev(mod, 'add', str(WORK / 'mods' / provider))
    log(f'{mod}: building and serving')
    pages = watane_dev(mod, 'serve')['pages']
    return {page['local']: page['url'] for page in pages if page.get('url')}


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
        for row in self.ok('attitudes', 'api.roles', {'space': space}):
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
    click_demo(page, preview, space, 'Rate twelve ideas · demo', 'section:has-text("Recorded demo handoff") code')
    handoff = page.locator('section').filter(has_text='Recorded demo handoff').first
    items = [code.text_content() for code in handoff.locator('code').all()]
    links = [link.get_attribute('href') for link in handoff.locator('a[download]').all()]
    preview.ok('attitudes', 'owner.demo-space', {'space': space, 'enabled': True})
    root = WORK / 'mods/rating/ui-src/public'
    for link, item in zip(links, items):
        cassette = json.loads((root / link.lstrip('./')).read_text())
        preview.ok('attitudes', 'owner.replay', {'space': space, 'identity': cassette['identity'],
                                                'name': cassette['role'], 'item': item, 'value': cassette['answer']})
    return f'{len(items)} recorded ratings'


def seed_ranking(page, preview, space):
    # Since S284 the page replays its own recorded comparison (D13): no owner replay here.
    click_demo(page, preview, space, 'Rank fifteen films', '[role=status]:has-text("Recorded comparer")')
    return '1 recorded comparison (replayed by the page)'


def seed_deliberation(page, preview, space):
    click_demo(page, preview, space, 'Start demo', '.demo-preview [role=status] code')
    item = page.locator('.demo-preview [role=status] code').first.text_content()
    preview.ok('attitudes', 'owner.demo-space', {'space': space, 'enabled': True})
    for name in ('cassette', 'judge'):
        preview.replay(space, json.loads((WORK / f'mods/deliberation/ui/demo/{name}.json').read_text()), item)
    return 'proposer and judge replayed'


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
        stop_all()
        log('previews stopped')
        return
    check = '--check' in sys.argv
    WORK.mkdir(parents=True, exist_ok=True)
    update_watane()
    stop_all()
    update_mods()
    previews = {mod: Preview(mod, start(mod)) for mod in SHOWCASES}
    try:
        results = seed(previews)
    except BaseException:
        if check:
            stop_all()
        raise
    print()
    for mod, preview in previews.items():
        print(f'  {mod:<13} {preview.urls[mod]}   space "{DEMO_SPACE[mod]}": {results[mod]}')
        print(f'  {"":<13} {preview.urls["attitudes"]}   (its attitudes: grants, roles, records)')
    if check:
        stop_all()
        log('check passed; previews stopped')
    else:
        print('\n  Open a page, type its demo space into Space, and look. Stop with: demo/up.py --stop')


if __name__ == '__main__':
    main()
