# Task 2: Trust Framework

This task defines the conceptual trust framework for the WP4 Trust Infrastructure, providing the models, policies and criteria used to evaluate and manage trust in the digital Wallet ecosystem.

## Folder contents

- **`README.md`** – High‑level overview of the trust framework and its role in WP4
- **`authentication-authorization-policy-framework.md`** – Distinction between authentication and authorization, additive/subtractive policy principles, and federated trust mark use cases
- **`credential-catalog-and-issuer-constraints.md`** – Overview and index for credential catalogues and Trusted List extensions for issuer constraints
- **`credential-catalogue.md`** – Catalogue of attributes and catalogue of attestation schemes (ARF Section 5.5, CIR 2025/1569)
- **`entities-involved.md`** – Description of the entities participating in trust evaluation, the trust registry and trust infrastructure (aligned with the EUDIW ARF)
- **`trusted-list-registration-trust-evaluation-matrix.md`** – Requirements matrix for trusted lists, participant registration and trust evaluation derived from EUDI Wallet ARF Annex 2
- **`trust-infrastructure-schema.md`** – Structural schema of the trust infrastructure, including registries, entities and relationships
- **`eudi-wallet-trust-and-entitlement-discovery.md`** – Policy discovery and trust verification from wallet (holder) perspective: WRPRC/WRPAC discovery, Trusted List validation, Registry lookup, entitlement and attribute validation (ARF RPRC_21, RPA_*)
- **`relying-party-verification-guide.md`** – Short guide for Relying Party verifier developers: accept/reject rules for presented PIDs and attestations against the WEBUILD LoTL and Trusted Lists (UC-TE-05, UC-TE-06), testing tools, and production differences
- **`rp-intermediary-openid4vp-technical-report.md`** – Non-normative technical report on Relying Party intermediaries in remote OpenID4VP flows: `verifier_info`, WRPAC/WRPRC exposure, intermediary detection, and examples (ARF Topic 52, ETSI TS 119 472-2). Use case: [UC-RPI-01](../task1-use-cases/subtask1-2-trust-registry/relying-party-intermediary-use-case.md).
- **`eaa-provider-identity-verification-chaining-LoTL.md`** – EAA provider identity verification via LoTL/TL chaining and X.509 path validation
- **`european-business-wallet-trust-framework.md`** – WP4 trust-layer view of the European Business Wallet: entity mapping, LoTE/LoTL types, evaluation points, gaps, and sources (COM(2025) 838 / Council general approach). Use cases: [UC-TE-07](../task1-use-cases/subtask1-2-trust-registry/european-business-wallet-trust-evaluation.md).
- **`trust-establishment-verifiers-wallet-instances-w2w.md`** – Evidence report on how verifiers establish trust in wallet instances, including wallet-to-wallet flows and the WIA presentation boundary (ARF WUA_24, CIR 2024/2982). EBW listing is in the framework note above.

## Scope of Task 2

- **Trust model and policies** – Define trust hierarchy, roles, trust anchors, trust chains and categories of policies (identity, security, operational, legal).
- **Evaluation and management** – Specify trust metrics, indicators, scoring, validation, establishment, maintenance, revocation and monitoring.
- **Data and interfaces** – Describe the data model and architectural components (trust registry, engine, policies, APIs) that are later realized in Tasks 3, 4 and 5.
- **Standards alignment** – Align the framework with ETSI trusted list specifications and X.509 PKI standards used across the rest of WP4.
