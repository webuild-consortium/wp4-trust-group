# LoTL Producer and Validator

List of Trusted Lists (LoTL) producer and validator for the WP4 Trust Infrastructure. Generates an XML LoTL (XAdES Baseline B), a legacy JSON compatibility wrapper, and a compact JAdES Baseline B JWS with the TS 119 602 LoTE JSON as its attached payload.

**JSON (LoTE) note:** the unsigned JSON from `json_generator.py` follows the ETSI TS 119 602-1 `1960201` JSON schema root shape (see [Task 3 implementation profile](../../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md)). Before signing, `produce` validates it with `lote_validate.py` using the vendored official ETSI full schema (`tools/lotl/schemas/1960201_json_schema.json`) plus semantic checks. `LOTE_JSON_SCHEMA` can override the schema path; the local subset schema remains a fallback.

**Published participant LoTE XML:** `--validate-published` enforces TS 119 602 Annex A.2.1 structure (`ListOfTrustedEntities` root, non-empty non-placeholder `LOTETag`, `Name` as text), requires `SchemeInformationURI` and a `PointersToOtherLoTE` self-pointer matching the publication URL (issue #165), and runs the vendored `1960201_xsd_schema.xsd`. Annex D/E/F/G/I normative binding is JSON + JAdES; when a publisher sets `tl_url_json`, that URL must be JSON/JAdES. Optional hard gate for missing `tl_url_json`: `LOTL_REQUIRE_JSON_BINDING=1`.

**LoTL JSON (issues #174/#175):** the producer always emits explicit-scheme `SchemeTypeCommunityRules` and `PolicyOrLegalNotice`, and refuses to sign if the signing certificate Subject `O`/`C` do not match `SchemeOperatorName`/`SchemeTerritory`. `--check-expiry --lotl-json <url>` also validates those fields on the published compact LoTL.

## Quick Start

```bash
# 1) Create an ETSI-compliant signing certificate
python -m tools.lotl.create_signing_cert

# 2) Produce and sign LoTL compatibility JSON, compact JWS, and XML
python -m tools.lotl \
  --tl-entries-dir lotl/tl_entries/ \
  --output-dir lotl/ \
  --signing-key lotl/certs/lotl_signing_key.pem \
  --signing-cert lotl/certs/lotl_signing_cert.pem

# Or use environment variables for key/cert
export LOTL_SIGNING_KEY="$(cat lotl/certs/lotl_signing_key.pem)"
export LOTL_SIGNING_CERT="$(cat lotl/certs/lotl_signing_cert.pem)"
python -m tools.lotl --tl-entries-dir lotl/tl_entries/ --output-dir lotl/

# 3) Validate input entries only (no signing)
python -m tools.lotl --validate-only --tl-entries-dir lotl/tl_entries/
```

## Creating a Signing Certificate

The LoTL must be signed with an ETSI-compliant X.509 certificate. Use the provided command to generate a self-signed certificate:

```bash
# Create ETSI-compliant self-signed cert (default: lotl/certs/, Scheme Territory=EU)
python -m tools.lotl.create_signing_cert

# Custom scheme territory and operator name (must match LoTL scheme info)
python -m tools.lotl.create_signing_cert \
  --output-dir lotl/certs/ \
  --scheme-territory IT \
  --scheme-operator-name "Example TLP"

# Custom output filenames
python -m tools.lotl.create_signing_cert -o lotl/certs/ --key-file key.pem --cert-file cert.pem
```

This produces `lotl_signing_key.pem` and `lotl_signing_cert.pem` (or your chosen names) with:
- Subject DN: `C={territory}, O={operator_name}` (per ETSI TS 119 612 clause 5.7.1)
- KeyUsage: digitalSignature, nonRepudiation
- ExtendedKeyUsage: id-tsl-kp-tslSigning (0.4.0.2231.3.0)
- ECDSA P-256 (minimum 3 years usable key per ETSI TS 119 312)

## Configuration: LOTL_SIGNING_KEY and LOTL_SIGNING_CERT

Provide the signing key and certificate either via environment variables or CLI arguments:

**Option 1: Environment variables** (PEM content as string)
```bash
export LOTL_SIGNING_KEY=$(cat lotl/certs/lotl_signing_key.pem)
export LOTL_SIGNING_CERT=$(cat lotl/certs/lotl_signing_cert.pem)
python -m tools.lotl --tl-entries-dir lotl/tl_entries/ --output-dir lotl/
```

**Option 2: File paths** (recommended for local use)
```bash
python -m tools.lotl \
  --signing-key lotl/certs/lotl_signing_key.pem \
  --signing-cert lotl/certs/lotl_signing_cert.pem \
  --tl-entries-dir lotl/tl_entries/ \
  --output-dir lotl/
```

## Usage

```bash
# Produce LoTL (validates tl_entries first, then produces and signs)
python -m tools.lotl --tl-entries-dir lotl/tl_entries/ --output-dir lotl/

# With inline key/cert
python -m tools.lotl --signing-key key.pem --signing-cert cert.pem --tl-entries-dir lotl/tl_entries/ --output-dir lotl/

# Validate-only (for CI, no signing required). Fails if any trust_anchor is expired.
python -m tools.lotl --validate-only --tl-entries-dir lotl/tl_entries/

# Certificate expiry only (tl_entries, optional published LoTL, optional signing cert)
python -m tools.lotl --check-expiry --tl-entries-dir lotl/tl_entries/
python -m tools.lotl --check-expiry \
  --tl-entries-dir lotl/tl_entries/ \
  --lotl-json https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.json

# Fetch every published TL/LoTE pointed to by lotl/tl_entries and enforce
# the WP4/ETSI profile (enveloped-signature then exclusive C14N; compact
# JAdES Baseline B; list type URIs). Fails CI if a participant uses
# XPath Filter 2.0, an expired LoTE NextUpdate, or another profile violation.
python -m tools.lotl --validate-published --tl-entries-dir lotl/tl_entries/

# Verbose logging
python -m tools.lotl --log-level DEBUG ...
```

### EU DSS second opinion (optional CI)

Python `--validate-published` and the scheduled SUNET [`lol`](https://github.com/SUNET/vc) job (`.github/workflows/lotl-check.yml`) remain the primary gates. For an independent ETSI/DSS Simple Report on the same pilot trust model, use [`tools/dss-validate`](../dss-validate/) (Java 17, Maven) and the optional workflow [`.github/workflows/lotl-dss.yml`](../../.github/workflows/lotl-dss.yml):

| Check | Tool | Trust model |
|-------|------|-------------|
| Profile / XSD / LOTETag / self-pointer | `python -m tools.lotl --validate-published` | Per-entry `trust_anchor` PEM |
| Published LoTL integrity + pointer anchors | `lol` (`lotl-check.yml`) | Pinned `lotl-signing-cert.pem` + exported list anchors |
| XAdES/JAdES crypto indication (`TOTAL_PASSED`) | EU DSS (`lotl-dss.yml`) | Same PEM anchors — **not** the EU OJ LOTL |

DSS does not replace content/profile gates (placeholder `LOTETag`, missing self-pointer, empty scheme fields, sequence). Do not enable default EU TSL loading for pilot lists; they are not OJ-listed and would report `INDETERMINATE` despite valid crypto.

Key and certificate can be provided via `--signing-key` / `--signing-cert` or via environment variables `LOTL_SIGNING_KEY` and `LOTL_SIGNING_CERT`.

The GitHub Pages build verifies the signed JSON against `LOTL_SIGNING_CERT`,
then renders the corresponding public key, certificate fingerprint, and expiry
on the landing page. It also publishes `lotl-signing-cert.pem` and
`lotl-signing-public-key.pem`; the private key is never included. Independently
authenticate the fingerprint before trusting a downloaded certificate.

## Running Tests

```bash
env/bin/pytest tools/lotl/tests/ -v
env/bin/pytest tools/lotl/tests/ --cov=tools.lotl --cov-report=term-missing
```

See [lotl-automation-and-tl-integration.md](../../task4-trust-infrastructure-api/lotl-automation-and-tl-integration.md) for full specification.
