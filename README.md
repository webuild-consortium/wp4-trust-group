# WP4 Trust Group

Public resources shared within the WE BUILD WP4 Trust Infrastructure group

The Trust Registry Infrastructure group is dedicated to establishing the framework for trust evaluation and management within digital Wallet ecosystems, in compliance but not limited to the model defined by European regulation (910/2014 as amended by Regulation (EU) 2024/1183).  

The group develops an implementation of the trust model based on a trusted third party (Trusted Lists), producing a Trust Framework and a demo trust infrastructure.

The group aims to create a comprehensive infrastructure of trust that supports seamless interactions among diverse entities. 

## LoTL Publication

The **List of Trusted Lists (LoTL)** for the WP4 Trust Infrastructure is published at:

**[https://webuild-consortium.github.io/wp4-trust-group/](https://webuild-consortium.github.io/wp4-trust-group/)**

| File | Standard and document type | Parser to use |
|------|----------------------------|---------------|
| [list_of_trusted_lists.json](https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.json) | Legacy compatibility JSON wrapper around the TS 119 602 LoTL; the top-level `signature` member is outside the ETSI JSON schema | Existing compatibility consumer |
| [list_of_trusted_lists.jws](https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.jws) | Compact JAdES Baseline B JWS; its attached payload is the TS 119 602 LoTL (`LoTEType` `.../EUListOfTrustedLists`) | Verify as compact JAdES, then parse the payload with a TS 119 602 LoTE parser |
| [list_of_trusted_lists.xml](https://webuild-consortium.github.io/wp4-trust-group/list_of_trusted_lists.xml) | ETSI TS 119 612 `TrustServiceStatusList` (`TSLType` `.../TSLType/EUlistofthelists`) | TS 119 612 TSL parser |

The `.json` endpoint is retained unchanged for existing consumers. For a schema-conformant TS 119 602 LoTL, use the `.jws` endpoint: it is a three-part compact JWS whose payload is the LoTE JSON. The `.xml` file follows a different standard and document type, not a second serialization of the TS 119 602 list. Its pointers include both TS 119 612 TSLs and TS 119 602 `TrustedEntitiesList` documents; parse each referenced document according to its own type.

During the **WE BUILD MVP (pilot) phase**, the WP4 Trust Infrastructure group acts as **Ecosystem Authority** and **Trusted List Provider** for all participating entities. The LoTL is the trust anchor in the ETSI TS 119 612 model: it references the Trusted Lists for PID Providers, Wallet Providers, and other entity types, enabling Wallet Units and Relying Parties to validate certificates and trust anchors. In the production phase (MVP+), the European Commission and Member State TLPs take over these roles. Registration, notification, and publication responsibilities are described in the [Trust Infrastructure Schema](task2-trust-framework/trust-infrastructure-schema.md). 

**Documentation (by reference)** — automation, contribution, and local tooling:

- **[LoTL automation and TL integration](task4-trust-infrastructure-api/lotl-automation-and-tl-integration.md)** — End-to-end specification: participant Trusted List Providers add `lotl/tl_entries/{tl_type}/{participant_id}.json` via pull request; CI fetches each referenced TL, validates its signature with the supplied trust anchor, and checks ETSI schema; on merge, the signed LoTL is regenerated and published to GitHub Pages. Also covers directory layout, GitHub Actions workflows, published URLs, and acceptance criteria.
- **[LoTL producer and validator (`tools/lotl`)](tools/lotl/README.md)** — Running the Python producer locally: validating `tl_entries`, generating and signing `list_of_trusted_lists.{json,jws,xml}`, LoTL signing certificate creation, CLI options, and tests.
- **[EUDI Trusted Lists Inspector](task7-testing-validation/README.md#eudi-trusted-lists-inspector)** — Open-source audit/debug tool for LoTL, LoTE, and Trusted Lists ([trust-inspector.credimi.io](https://trust-inspector.credimi.io/)).

To **consume** the published LoTL and participant Trusted Lists in verification flows, see [Trusted List discovery and consumption](task1-use-cases/subtask1-2-trust-registry/trusted-list-discovery-consumption.md).

## Entities Registration

**To register as a TL/LoTE-listed entity in the pilot**, see **[Onboarding to the Trusted Lists](task1-use-cases/subtask1-1-onboarding/trusted-lists-onboarding.md)** (IDunion console).

Since **Relying Parties** are not listed in TLs/LoTEs, use the **[Wallet Relying Party Registry Onboarding](task1-use-cases/subtask1-1-onboarding/relying-party-registry-onboarding.md)** guide (Raidiam sandbox) for the pilot. The normative use case is [UC-01 Relying Party Onboarding](task1-use-cases/subtask1-1-onboarding/relying_party_onboarding.md).

## Tasks

```mermaid
gantt
    title WP4 Trust Group Project Schedule
    dateFormat YYYY-MM-DD
    section Task 1
    Definition of the Use cases :active, task1, 2025-09-25, 2026-01-31
    section Task 2
    Definition of the Trust Framework      :active, task2, 2025-10-25, 2026-06-25
    section Task 3
    X.509 PKI with ETSI alignments :task3, 2025-11-25, 2026-04-25
    section Task 4
    Trust Infrastructure API and features  :active, task4, 2025-10-25, 2026-09-25
    Trust list and deploy (4.1)            :active, task4_1, 2025-10-25, 2026-03-25
    RFC (4.2)                             :task4_2, 2026-01-25, 2026-04-25
    Onboarding API (4.3)                  :task4_3, 2026-06-25, 2026-09-25
    section Task 5
    Participants' Certificates and Policies :task5, 2026-01-01, 2026-07-30
    Data model (5.1)                      :task5_1, 2026-01-01, 2026-03-31
    Trust evaluation methods (5.2) :task5_2, 2026-03-01, 2026-07-30
    section Task 6
    Wallet Instance Conformance/Interop :task6, 2026-02-01, 2026-10-30
    section Task 7
    Testing and Validation :task7, 2026-06-01, 2026-12-31
```

## Directory structure

Deliverables and published trust data (task folders and LoTL). Tooling, CI, and reference material live elsewhere in the repository.

```
wp4-trust-group/
├── lotl/                              # List of Trusted Lists (LoTL) — published trust anchor
│   ├── tl_entries/                    # Participant TL entries (one JSON per TLP, by TL type)
│   │   ├── pid-provider/
│   │   ├── wallet-provider/
│   │   ├── wrpac-provider/
│   │   ├── wrprc-provider/
│   │   ├── eaa-provider/
│   │   ├── qeaa-provider/
│   │   ├── pub-eaa-provider/
│   │   └── ebwoid-provider/
│   └── pages/                         # GitHub Pages landing page
├── task1-use-cases/                   # Use cases: onboarding and trust evaluation
│   ├── subtask1-1-onboarding/
│   └── subtask1-2-trust-registry/
├── task2-trust-framework/             # Trust framework models, matrices, schemas
├── task3-x509-pki-etsi/               # X.509 PKI and ETSI Trusted List implementation profile
├── task4-trust-infrastructure-api/    # Trust infrastructure and onboarding APIs
│   ├── trust-infrastructure-api/
│   └── onboarding-api/
├── task5-participants-certificates-policies/  # TS5 registry API and data formats
├── task5-participants-policies/       # Participant certificates, policies, trust marks
├── task6-wallet-conformance-interop/  # Wallet conformance and interoperability
└── task7-testing-validation/          # Testing and validation
```

## Terms and definitions

A single **[Consolidated Terms and Entity Definitions](task1-use-cases/terms-and-entities.md)** document collects all acronyms, key terminology, entity definitions, WEBUILD-specific entities (Trust Infrastructure Responsible Group), MVP/MVP+ definitions, and policy terms used across WP4 Trust Group deliverables. RACI definitions and matrices are kept in the onboarding documents ([Base Onboarding Framework](task1-use-cases/subtask1-1-onboarding/onboarding-base.md#raci-matrix) and each use case doc). For policy discovery and trust verification from the wallet perspective (WRPRC/WRPAC, Trusted Lists, Registry, entitlement validation), see **[EUDI Wallet Trust and Entitlement Discovery](task2-trust-framework/eudi-wallet-trust-and-entitlement-discovery.md)**.

## Reading paths by scope

Reading paths group documents by the questions or problems they address. Each path lists documents with their purpose and link.

### Who/what are we talking about? — Terminology and entity definitions

- **[Consolidated Terms and Entity Definitions](task1-use-cases/terms-and-entities.md)** — Single source for acronyms, key terminology, entity types, WEBUILD-specific entities (Trust Infrastructure Responsible Group), MVP/MVP+ definitions, and policy terms.
- **[Entities Involved](task2-trust-framework/entities-involved.md)** — Description of entities participating in trust evaluation, the trust registry, and trust infrastructure (aligned with the EUDIW ARF).
- **[European Business Wallet trust framework](task2-trust-framework/european-business-wallet-trust-framework.md)** — EBW vs EUDI Wallet: owner identification data (EBWOID), LoTE mapping, trust evaluation, and WP4 task split.

### How do participants join the ecosystem? — Onboarding and registration

- **[Onboarding to the Trusted Lists (MVP)](task1-use-cases/subtask1-1-onboarding/trusted-lists-onboarding.md)** — **Start here for TL/LoTE registration in the pilot**: step-by-step guide (IDunion console) for Wallet Providers, PID/EAA Providers, Access CAs, and Registration Certificate Providers; includes a table distinguishing TL-listed entities from Relying Parties.
- **[Wallet Relying Party Registry Onboarding (MVP)](task1-use-cases/subtask1-1-onboarding/relying-party-registry-onboarding.md)** — **Start here for RP registration in the pilot**: Raidiam EUDI Trust Registry Sandbox (WRPAC issuance and `GET /wrp` discovery).
- **[Base Onboarding Framework](task1-use-cases/subtask1-1-onboarding/onboarding-base.md)** — Common framework: MVP/MVP+ definitions, Member State requirements, RACI matrix; references use-case-specific documents.
- **[Relying Party Onboarding (UC-01)](task1-use-cases/subtask1-1-onboarding/relying_party_onboarding.md)** — RP registration use case (National Register — not TL/LoTE-listed), policy acceptance, certificate validation, access control setup.
- **[PID / EAA Provider Onboarding](task1-use-cases/subtask1-1-onboarding/pid_eaa_provider_onboarding.md)** — PID/Attestation Provider registration, attestation type declaration, access/registration certificate issuance, trust anchor publication, notification to Commission.
- **[Wallet Provider Onboarding](task1-use-cases/subtask1-1-onboarding/wallet-provider-onboarding.md)** — Wallet Provider registration, wallet instance attestation, security compliance, trust establishment (EUDI Wallet or European Business Wallet).
- **[WRPAC/WRPRC Authority Onboarding (UC-04)](task1-use-cases/subtask1-1-onboarding/wrpac-wrprc-authority-onboarding.md)** — Access CA and Registration Certificate Provider onboarding.
- **[Onboarding API](task4-trust-infrastructure-api/onboarding-api/README.md)** — API for participant registration, certificate management, policy management, compliance and audits.

### How does the trust infrastructure work? — Registration, notification, Trusted Lists

- **[Trust Infrastructure Schema](task2-trust-framework/trust-infrastructure-schema.md)** — Schema and processes for registration/onboarding, notification, and Trusted List publication; responsibilities matrix (Registrar vs. EC vs. MS TLP).
- **[Trusted List Registration Trust Evaluation Matrix](task2-trust-framework/trusted-list-registration-trust-evaluation-matrix.md)** — Requirements matrix for trusted lists, participant registration, and trust evaluation derived from EUDI Wallet ARF Annex 2.
- **[European Business Wallet trust framework](task2-trust-framework/european-business-wallet-trust-framework.md)** — How EBW Providers, EBWOID issuers, and EBW Units map onto the schema (shared `EUWalletProvidersList`; pilot EBWOID issuer list; `ebwoid-provider` = registrars list).

### How do participants verify each other’s trustworthiness? — Trust evaluation use cases

- **[Trust Evaluation Base](task1-use-cases/subtask1-2-trust-registry/trust-evaluation-base.md)** — Trust sources, ARF requirement mapping, common terminology for trust evaluation.
- **[Wallet Unit evaluates Credential Issuer](task1-use-cases/subtask1-2-trust-registry/wallet-unit-evaluates-credential-issuer.md)** — Wallet Unit verifies PID/Attestation Provider before requesting PID or attestation.
- **[Credential Issuer evaluates Wallet Unit](task1-use-cases/subtask1-2-trust-registry/credential-issuer-evaluates-wallet-unit.md)** — PID/Attestation Provider verifies WIA and KA (WUA) before issuing credentials.
- **[Wallet Unit evaluates Relying Party](task1-use-cases/subtask1-2-trust-registry/wallet-unit-evaluates-relying-party.md)** — Wallet Unit verifies RP before presentation.
- **[Relying Party Intermediary (UC-RPI-01)](task1-use-cases/subtask1-2-trust-registry/relying-party-intermediary-use-case.md)** — Intermediary presents on behalf of another RP; Wallet authenticates the intermediary WRPAC (`Reg_34a`) and displays only the intermediated RP (`RPI_07`).
- **[Relying Party evaluates presented credentials](task1-use-cases/subtask1-2-trust-registry/relying-party-evaluates-credentials.md)** — RP validates PID and attestation signatures using Trusted Lists.
- **[Trusted List discovery and consumption](task1-use-cases/subtask1-2-trust-registry/trusted-list-discovery-consumption.md)** — How to obtain and use LoTL and Trusted Lists for validation.
- **[European Business Wallet trust evaluation (UC-TE-07)](task1-use-cases/subtask1-2-trust-registry/european-business-wallet-trust-evaluation.md)** — Overlay of UC-TE-02–06 when the wallet is an EBW and the core identity is EBWOID.
- **[Relying Party Verification Guide](task2-trust-framework/relying-party-verification-guide.md)** — 5-minute guide for verifier developers: when to accept or reject a presented PID or attestation, using the WEBUILD LoTL; production differences.

### How does the wallet discover and verify trust? — Wallet (holder) perspective

- **[EUDI Wallet Trust and Entitlement Discovery](task2-trust-framework/eudi-wallet-trust-and-entitlement-discovery.md)** — Policy discovery and trust verification from the wallet perspective: WRPRC/WRPAC discovery, Trusted List validation, Registry lookup, entitlement and attribute validation (ARF RPRC_21, RPA_*).
- **[RP Intermediary OpenID4VP Technical Report](task2-trust-framework/rp-intermediary-openid4vp-technical-report.md)** — Non-normative protocol report: `verifier_info`, WRPAC/WRPRC exposure, intermediary detection (ARF Topic 52, ETSI TS 119 472-2).

### What are the policy approaches (additive vs. subtractive)? — Authentication, authorization, trust marks

- **[Authentication Authorization Policy Framework](task2-trust-framework/authentication-authorization-policy-framework.md)** — Distinction between authentication and authorization, additive/subtractive principles, federated trust mark use cases.
- **[Policy Approaches Definition](task5-participants-policies/policy-approaches-definition.md)** — Additive vs. subtractive policy models, zero-trust, EUDIW/ARF alignment, OpenID Federation trust mark integration, attribute/credential classification.
- **[Entity and Service Taxonomy](task5-participants-policies/entity-service-taxonomy.md)** — Two-layer taxonomy: EU entitlements (Layer 1) and domestic activity codes (Layer 2).
- **[Trust Mark Semantics Implementation](task5-participants-policies/trust-mark-semantics-implementation.md)** — Implementation guidance for trust mark semantics for Credential Issuers and Relying Parties.
- **[Embedded Disclosure Policies](task5-participants-policies/embedded-disclosure-policies-implementation.md)** — Implementation guidance for disclosure policies embedded in presentation requests.

### What credentials exist and who may issue them? — Credential catalogues and issuer constraints

- **[Credential Catalogue](task2-trust-framework/credential-catalogue.md)** — Catalogue of attributes and attestation schemes (ARF Section 5.5, CIR 2025/1569).
- **[Credential Catalog Service](task4-trust-infrastructure-api/credential-catalog-service.md)** — weBuild Credential Catalog at [registry.siros.org](https://registry.siros.org) (TS11 catalogue of attestation schemes).
- **[Credential Catalog and Issuer Constraints](task2-trust-framework/credential-catalog-and-issuer-constraints.md)** — Overview and index linking credential catalogues and Trusted List extensions for issuer constraints.
- **[Trusted List Extensions for Credential Issuers](task3-x509-pki-etsi/trusted-list-extensions-credential-issuers.md)** — Configuring which Credential Issuers are authorised to issue specific attestation types via Trusted List extensions.

### How are Trusted Lists implemented? — ETSI Trusted Lists and X.509 PKI

- **[ETSI Trusted Lists Implementation Profile](task3-x509-pki-etsi/etsi_trusted_lists_implementation_profile.md)** — Implementation profile for ETSI TS 119 612 and TS 119 602: signing, distribution, XML/JSON formats, examples.
- **[LoTL automation and TL integration](task4-trust-infrastructure-api/lotl-automation-and-tl-integration.md)** — WP4 List of Trusted Lists on GitHub Pages: participant `tl_entries` pull requests, CI validation, signed LoTL regeneration, and publication (see also [tools/lotl](tools/lotl/README.md)).
- **[EAA Provider Identity Verification (chaining and LoTL)](task2-trust-framework/eaa-provider-identity-verification-chaining-LoTL.md)** — How EAA provider identity is verified via LoTL/TL chaining and X.509 path validation.
- **[ETSI Identifier Handling](task3-x509-pki-etsi/etsi-identifier-handling.md)** — Handling of VAT, LEI, and other business identifiers in ETSI profiles, trusted lists, and certificates.

### What certificates exist and what policies apply? — Participant certificates and ETSI policy

- **[Relying Party Access Certificate](task5-participants-policies/relying_party_access_certificate.md)** — WRPRC/WRPAC (access certificate) for Relying Parties.
- **[Relying Party Registration Certificate](task5-participants-policies/relying_party_registration_certificate.md)** — Registration certificate for Relying Parties.
- **[EAA Provider Access Certificate](task5-participants-policies/eaa_provider_access_certificate.md)** — Access certificate for Attestation Providers.
- **[EAA Provider Registration Certificate](task5-participants-policies/eaa_provider_registration_certificate.md)** — Registration certificate for Attestation Providers.
- **[PID Provider Access Certificate](task5-participants-policies/pid_provider_access_certificate.md)** — Access certificate for PID Providers.
- **[Certificate Profiles (ETSI TS 119 412-6)](task3-x509-pki-etsi/certificate-profiles-pid-wallet-eaa-qeaa-psbeaa-providers-etsi-ts-119-412-6.md)** — Sign/seal certificate profiles for PID, Wallet, EAA, QEAA, and PuB-EAA providers.
- **[ETSI Policy Enumeration](task5-participants-policies/etsi-policy-enumeration.md)** — Enumeration of ETSI policy identifiers and mechanisms for the trust framework.
- **[ETSI Policy Evaluation](task5-participants-policies/etsi-policy-evaluation.md)** — How ETSI specifications apply in additive/subtractive policy evaluation.

### How to consume or expose trust via APIs? — Trust Infrastructure and Onboarding APIs

- **[Trust Infrastructure API](task4-trust-infrastructure-api/trust-infrastructure-api/README.md)** — Exposes endpoints for trust management (publishing and querying Trusted List entries and trust anchors), trust evaluation (validating access certificates and registration certificates against Trusted Lists), trust policies (managing and querying trust policy configurations), and monitoring and reporting (observability for trust infrastructure operations). Aligns with [EC TS02](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts2-notification-publication-provider-information.md) for provider notification and publication.
- **[Onboarding API](task4-trust-infrastructure-api/onboarding-api/README.md)** — Exposes endpoints for participant registration (submitting registration requests and identification data per [EC TS06](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts6-common-set-of-rp-information-to-be-registered.md)), certificate management (Access Certificate and Registration Certificate issuance and lifecycle), policy management (attaching and querying entitlement and policy data), and compliance and audit (verification of registered data and audit trail access). Registry APIs follow [EC TS05](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts5-common-formats-and-api-for-rp-registration-information.md); [ETSI EN 319 486](https://portal.etsi.org/webapp/WorkProgram/Report_WorkItem.asp?WKI_ID=74933) (upcoming) will standardize these formats.
- **[Credential Catalog Service](task4-trust-infrastructure-api/credential-catalog-service.md)** — TS11 catalogue of attestation schemes at [registry.siros.org](https://registry.siros.org) (credential type discovery and interoperability).

### How do wallets conform and interoperate? — Conformance and testing

- **[Task 6: Wallet Conformance/Interop](task6-wallet-conformance-interop/README.md)** — Conformance areas (trust, certificates, policy, APIs), interoperability (protocols, formats, cryptography), testing frameworks, certification.
- **[Task 7: Testing and Validation](task7-testing-validation/README.md)** — Component and integration testing, test strategy and tooling, including the [EUDI Trusted Lists Inspector](task7-testing-validation/README.md#eudi-trusted-lists-inspector) (`trust-inspector.credimi.io`).

## References

### Community Regulations

- **eIDAS Regulation (EU) No 910/2014** - Regulation on electronic identification and trust services
  - [Official Document](https://eur-lex.europa.eu/eli/reg/2014/910/oj)
- **Regulation (EU) 2024/1183** - Amending Regulation (EU) No 910/2014
  - [Official Document](https://eur-lex.europa.eu/eli/reg/2024/1183/oj)
- **Proposal COM(2025) 838** - European Business Wallets (procedure 2025/0358(COD)); WP4 pilots EBW on the EUDI trust infrastructure until the Regulation and implementing acts exist
  - [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52025PC0838)
  - [Council general approach ST 7659/26](https://data.consilium.europa.eu/doc/document/ST-7659-2026-INIT/en/pdf) (9 June 2026)
  - WP4 interpretation: [EBW trust framework](task2-trust-framework/european-business-wallet-trust-framework.md)
- **CIR (EU) 2025/848** - Commission Implementing Regulation on the registration of wallet-relying parties
  - [Official Document](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32025R0848)
- **CIR (EU) 2026/1730** - Amending CIR 2025/848 (standards, intermediary–RP association, certificate profiles, automated WRPRC issuance)
  - [Official Document](https://eur-lex.europa.eu/eli/reg_impl/2026/1730/oj)
- **CIR 2025/2164** - Commission Implementing Regulation (trusted lists context; referenced by ARF v3.0.0 for ETSI TS 119 612)
  - [Official Document](https://eur-lex.europa.eu/eli/dec_impl/2025/2164/oj)
- **CIR (EU) 2025/1569** - Commission Implementing Regulation on catalogue of attributes and catalogue of attestation schemes (Articles 7–8)
  - [Official Document](https://eur-lex.europa.eu/eli/reg_impl/2025/1569/oj)
- **Commission Implementing Decision (EU) 2015/1505** - Rules for authenticating EUMS trusted lists (implemented by ETSI TS 119 615)
  - [Official Document](https://eur-lex.europa.eu/eli/dec_impl/2015/1505/oj)
- **Further Implementing Acts** (ARF v3.0.0): CIR 2025/2527 (qualified certificates for website authentication), 2025/2530 (qualified trust service providers), 2025/2531 (qualified electronic ledgers), 2025/2532 (qualified electronic archiving services).

### Standards

- **ETSI TS 119 612** (v2.4.1) - Electronic Signatures and Trust Infrastructures (ESI); Trusted Lists
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119600_119699/119612/02.04.01_60/ts_119612v020401p.pdf)
  - [XSD Schema](https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd)
  - [SIE XSD Schema (ListOfTrustedLists)](https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_sie_xsd.xsd)
- **ETSI TS 119 602** (v01.01.01) - Electronic Signatures and Trust Infrastructures (ESI); **Lists of trusted entities; Data model**. Trusted lists in other formats (JSON, XML, CBOR, ASN.1)
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119600_119699/119602/01.01.01_60/ts_119602v010101p.pdf)
- **ETSI TS 119 615** (v01.03.01) - Procedures for using and interpreting EUMS national trusted lists (consumption/validation of LoTL and national trusted lists; implements CID 2015/1505)
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119600_119699/119615/01.03.01_60/ts_119615v010301p.pdf)
- **ETSI TS 119 411-8** (v01.01.01) - Access Certificate Policy for EUDI Wallet Relying Parties (access certificate issuance per ARF Reg_11).
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119400_119499/11941108/01.01.01_60/ts_11941108v010101p.pdf)
- **ETSI EN 319 411-1** (v1.4.1, 2023-10) - Certificate policy requirements (NCP); Access Certificate Authorities SHALL comply with at least this for ARF Reg_11. CIR 2025/848 Annex IV/V mandates this version.
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/31941101/01.04.01_60/en_31941101v010401p.pdf)
- **ETSI TS 119 475** (v1.2.1) - Relying party attributes supporting EUDI Wallet User's authorisation decisions (Relying Party Attributes)
  - [Official Document (ETSI TS 119 475 v1.2.1)](https://www.etsi.org/deliver/etsi_ts/119400_119499/119475/01.02.01_60/ts_119475v010201p.pdf)
- **ETSI TS 119 412-6** (v1.1.1) - Electronic Signatures and Trust Infrastructures (ESI); Certificate Profiles; Part 6: Certificate profile requirements for PID, Wallet, EAA, QEAA, and PSBEAA providers
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119400_119499/11941206/01.01.01_60/ts_11941206v010101p.pdf)
- **ETSI TS 119 472-2** (v1.1.1) - Electronic Signatures and Trust Infrastructures (ESI); Profiles for Electronic Attestation of Attributes; Part 2: Profiles for EAA/PID Presentations to Relying Party
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119400_119499/11947202/01.01.01_60/ts_11947202v010101p.pdf)
- **ETSI TS 119 472-3** (v1.1.1) - Electronic Signatures and Trust Infrastructures (ESI); Profiles for Electronic Attestation of Attributes; Part 3: Profiles for issuance of EAA or PID
  - [Final](https://www.etsi.org/deliver/etsi_ts/119400_119499/11947203/01.01.01_60/ts_11947203v010101p.pdf)
- **ETSI EN 319 412-1** (V1.6.1) - Certificate Profiles; Part 1: Overview and common data structures (identifier semantics for organizationIdentifier, serialNumber)
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/31941201/01.06.01_60/en_31941201v010601p.pdf)
- **ETSI EN 319 412-2** - Certificate Profiles; Part 2: Certificate profile for certificates issued to natural persons
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/31941202/01.02.01_60/en_31941202v010201p.pdf)
- **ETSI EN 319 412-3** - Certificate Profiles; Part 3: Certificate profile for certificates issued to legal persons
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/31941203/01.02.01_60/en_31941203v010201p.pdf)
- **ETSI EN 319 411-2** - Policy and security requirements for TSPs issuing certificates; Part 2: Requirements for Qualified Certificate Issuers
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/31941102/01.01.01_60/en_31941102v010101p.pdf)
- **ETSI EN 319 401** - General Policy Requirements for Trust Service Providers
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319400_319499/319401/01.01.01_60/en_319401v010101p.pdf)
- **ETSI TS 119 461** - Policy and security requirements for identity proofing of natural persons (registration identity verification)
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119400_119499/119461/01.02.01_60/ts_119461v010201p.pdf)

In addition to the above, this project is developed in constant alignment with **EUDI Architecture and Reference Framework (ARF) v3.0.0** specifications, adopting LoTE terminology and including core regulatory frameworks (Reg_10/10a/33/34/34a, RPRC_09/13 SHALL, RPA_02/RPA_04, RPI_07), and access certificate and trusted list standards.

### Additional Standards and Drafts

- **OpenID Federation 1.0** - [Final Specification](https://openid.net/specs/openid-federation-1_0.html)
- **OpenID Federation Wallet Architectures 1.0** - [Draft](https://openid.net/specs/openid-federation-wallet-1_0.html)

### European Commission Technical Specifications

These documents may receive further updates and should be reconsidered in future milestones.

- **EC TS02 v0.9** (2025-04) - Specification of systems enabling the notification and subsequent publication of Provider information
  - [Official Document](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts2-notification-publication-provider-information.md)
- **EC TS03 V1.5** — Wallet Unit Attestation (WIA and KA; aligned with ARF v3.0.0 Topic 9)
  - [Official Document](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts3-wallet-unit-attestation.md)
- **EC TS05 V1.0** (2025-06) - Common Formats and API for Relying Party Registration Information (upcoming ETSI TS)
  - [Official Document](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts5-common-formats-and-api-for-rp-registration-information.md)
- **EC TS06 v1.0** (2025-06) - Common set of Relying Party information to be registered
  - [Official Document](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts6-common-set-of-rp-information-to-be-registered.md)
- **EC TS11** - Interfaces and formats for catalogue of attributes and catalogue of attestation schemes
  - [Official Document](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts11-interfaces-and-formats-for-catalogue-of-attributes-and-catalogue-of-schemes.md)

### Security Guidelines

- **ENISA EUCC Guidelines Cryptography v.2** (2025-05) - European Union Common Criteria-based Cryptography Guidelines
  - Reference: CIR (EU) 2024/2981, CIR (EU) 2024/482

#### Dependencies

- **ETSI TS 119 182-1** - JAdES digital signatures; Part 1: Building blocks and JAdES baseline signatures (WRPRC JWT/CWT signing)
  - [Official Document](https://www.etsi.org/deliver/etsi_ts/119100_119199/11918201/01.02.01_60/ts_11918201v010201p.pdf)
- **ETSI EN 319 132-1** - XAdES digital signatures; Part 1: Building blocks and XAdES baseline signatures (Trusted List XML signing)
  - [Official Document](https://www.etsi.org/deliver/etsi_en/319100_319199/31913201/01.03.01_60/en_31913201v010301p.pdf)
- **IETF RFC 5280** - Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile
- **IETF RFC 5914** - Trust Anchor Format
- **IETF RFC 5646** - Tags for Identifying Languages (WRPRC language codes)
- **IETF RFC 7519** - JSON Web Token (JWT)
- **IETF RFC 8392** - CBOR Web Token (CWT)
- **W3C XML Digital Signature** - XML Signature Syntax and Processing Version 1.1
  - [Official Specification](https://www.w3.org/TR/xmldsig-core1/)
- **W3C XML Schema** - XML Schema Definition Language
  - [Part 1: Structures](https://www.w3.org/TR/xmlschema-1/)
  - [Part 2: Datatypes](https://www.w3.org/TR/xmlschema-2/)

## Getting Started

1. Clone the repository.
2. Review the task directories for specific implementation details.
3. Check the references directory for relevant standards and specifications.
4. Follow the contributing guidelines for any modifications.

### Contributing

We welcome contributions from all collaborators.

- Open issues for bugs, improvements, or questions.
- Submit pull requests following the repository structure.
- Use discussions (if enabled) for ideas and proposals.

By contributing, you agree to follow the project's coding and documentation guidelines above.

## Contact

For questions and discussions, please use the GitHub Issues or Discussions section of this repository.

## Licensing

Licensed to the WE BUILD Consortium under the consortium agreements. The WE BUILD Consortium licenses this file to you under the Apache License, Version 2.0 (the "License"); you may not use these files except in compliance with the License.

Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.

## Funding

Co-funded by the European Union

The project is co-funded by the European Union. However, the views and opinions expressed are those of the author(s) only and do not necessarily reflect those of the European Union or the granting authority. Neither the European Union nor the granting authority can be held responsible.
