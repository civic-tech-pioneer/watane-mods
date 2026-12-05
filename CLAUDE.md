# watane-mods: a collection of watane mods

Each top-level folder except `factory/` is one mod, its own git repository with its own remote;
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

`demo/up.py` is the one command for the integrated demo: the watane app from main (a driver build)
on a fresh home with every mod of the collection installed (agentic harness with its unchecked Claude
Code provider, attitudes, rating, ranking, deliberation, triage, system-one, blog-based), each mod
approved and each one-click demo loaded with its recorded agent answers. The `demo` workflow runs it
every night (`--check`).
