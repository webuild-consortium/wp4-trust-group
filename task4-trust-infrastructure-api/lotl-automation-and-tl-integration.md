# LoTL Publication and Trusted Lists Integration

The WP4 Trust Infrastructure requires an automated system for LoTL (List of Trusted Lists) publication. **This PR focuses on LoTL only**: WP4 produces and publishes the LoTL of the WP4 trust registry. Participants are encouraged to act as Trusted List Providers (TLPs), producing and publishing their own TLs; the WP4 LoTL references and aggregates those TLs by URL. This document defines the LoTL automation scope, following the ETSI standards and the ARF, as defined in [Task 3](../task3-x509-pki-etsi/).

### TL Types and Published TLs

Per the EUDIW trust model in [Trust Infrastructure Schema](../task2-trust-framework/trust-infrastructure-schema.md) **§3**, **PuB-EAA**, **national non-qualified EAA**, and **QEAA** are **different trusted lists** (different compilers, formats, and ETSI references). The `lotl/tl_entries/{tl_type}/` folder names below mirror that split. Normative technical detail remains in the [Task 3 implementation profile](../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md).

| TL type (folder) | Trusted List (Task 2) | Compiler | Expected list format | `referencedListTypeUri` in LoTL JSON (`tools/lotl/settings.py`) |
|------------------|----------------------|----------|----------------------|------------------------------------------------------------------|
| `pub-eaa-provider` | EU-level **PuB-EAA** Providers TL | European Commission | TS 119 602 Annex H (LoTE) / profile §7.3 | `http://uri.etsi.org/19602/LoTEType/EUPubEAAProvidersList` |
| `eaa-provider` | National **non-qualified EAA** Provider TL | Member State TLP | **TS 119 612** national trusted list (XML TSL; `Svctype/EAA`) | `http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric` |
| `qeaa-provider` | National **QTSP** TL for **QEAA** Providers | Member State TLP | **TS 119 612** national trusted list (XML TSL; Article 22 eIDAS; `Svctype/EAA/Q`) | `http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric` |
| `pid-provider` | EU PID Providers List | EC | Profile §7.1 | `…/LoTEType/EUPIDProvidersList` |
| `wallet-provider` | EU Wallet Providers List | EC | Profile §7.2 | `…/LoTEType/EUWalletProvidersList` |
| `wrpac-provider` | EU WRPAC Providers List | EC | Profile | `…/LoTEType/EUWRPACProvidersList` |
| `wrprc-provider` | EU WRPRC Providers List | EC | Profile | `…/LoTEType/EUWRPRCProvidersList` |
| `ebwoid-issuer` | Pilot **EBWOID** Providers List | WP4 / PID-EBWOID WG | [EBWOID provider profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md) | `…/LoTEType/EUEBWOIDProvidersList` (WE BUILD extension; not in TS 119 602 v1.1.1) |
| `ebwoid-provider` | Registrars / registers (`EURegistrarsAndRegistersList`) | Per Task 3 / ARF | Profile | `…/LoTEType/EURegistrarsAndRegistersList` |

The folder name **`ebwoid-provider` is a WE BUILD pipeline label**. It maps to ETSI **`EURegistrarsAndRegistersList`** (TS 119 602 Annex I) for **registrar/register discovery**. It is **not** a list of EBWOID issuers.

**`ebwoid-issuer`** is the planned folder for the pilot EBWOID Providers LoTE ([profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md)). The type URI is a WE BUILD extension. The folder is **not** created in this change, and `tools/lotl/settings.py` does not yet list it in `VALID_TL_TYPES`. Eight providers are already listed on the operational pilot list. EBWOID remains a QEAA or PuB-EAA; the legal issuance path is still `qeaa-provider` / `pub-eaa-provider`. EBW Wallet Providers share **`wallet-provider` / `EUWalletProvidersList`** with EUDI Wallet Providers. See [EBW trust framework](../task2-trust-framework/european-business-wallet-trust-framework.md).

