# Sealed Suites

Sealed suites keep active official benchmark artifacts out of public git while preserving reproducibility and integrity checks.

MVP commands:

```bash
export PRODSECBENCH_SEAL_PASSPHRASE='change-me'
prodsecbench seal-suite tasks/public-dev dist/public-dev.psbpack --suite-id public-dev-test
prodsecbench inspect-pack dist/public-dev.manifest.json
prodsecbench verify-sealed-pack dist/public-dev.psbpack dist/public-dev.manifest.json
prodsecbench unpack-sealed-pack dist/public-dev.psbpack /tmp/prodsecbench-suite
```

The MVP pack format is passphrase-protected and hash-verified. It is operational confidentiality and tamper evidence, not magical DRM: once an evaluator decrypts a pack locally, raw tasks exist on that machine. Hosted evaluation remains the stronger approach for official leaderboard runs.

Never commit active decrypted sealed suites, private passphrases, private manifests, or answer-key material intended for active leaderboard use.
