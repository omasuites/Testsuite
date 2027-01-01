# Calling the e2e workflow from an image repo

The Images repo (and later Installer/Server) calls `e2e.yml` against the exact digest it just
built. This repo does not build, publish or promote images.

```yaml
jobs:
  e2e:
    needs: build            # job that outputs the pushed digest
    uses: omasuites/Testsuite/.github/workflows/e2e.yml@<full-commit-sha> # <version or branch>
    with:
      image: ghcr.io/omasuites/<image>@${{ needs.build.outputs.digest }}
      suites: smoke common
      # cosign_identity_regexp / cosign_oidc_issuer: needed by the common suite's signing scenario

  promote:
    needs: e2e              # :stable promotion is blocked unless e2e is green
```

## Rules

- **Pin by full commit SHA.** Renovate bumps it. No moving tag.
- **Pass a digest**, never a tag. Evidence belongs to that digest only. Run each variant
  separately; never reuse a result for another variant.
- **Gate `:stable` only** (recommended default). `:testing` publishes regardless, but a red or
  missing run stays visible and ages against the green-criteria SLA.
- **Coverage**: deep run of the base desktop nightly, nvidia/gaming/server boot+smoke rotation,
  all suites before stable.
- **Evidence**: the run's job summary (verdict, quarantine count and oldest age, slowest
  scenarios) plus the `e2e-<run id>` artifact (behave JSON, serial log, screenshots).
- **No retries** in the caller. Flake tolerance is expressed with a bounded `@quarantine` in
  this repo, with a linked issue.

These are the recommended options from the plan; the open decisions on gating, coverage and
pinning are still yours to confirm in the Images repo.