**`wallet-provider` is a separate LoTE.** Wallet providers are listed in the Wallet Providers List (`EUWalletProvidersList`, TS 119 602 Annex E, [profile](../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md) §7.2), not in the LoTL itself. As for every other type, the LoTL only references the URL of the list that the TLP publishes. That list carries the Annex E `ServiceUniqueIdentifier` extension; profile §7.2 says where its value comes from.

For **PuB-EAA**, **`referencedListTypeUri` is Annex H / `EUPubEAAProvidersList`**. For **non-qualified EAA** and **QEAA**, the pointer URI is the same national **TS 119 612** `TSLType/EUgeneric`; consumers disambiguate by **ServiceTypeIdentifier** (`Svctype/EAA` vs `Svctype/EAA/Q`), not by reusing the Pub-EAA LoTE type. CI **must** validate each `tl_url` against the applicable format (LoTE JSON/XML vs TS 119 612 XML).

## Process Overview

```mermaid
flowchart TB
    subgraph pr [PR Flow]
        P1[Participant adds lotl/tl_entries/tl_type/participant.json]
        P2[CI: fetch TL, validate signature with trust_anchor, validate schema]
        P3{Merge?}
    end

    subgraph merge [On Merge]
        M1[Scan lotl/tl_entries/]
        M2[Generate LoTL]
        M3[Sign LoTL]
        M4[Publish to GitHub Pages]
    end

    P1 --> P2
    P2 --> P3
    P3 -->|Yes| M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
```

## Solution Overview

This PR focuses on **LoTL automation** and **TL integration** (as per the model above):

1. **List of Trusted Lists (LoTL) generation and signing** — Produces and publishes the WP4 LoTL, referencing TLs supplied by participant TLPs (by URL). TLPs publish their own TLs; the LoTL references them.
2. **Publication** — Publishes the LoTL to GitHub Pages.

### Integration of Participant TLPs

- **Trusted List Providers (TLPs)**: Participants act as TLPs by adding a `lotl/tl_entries/{tl_type}/{participant_id}.json` file via PR. Each file contains the TL URL and the participant's X.509 certificate (trust anchor) to validate the TL. CI validates the TL on PR; on merge, the LoTL is updated and published.

## Functional Requirements

### 1. Out of Scope (see `registry-validation` branch)

- **Entity Registration Validation Tool** — Defined in `registry-validation`
- **Single-entity onboarding** — `onboarding/` directories, entity files, file naming, entity file format
- **Registry integration** — Registry query API, entity lookup
- **Baseline TL generation** — Entity-specific TLs (wrpac-provider, wrprc-provider, pid-provider, wallet-provider, etc.) from onboarding data
- **GitHub Workflow for PR Validation** — Schema validation, test platforms, certificate provisioning

### 2. Directory Structure

**Folder hierarchy**:

```
lotl/
├── tl_entries/
│   ├── wrpac-provider/
│   │   └── {participant_id}.json
│   ├── wrprc-provider/
│   │   └── {participant_id}.json
│   ├── pub-eaa-provider/
│   │   └── {participant_id}.json
│   ├── pid-provider/
│   │   └── {participant_id}.json
│   ├── qeaa-provider/
│   │   └── {participant_id}.json
│   ├── eaa-provider/
│   │   └── {participant_id}.json
│   ├── wallet-provider/
│   │   └── {participant_id}.json
│   ├── ebwoid-issuer/          # planned; not in VALID_TL_TYPES yet
│   │   └── {participant_id}.json
│   └── ebwoid-provider/
│       └── {participant_id}.json
├── list_of_trusted_lists.xml
├── list_of_trusted_lists.json
└── list_of_trusted_lists.jws
```

