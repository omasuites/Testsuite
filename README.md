# Testsuite

Deep end-to-end tests for omasuites images: behave (Gherkin) scenarios run against a real
booted image in QEMU/OVMF, driven over SSH. Modelled on
[projectbluefin/testsuite](https://github.com/projectbluefin/testsuite); architecture adopted,
content written fresh.

Unit, property and fuzz tests stay in the Images, Installer, Common and Server repos. This repo
only proves that a booted digest works.

## Runbook

Requires `just` and `uv`. `just` is the only entry point.

```sh
just unit                       # harness unit tests, no VM
just lint                       # ruff + parse every .feature
sudo just provision <image>     # pull image, bootc install --composefs-backend to build/disk.img
just e2e smoke                  # boot build/disk.img, run tests/smoke, account results
```

CI: `.github/workflows/e2e.yml` is a reusable workflow (`image`, `suites` inputs).
`manual.yml` dispatches it by hand. `ci.yml` runs lint and unit tests on PRs.

## Layout

```text
tests/<suite>/features/   behave scenarios, steps, environment.py
tests/shared/             SSH, QEMU/OVMF, provisioning, tags, result accounting
tests/unit/               pytest tests for the harness itself
```

## Honest red

- A run with zero passed scenarios is red. All-skipped never passes.
- Missing `TESTSUITE_DISK`/`TESTSUITE_KEY` aborts the run. There is no skip-to-green path.
- Tags: `@future @pending @hardware_blocked` are excluded and never count as coverage.
  `@quarantine @informational` run, and their failures do not block.
- Quarantine needs a linked issue and a bounded window (max 30 days). An expired or incomplete
  quarantine turns the run red:
  `@quarantine @issue:omasuites/Images/12 @since:2027-01-01 @expires:2027-01-31`
- The job summary reports quarantine count, oldest age and the slowest scenarios.
- There are no implicit retries.

## Dependencies

Renovate owns every version: GitHub Actions (SHA-pinned), `uv.lock`, `.python-version`, runner
image, and the `uv` version (annotated `# renovate:` comments). Do not bump by hand.
