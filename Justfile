# Only entry point. CI calls these recipes; do not duplicate their logic in workflows.
set shell := ["bash", "-euo", "pipefail", "-c"]
export PYTHONPATH := "tests"

default:
    @just --list

# Install locked dependencies
sync:
    uv sync --locked

# Harness unit tests (no VM needed)
unit: sync
    uv run pytest

# Lint Python and parse every feature file (all tags, including @pending/@future)
lint: sync
    uv run ruff check .
    uv run ruff format --check .
    for dir in tests/*/features; do uv run behave --dry-run --no-summary --tags='~@__none__' "$dir" >/dev/null; done

# Pull the image and install it to a bootable disk in build/ (needs root, podman, loop devices)
provision image: sync
    uv run python -m shared.provision {{image}} build

# Run one suite against the provisioned disk; exit status comes from shared.accounting
e2e suite: sync
    rm -rf artifacts/{{suite}}
    mkdir -p artifacts/{{suite}}
    TESTSUITE_DISK=build/disk.img TESTSUITE_KEY=build/id_ed25519 \
      TESTSUITE_ARTIFACTS=artifacts/{{suite}} \
      uv run behave tests/{{suite}}/features -f json.pretty -o artifacts/{{suite}}/results.json || true
    uv run python -m shared.accounting artifacts/{{suite}}/results.json | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"

# Print the upstream projectbluefin/testsuite report body since <base> (default: head of the first report)
upstream-report base="4075a2f": sync
    uv run python -m shared.upstream_report {{base}}