- **`lotl/`** — Root directory for LoTL input data and output. LoTL producer writes `list_of_trusted_lists.{xml,json,jws}` here.
- **`lotl/tl_entries/`** — One subfolder per TL type (see [TL Types and Published TLs](#tl-types-and-published-tls)). Each subfolder holds TL entry files for that TL type.
- **`lotl/tl_entries/{tl_type}/`** — Contains one JSON file per participant TLP. File name: `{participant_id}.json` (e.g. `acme.json`, `example-corp.json`).

### 3. TL Entry File Format

Each `{participant_id}.json` file MUST contain:

| Field | Required | Description |
|-------|----------|-------------|
| `tl_url` | Yes | URL of the TL (JSON or XML; at least one format) |
| `tl_url_xml` | No | URL of the TL in XML format (if different from `tl_url`) |
| `tl_url_json` | No | URL of the TL in JSON format (if different from `tl_url`) |
| `trust_anchor` | Yes | X.509 certificate in PEM format — participant public key used to validate the TL signature |
| `metadata` | No | Additional metadata per TL type (e.g. operator name, country) |

**Example** (`lotl/tl_entries/pid-provider/example-tlp.json`):
```json
{
  "tl_url": "https://example.com/pid_providers.json",
  "tl_url_xml": "https://example.com/pid_providers.xml",
  "trust_anchor": "-----BEGIN CERTIFICATE-----\nMIIB...\n-----END CERTIFICATE-----",
  "metadata": {
    "operator_name": "Example TLP",
    "country": "IT"
  }
}
```

#### 3.1 Metadata per TL Type

The `metadata` field in the base entry format is generic (`operator_name`, `country`). Different TL types benefit from different fields; the table below defines the required and optional metadata per `tl_type`. CI validates only the base schema; per-type metadata semantics are informative unless a per-type sub-schema is added later.

| TL type | Required metadata | Optional metadata | Notes |
|---------|-------------------|-------------------|-------|
| `pid-provider` | `operator_name`, `country` | `scheme_territory`, `scheme_operator_name` | `country` = ISO 3166-1 alpha-2 |
| `wallet-provider` | `operator_name`, `country` | — | Same as LoTL scheme territory when EC-compiled |
| `wrpac-provider` | `operator_name`, `country` | — | Access CA trust anchor territory |
| `wrprc-provider` | `operator_name`, `country` | — | Registration Certificate Provider territory |
| `pub-eaa-provider` | `operator_name`, `country` | — | EC-compiled; `country` = MS notifying |
| `qeaa-provider` | `operator_name`, `country` | — | MS TLP; `country` = MS territory |
| `eaa-provider` | `operator_name`, `country` | — | MS TLP; `country` = MS territory |
| `ebwoid-issuer` | `operator_name`, `country` | — | Pilot EBWOID Providers list (planned folder) |
| `ebwoid-provider` | `operator_name`, `country` | `registry_uri` | Registrars/Registers list |

**Example TL entry for `qeaa-provider` (Member State QTSP TL):**

```json
{
  "tl_url": "https://tsp.difi.no/national-qtsp-list.json",
  "tl_url_xml": "https://tsp.difi.no/national-qtsp-list.xml",
  "trust_anchor": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "metadata": {
    "operator_name": "Norwegian Digitalisation Agency",
    "country": "NO",
    "scheme_territory": "NO"
  }
}
```

#### 3.2 Examples per TL Type

The base entry example in §3 covers `pid-provider`. Concrete examples for other TL types follow.

**`lotl/tl_entries/wallet-provider/ec.json`:**

```json
{
  "tl_url": "https://ec.europa.eu/digital-building-blocks/wallet-providers/list.json",
  "tl_url_xml": "https://ec.europa.eu/digital-building-blocks/wallet-providers/list.xml",
  "trust_anchor": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "metadata": {
    "operator_name": "European Commission",
    "country": "EU"
  }
}
```

**`lotl/tl_entries/wrpac-provider/ms-access-ca.json`:**

```json
{
  "tl_url": "https://access-ca.example.gov/tsl/wrpac-providers.json",
  "trust_anchor": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "metadata": {
    "operator_name": "National Access CA Authority",
    "country": "DE"
  }
}
```

**`lotl/tl_entries/ebwoid-provider/ms-registry.json`:**

```json
{
  "tl_url": "https://registry.example.gov/registrars-and-registers.json",
  "trust_anchor": "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----",
  "metadata": {
    "operator_name": "Member State Registry Authority",
    "country": "IT",
    "registry_uri": "https://registry.example.gov/api"
  }
}
```

#### 3.3 ETSI Schema per TL Type

Signature validation with `trust_anchor` is implemented today. Per-type ETSI schema validation is **planned** — the table maps each `tl_type` to the ETSI standard and schema source that CI should enforce once the validator is extended (see §6.1).

| `tl_type` | ETSI Standard | Schema source | CI validation |
|-----------|---------------|---------------|---------------|
| `pid-provider` | TS 119 602 Annex D | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |
| `wallet-provider` | TS 119 602 Annex E | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |
| `pub-eaa-provider` | TS 119 602 Annex H | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |
| `qeaa-provider` | TS 119 612 (national QTSP TL) | https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd | [ ] Planned |
| `eaa-provider` | TS 119 612 (national EAA TSL) | https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd | [ ] Planned |
| `wrpac-provider` | TS 119 602 Annex F | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |
| `wrprc-provider` | TS 119 602 Annex G | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |
| `ebwoid-issuer` | TS 119 602 structure; LoTE type is a WE BUILD extension | [EBWOID provider profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md) | [ ] Planned |
| `ebwoid-provider` | TS 119 602 Annex I | https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities | [ ] Planned |

### 4. LoTL Producer and Signer

**Location**: `tools/lotl/` (see [tools/lotl/README.md](../tools/lotl/README.md))

**Data Collection** (inputs):
- **From `lotl/tl_entries/`**: Scan all `lotl/tl_entries/{tl_type}/*.json` files; parse each entry to obtain TL URL(s) and metadata. The LoTL references these TLs by URL; TLPs publish their own TLs.

**Structure**:
```
tools/lotl/
├── __init__.py
├── cli.py
├── create_signing_cert.py   # ETSI-compliant self-signed cert generator
├── producer.py
├── collector.py
├── validator.py
├── tl_entry.py
├── json_generator.py
├── xml_generator.py
├── xades_signer.py
├── jades_signer.py
├── settings.py
├── schemas/tl_entry.json
├── README.md
└── tests/
```

**Requirements**:
- Standalone Python program with CLI
- Scan `tl_entries/`; generate LoTL referencing participant TLs by URL
- Output LoTL in XML, legacy JSON, and compact JWS formats per the [Task 3 implementation profile](../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md). The compact JWS carries the TS 119 602-1 `1960201` JSON binding (`{"LoTE": ...}`) as its attached payload.
- Sign using XAdES Baseline B (XML) and compact JAdES Baseline B JWS (JSON payload) per [Task 3](../task3-x509-pki-etsi/). Preserve the existing `.json` compatibility endpoint.
- **Sequence number**: Increment on each publication
- **Error handling**: On signing failure, exit non-zero; on TLP URL unreachable, log and optionally skip or fail

**CLI Interface**:
```bash
# Produce LoTL (validates tl_entries first, then produces and signs). Key/cert from env or inline:
python -m tools.lotl --tl-entries-dir lotl/tl_entries/ --output-dir lotl/
# With inline key/cert:
python -m tools.lotl --signing-key key.pem --signing-cert cert.pem --tl-entries-dir lotl/tl_entries/ --output-dir lotl/
# Validate-only (for CI): no signing required; fails if any trust_anchor is expired
python -m tools.lotl --validate-only --tl-entries-dir lotl/tl_entries/
# Expiry check of entries plus a published LoTL (signing x5c and pointer certs)
python -m tools.lotl --check-expiry --tl-entries-dir lotl/tl_entries/ --lotl-json https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.json
```

- **LoTL is signed**: XAdES Baseline B (XML) and compact JAdES Baseline B (JWS payload).
- **Validation is part of produce**: produce validates tl_entries first; on failure, produce fails.
- **Key/cert**: use `--signing-key` / `--signing-cert` if provided, else `os.environ.get("LOTL_SIGNING_KEY")` and or `os.environ.get("LOTL_SIGNING_CERT")`.
- **Logging**: Eloquent INFO and DEBUG logging to stderr. Use `--log-level DEBUG` or `LOTL_LOG_LEVEL=DEBUG` for verbose output.

**Testing**: pytest required, minimum 90% code coverage. See [Running Tests](#51-running-tests).

#### 4.1 Signing Certificate Creation and Configuration

The LoTL signing certificate must comply with ETSI TS 119 612 clause 5.7.1 (Subject DN, KeyUsage, ExtendedKeyUsage id-tsl-kp-tslSigning, BasicConstraints CA=false, SubjectKeyIdentifier). Use the provided command to create a self-signed, ETSI-compliant certificate:

```bash
# Create cert (default: lotl/certs/, Scheme Territory=EU)
python -m tools.lotl.create_signing_cert

# Custom scheme territory and operator name (must match LoTL scheme info)
python -m tools.lotl.create_signing_cert \
  --output-dir lotl/certs/ \
  --scheme-territory IT \
  --scheme-operator-name "Example TLP"
```

**Configuration of LOTL_SIGNING_KEY and LOTL_SIGNING_CERT**:

| Method | Example |
|--------|---------|
| Environment variables | `export LOTL_SIGNING_KEY=$(cat lotl/certs/lotl_signing_key.pem)`<br>`export LOTL_SIGNING_CERT=$(cat lotl/certs/lotl_signing_cert.pem)` |
| CLI arguments | `python -m tools.lotl --signing-key lotl/certs/lotl_signing_key.pem --signing-cert lotl/certs/lotl_signing_cert.pem ...` |

Full workflow example:
```bash
# 1. Create certificate
python -m tools.lotl.create_signing_cert -o lotl/certs/ -t EU -n "WP4 Trust Group"

# 2. Produce LoTL using env vars
export LOTL_SIGNING_KEY=$(cat lotl/certs/lotl_signing_key.pem)
export LOTL_SIGNING_CERT=$(cat lotl/certs/lotl_signing_cert.pem)
python -m tools.lotl --tl-entries-dir lotl/tl_entries/ --output-dir lotl/

# Or using file paths
python -m tools.lotl --signing-key lotl/certs/lotl_signing_key.pem --signing-cert lotl/certs/lotl_signing_cert.pem \
  --tl-entries-dir lotl/tl_entries/ --output-dir lotl/
```

### 5. TL Entry Validation

**Location**: `tools/lotl/`

**Purpose**: Validation is part of the produce flow. When producing LoTL:
1. Validate all tl_entry files first (schema, required fields, PEM format)
2. On success: collect entries, generate LoTL, sign LoTL
3. On failure: produce exits non-zero

For CI (PR validation without producing): `python -m tools.lotl --validate-only --tl-entries-dir lotl/tl_entries/` (no signing required). Validation includes certificate expiry: an expired or not-yet-valid `trust_anchor` fails the PR. The produce path also rejects an expired LoTL signing certificate.

### 5.1 Running Tests

From the project root, using the project virtualenv:

```bash
# Run all LoTL tests
env/bin/pytest tools/lotl/tests/ -v

# Run with coverage report
env/bin/pytest tools/lotl/tests/ --cov=tools.lotl --cov-report=term-missing

# Run a specific test file
env/bin/pytest tools/lotl/tests/test_producer.py -v
```

**Prerequisites**: Install dev dependencies with `pip install -r requirements-dev.txt` (or use the project `env/`).

### 6. CI Workflows

#### 6.0 LoTL CI (tests)

**Location**: `.github/workflows/lotl-ci.yml`

**Trigger**: Push or pull_request to `main`/`develop` when files under `lotl/`, `tools/lotl/`, or `requirements-dev.txt` change.

**Steps**: Install deps, run `pytest tools/lotl/tests/` with coverage.

#### 6.1 PR Validation (tl-entry.json)

**Location**: `.github/workflows/tl-entry-validation.yml`

**Trigger**: PRs that add or modify files under `lotl/tl_entries/`

**Steps**:
1. For each new or modified `lotl/tl_entries/{tl_type}/*.json`:
   - Parse the file; validate against the TL entry JSON schema (required fields: `tl_url`, `trust_anchor`)
   - Reject the entry if `trust_anchor` cannot be parsed or is expired / not yet valid
   - Fetch the TL from `tl_url` (or `tl_url_json`/`tl_url_xml`)
   - Validate the TL signature using the provided `trust_anchor` (X.509 certificate)
   - Validate the TL against the ETSI schema for that TL type (per [Task 3 implementation profile](../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md))
2. If all validations pass: PR is mergeable
3. If any validation fails: CI fails; PR cannot be merged

#### 6.1a Scheduled LoTL certificate expiry

**Location**: `.github/workflows/lotl-cert-expiry.yml`

**Trigger**: Daily at 06:00 UTC, and `workflow_dispatch`.

**Steps**: `python -m tools.lotl --check-expiry --tl-entries-dir lotl/tl_entries/ --lotl-json https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.json`

The job fails if any `trust_anchor` in the repository, the published LoTL signing certificate (`x5c`), or any LoTL pointer certificate is expired or not yet valid. This catches certificates that expire after merge.

#### 6.2 LoTL Update on Merge

**Location**: `.github/workflows/lotl-update.yml`

**Trigger Conditions**:
- On merge to `main` branch (when `lotl/tl_entries/` changes)
- Manual trigger via workflow_dispatch

**Workflow Steps**:

1. **Load TL Entries**:
   - Scan `lotl/tl_entries/{tl_type}/*.json` for all valid entries
   - Parse each file to obtain TL URL(s) and metadata
   - Fail the PR or publish job if any `trust_anchor` or the LoTL signing certificate is expired

2. **Generate and Sign LoTL**:
   - Execute LoTL producer with `--tl-entries-dir` and `--output-dir`
   - Output: `lotl/list_of_trusted_lists.{xml,json,jws}` (signed)

3. **Commit and Push** (if changes):
   - Compare generated LoTL with current `lotl/`; commit only if diff exists
   - Commit LoTL to repository
   - Push to `main` branch
   - Create git tag for version tracking (e.g. `lotl-v{sequence}`)

4. **Publish to GitHub Pages**:
   - Copy the LoTL (XML, compatibility JSON, and compact JWS) to the `gh-pages` branch
   - [OPTIONAL] Set proper MIME types: `application/vnd.etsi.tsl+xml` (XML) or `application/json`/`application/vnd.etsi.lote+json` (JSON)
     - Note: The Task 3 implementation profile specifies MIME types for TL distribution; GitHub Pages does not support custom MIME type configuration. This is a platform limitation.
   - Build the GitHub Pages landing page from **`lotl/pages/index.html`**, displaying the verified LoTL signer public key, certificate SHA-256 fingerprint and expiry. Publish the public certificate and public key as `lotl-signing-cert.pem` and `lotl-signing-public-key.pem`; never publish the private key. Consumers must authenticate the fingerprint independently before trusting the certificate.
   - Sync the entire **`lotl/pages/assets/`** tree to **`assets/`** on `gh-pages` (vendored WE BUILD `custom.css`, Fracktif/slick fonts, Bootstrap bundle, logos, favicon). The site does not load CSS or images from webuildconsortium.eu. Consortium portal links (Newsletter, Partner Portal, Privacy, etc.) remain absolute URLs.

**LoTL publication URL** (GitHub Pages, `gh-pages` branch):

| Format | Absolute URL |
|--------|--------------|
| Compatibility JSON | `https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.json` |
| Compact JAdES JWS | `https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.jws` |
| XML | `https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.xml` |

The `gh-pages` branch is an empty branch used solely for LoTL publication. Enable GitHub Pages in the repository settings (Source: `gh-pages` branch) to serve these URLs.

### 7. Configuration Management

**Location**: `tools/lotl/settings.py`

**Requirements**:
- Centralized configuration in `settings.py` (no hardcoded constants)
- Support environment variable overrides
- Configuration sections:
  - **TL entries**: Path to `tl_entries/` directory
  - **Output paths**: `lotl/`
  - **Signing**: Certificate paths, private key (from env), algorithm
  - **Sequence number**: Persist or derive from git tag

**Example Structure**:
```python
# LoTL root directory
LOTL_DIR = 'lotl/'

# TL entries directory (folder-per-TL-type)
TL_ENTRIES_DIR = 'lotl/tl_entries/'

# Output directory for LoTL
LOTL_OUTPUT_DIR = 'lotl/'

# Signing (certificate paths, private key from env)
SIGNING_CERT_PATH = 'certs/lotl_signing.pem'
# Private key via env: LOTL_SIGNING_KEY
```

## Acceptance Criteria

- [ ] TL entry format: one JSON file per participant per TL type in `lotl/tl_entries/{tl_type}/{participant_id}.json`
- [ ] Each TL entry contains `tl_url` and `trust_anchor` (X.509 PEM) for TL signature validation
- [ ] TL entry validator: fetches TL, validates signature with trust anchor, validates against ETSI schema
- [ ] PR validation: CI runs tl-entry validator on changed files; PR mergeable only when all pass
- [ ] LoTL producer generates signed LoTL in XML (XAdES), compatibility JSON, and compact JAdES JWS formats
- [ ] LoTL references participant TLs by URL (from tl_entries)
- [ ] LoTL producer includes unit and integration tests using pytest (minimum 90% code coverage)
- [ ] On merge: CI updates LoTL, signs it, publishes to GitHub Pages
- [ ] All Python code uses `settings.py` for configuration (no hardcoded constants)
- [ ] Directory `lotl/` with `tl_entries/` created
- [ ] Private keys for signature operations stored in GitHub Secrets and provided via environment variables

## Additional Context

### WE BUILD-Specific Practical Documentation

- **TLP participation**: Participants add `lotl/tl_entries/{tl_type}/{participant_id}.json` via PR. Human reviewers ensure only WE BUILD participants are included.
- **Functional flow**: PR with tl-entry → CI validates (fetch TL, verify signature with trust anchor, validate schema) → merge → CI updates LoTL, signs, publishes to GitHub Pages.

### Workflow Example

1. Participant creates PR adding `lotl/tl_entries/pid-provider/my-org.json` with `tl_url`, `trust_anchor` (PEM), and optional `metadata`
2. CI fetches the TL from `tl_url`, validates the signature using `trust_anchor`, validates against ETSI schema
3. If valid: PR is mergeable; human review and merge
4. On merge: CI scans `tl_entries/`, generates LoTL referencing all valid TLs, signs it, publishes to GitHub Pages

## Dependencies

- [Task 3](../task3-x509-pki-etsi/) documentation (LoTL generation and signing specifications)
- [Task 3 implementation profile](../task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md) (schema references, ETSI standards)
- JSON schema for TL entry format (`lotl/tl_entries/{tl_type}/*.json`) — to be defined in `schemas/` or equivalent
- [eIDAS validation tests](https://eidas.ec.europa.eu/efda/validation-tests) — reference for TL validation (LOTL-2, TL-21, TL-22, TL-23)
