# watane-mods: a collection of watane mods

`VISION.md` is the vision of the collection as a whole; each project's own vision is governed by it.

Each top-level folder except `factory/`, `demo/` and `initiatives/` is one mod, its own git repository with its own remote;
this repository ignores them (`.gitignore`). `projects.toml` lists every project the factory works
on, watane included.

`factory/` is the one source of the pipeline (`factory/README.md`): agents, scripts and CI that
`factory/bin/sync.sh` copies into each project. Its skills (deputy, decompose, foreman, spec-*) and the
spec scripts live in the personal plugin `github.com/mboogerd/claude-plugin`; sync.sh copies them from
a checkout of it (`PLUGIN`, default a sibling of this repo). Edit the pipeline here, never in a project's copy,
then sync each project and commit there. `factory/bin/adopt.sh` sets a new project up.

Every mod's page starts in Drift, the watane house style: `ui/drift.css` from `watane-dev new`
(watane `dev/template/ui/drift.css`, spec F-LOOK-1 to F-LOOK-4). A mod made before it moves to
Drift when its look next changes. Reference: the "watane Drift" design system artifact.

`initiatives/` holds one ledger per initiative that spans projects, written only by the decompose skill
(the plugin's `decompose`, a Mac-only user skill like the deputy; charters in `projects.toml`).

`demo/up.py` is the one command for the integrated demo: the watane app (a driver build from main, or
the branch `DEMO_REFS=watane=<branch>` names) with every mod of the collection installed (agentic harness
with its unchecked Claude Code provider, attitudes, rating, ranking, deliberation, triage, system-one,
blog-based). The first run sets a kept home up once (`~/.cache/watane-demo/home`): each mod approved,
each one-click demo loaded, your Claude Code chosen, the role profiles saved and allowed to attitudes,
deliberation's live demo approved and triage's demo board rated, ranked and tested. Later runs only
start the app, reinstall a mod whose source moved, and drive an app already running without a restart;
`--fresh` starts over. The judge key is the one step left to the human (the key in the vault, its route in the gateway). The
`demo` workflow runs it every night (`--check`, always fresh).