# AGENTS.md

- Deep VM e2e only. Unit/property/fuzz tests belong in the image repos, not here.
- `Justfile` is the only entry point. Workflows call `just`; they do not hold logic.
- No fake green: never add a skip or default that lets a run pass without a booted image.
- Clean reimplementation only. projectbluefin/testsuite has no LICENSE: do not copy its code,
  feature files or workflow YAML.
- GUI assertions are SSH + `hyprctl -j` + grim. No AT-SPI/dogtail.
- Pin actions by SHA with a version comment. Versions are Renovate-managed.
- Commits and PR titles use conventional prefixes (`feat:`, `fix:`, `ci:`, `docs:`, `test:`).
- Run `just lint` and `just unit` before pushing.
