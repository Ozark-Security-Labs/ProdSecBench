# Suite Tiers and Release Operations

ProdSecBench separates public reproducibility from official-score integrity.

## Directory layout

Recommended layout:

```text
tasks/
  public-smoke/      # tiny harness checks, always public
  public-dev/        # local/community development, public but unofficial
  retired/           # former official tasks after retirement
sealed/              # never committed to public git
  official/YYYY-QN/  # active official task pack
  fresh/YYYY-MM-DD/  # fresh canary pack
```

The public repository should not contain `sealed/` task artifacts.

## Suite versioning

Use immutable suite IDs:

```text
public-smoke-v0.1.0
public-dev-v0.2.0
sealed-official-2026-q3
fresh-canary-2026-08-15
```

Every official run should record the exact suite IDs used.

## Sealed pack handling

A sealed pack should include:

- task artifacts
- expected findings
- contamination probes
- suite manifest
- SHA-256 checksums
- reviewer signoff metadata

Access should be limited to trusted maintainers or a hosted evaluator. If encrypted local packs are used, decryption keys must not be committed to the repository.

## Fresh generation cadence

Recommended cadence:

- monthly small fresh-canary packs for internal monitoring
- quarterly official suite updates
- annual retirement of old official tasks into `tasks/retired/`

Fresh tasks should be generated after relevant model cutoff windows when possible and should use unique scenario seeds.

## Retirement

Retired tasks may be published with answer keys after they no longer affect official rankings. Retired tasks are useful for transparency and community regression, but should be assumed contaminated after publication.
