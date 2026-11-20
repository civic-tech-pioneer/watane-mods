# watane-mods: a collection of watane mods

Each top-level folder except `factory/` and `.claude-plugin/` is one mod, its own git repository
with its own remote; this repository ignores them (`.gitignore`). `projects.toml` lists every
project the factory works on, watane included.

`factory/` is a Claude Code plugin, published by this repository as the marketplace `watane-mods`.
Each project enables it in its own `.claude/settings.json`, so it also loads in a cloud session,
which clones only that project. Rules a foreman needs belong in the plugin or in the project,
never here: a cloud session never sees this file.
