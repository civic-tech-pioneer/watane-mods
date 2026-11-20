# watane-mods: a collection of watane mods

Each top-level folder except `factory/` is one mod, its own git repository with its own remote;
this repository ignores them (`.gitignore`). `projects.toml` lists every project the factory works
on, watane included.

`factory/` is the one source of the pipeline (`factory/README.md`): the product owner, linked as
the user skill `~/.claude/skills/po`, and the foreman, agents, scripts and CI that
`factory/bin/sync.sh` copies into each project. Edit the pipeline here, never in a project's copy,
then sync each project and commit there. `factory/bin/adopt.sh` sets a new project up.
