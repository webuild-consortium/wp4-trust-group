# DSS validate (EU DSS XAdES/JAdES)

Thin Maven CLI around [esig/dss](https://github.com/esig/dss) for validating pilot LoTL/LoTE signatures against **explicit PEM trust anchors**.

This is an independent crypto second opinion next to Python `--validate-published` and SUNET `lol`. It does **not** load the EU OJ LOTL: pilot lists are not signed under that trust model, so default DSS TSL loading would yield `INDETERMINATE` even when crypto is fine.

## Requirements

- Java 17+
- Maven 3.9+

## Build

```bash
cd tools/dss-validate
mvn -q -DskipTests package
```

Produces `target/dss-validate-1.0.0-SNAPSHOT.jar` (shaded, runnable).

## Usage

```bash
java -jar target/dss-validate-1.0.0-SNAPSHOT.jar \
  --signed-file /path/to/list_of_trusted_lists.xml \
  --trust-anchors /path/to/lotl-signing-cert.pem \
  --require-indication TOTAL_PASSED \
  --report-dir ./dss-reports
```

Environment variables (overridden by CLI flags when both are set for the same value via CLI):

| Variable | Meaning |
|----------|---------|
| `DSS_SIGNED_FILE` | Signed XML, compact JWS, or JAdES JSON |
| `DSS_TRUST_ANCHORS` | PEM file with one or more trust-anchor certificates |
| `DSS_REQUIRE_INDICATION` | Default `TOTAL_PASSED` |
| `DSS_REPORT_DIR` | Optional output directory for Simple Report XML + summary JSON |

Exit code `0` only when every detected signature matches the required indication.

## Trust model (WP4 pilot)

- LoTL: pin `lotl-signing-cert.pem` (SHA256 fingerprint gated in `.github/workflows/lotl-check.yml` / `lotl-dss.yml`)
- Participant LoTEs: each entry’s `trust_anchor` PEM from `lotl/tl_entries/**/*.json`

Do **not** configure OJ keystore / EU LOTL URLs for this tool in CI.

## CI

Optional scheduled / `workflow_dispatch` job: [`.github/workflows/lotl-dss.yml`](../../.github/workflows/lotl-dss.yml).

1. Builds this module (Temurin 17 + Maven cache)
2. Fetches published LoTL XML + JWS and pins `lotl-signing-cert.pem` to `LOTL_SIGNING_CERT_SHA256`
3. Runs DSS on LoTL XML/JWS
4. Fetches an allowlist of IDunion LoTEs (PID / Wallet / WRPAC) via `fetch_entry.py` and validates each with that entry’s `trust_anchor`
5. Uploads Simple Report XML + summary JSON as artifacts

The job uses `continue-on-error: true` so participant-list issues do not block the rest of CI until the signal is stable. It does not replace `--validate-published`, `lol`, or Trust Inspector content/profile checks — see [`tools/lotl/README.md`](../lotl/README.md) and Task 7 README.
