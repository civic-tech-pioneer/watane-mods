# watane-mods: a collection of watane mods

Each top-level folder except `factory/` is one mod, its own git repository with its own remote;
this repository ignores them (`.gitignore`). `projects.toml` lists every project the factory works
on, watane included.

`factory/` is the one source of the pipeline: skills, agents and scripts. `factory/bin/sync.sh
<project>` copies them into that project's `.claude/`, to be committed there: a cloud session clones
only its project and loads no plugins (probes of 2026-11-20), so the copy is what it runs. Edit the
pipeline here, never in a project's copy, and sync each project after a change.

A cloud session can read this repository only if its routine lists it as a second source; it then
starts in `/home/user`, not in the project.
