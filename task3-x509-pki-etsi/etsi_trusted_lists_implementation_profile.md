# ETSI Trusted Lists Implementation Profile
## Unified Guide for TS 119 612 (XML) and TS 119 602 (JSON/XML)

## Document Information
- **Standards**: 
  - [ETSI TS 119 612 V2.4.1 (2025-11)](https://www.etsi.org/deliver/etsi_ts/119600_119699/119612/02.04.01_60/ts_119612v020401p.pdf) - Trusted Lists (XML)
  - [ETSI TS 119 602 V1.1.1 (2025-11)](https://www.etsi.org/deliver/etsi_ts/119600_119699/119602/01.01.01_60/ts_119602v010101p.pdf) - Lists of trusted entities; Data model (JSON/XML)
  - [ETSI TS 119 615 V1.3.1 (2026-01)](https://www.etsi.org/deliver/etsi_ts/119600_119699/119615/01.03.01_60/ts_119615v010301p.pdf) - Procedures for using and interpreting EUMS national trusted lists
- **Keywords**: e-commerce, electronic signature, eudi wallet, security, trust services

## Table of Contents
1. [Overview](#1-overview)
2. [Standards Relationship](#2-standards-relationship)
3. [URI and Endpoint Reference](#3-uri-and-endpoint-reference)
4. [Implementation Tasks](#4-implementation-tasks)
5. [XML Implementation (TS 119 612)](#5-xml-implementation-ts-119-612)
6. [JSON Implementation (TS 119 602)](#6-json-implementation-ts-119-602)
7. [Profile-Specific Requirements](#7-profile-specific-requirements)
8. [Digital Signature Implementation](#8-digital-signature-implementation)
9. [Distribution and Transport](#9-distribution-and-transport)
10. [Examples](#10-examples)
11. [Testing and Validation](#11-testing-and-validation)
12. [Python Libraries for Signatures](../tools/python_signature_libraries.md) (in `tools/`)

## 1. Overview

This implementation profile provides unified guidance for implementing both ETSI TS 119 612 (Trusted Lists - XML) and ETSI TS 119 602 (Lists of Trusted Entities - JSON/XML) in the Wallet ecosystem.

### 1.1 Standards Overview

**ETSI TS 119 612 v2.4.1** defines:
- XML-based Trusted Service Lists (TSL)
- Format for eIDAS trusted lists
- Service type definitions and status management
- XAdES digital signatures

**ETSI TS 119 602 v1.1.1 (2025-11)** (per ARF v3.0.0 STS list) (“Lists of trusted entities; Data model”) defines:
- Abstract data model for Lists of Trusted Entities (LoTE)
- JSON and XML bindings
- Profile-based approach for different entity types
- JAdES (JSON) and XAdES (XML) digital signatures

**ETSI TS 119 615 v1.3.1** defines:
- Procedures for **using and interpreting** EUMS national trusted lists when **validating** EU qualified trust service outputs (e.g. qualified certificates, time stamps, validation reports)
- Interoperable algorithms for authenticating the EC-compiled List of Trusted Lists (LoTL) and EUMS national trusted lists
- Implements the rules of Commission Implementing Decision (EU) 2015/1505; builds on ETSI TS 119 612

**Distinction**: TS 119 612 and TS 119 602 define **structure and format** of trusted lists (production side). TS 119 615 defines **procedures for authentication and interpretation** (consumption/validation side).

### 1.2 When to Use Which Standard

| Use Case | Standard | Format |
|----------|----------|--------|
| Traditional eIDAS Trusted Lists | TS 119 612 | XML only |
| EU Wallet Provider Lists | TS 119 602 | JSON (preferred) or XML |
| EU PID Provider Lists | TS 119 602 | JSON (preferred) or XML |
| EU Pub-EAA Provider Lists | TS 119 602 | JSON or XML |
| Custom Trust Lists | TS 119 602 | JSON or XML |
| Cross-border TSL aggregation | TS 119 612 | XML (ListOfTrustedLists) |

## 2. Standards Relationship

### 2.1 Data Model Mapping

TS 119 602 is a generalization of TS 119 612. The components map as follows:

| TS 119 602 (LoTE) | TS 119 612 (TSL) |
|-------------------|------------------|
| LoTE | TSL |
| Trusted Entity (TE) | Trust Service Provider (TSP) |
| Trusted Entity Service | Trust Service |
| LoTE Version Identifier | TSL Version Identifier |
| LoTE Sequence Number | TSL Sequence Number |
| LoTE Type | TSL Type |
| Scheme Operator | Scheme Operator |
| Service Digital Identity | Service Digital Identity |

### 2.2 XML Binding Options

For TS 119 602 XML binding, you can:
1. **Use TS 119 612 schema directly** (recommended for compatibility)
2. **Use TS 119 602 explicit scheme XML schema** (from ETSI repository)

## 3. URI and Endpoint Reference

### 3.1 Schema and Repository URIs

#### 3.1.1 XML Schema Endpoints (TS 119 612)
```
# Main TSL Schema
https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd

# ListOfTrustedLists (SIE) Schema
https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_sie_xsd.xsd
```

#### 3.1.2 JSON Schema Endpoints (TS 119 602)
```
# LoTE JSON Schema Repository
https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities
```

#### 3.1.3 XML Schema Endpoints (TS 119 602)
```
# LoTE XML Schema (if using explicit scheme)
https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities
```

### 3.2 LoTE Type URIs (TS 119 602)

These identify the type of list:

```
# PID Providers List
http://uri.etsi.org/19602/LoTEType/EUPIDProvidersList

# Wallet Providers List
http://uri.etsi.org/19602/LoTEType/EUWalletProvidersList

# WRPAC Providers List
http://uri.etsi.org/19602/LoTEType/EUWRPACProvidersList

# WRPRC Providers List
http://uri.etsi.org/19602/LoTEType/EUWRPRCProvidersList

# Pub-EAA Providers List
http://uri.etsi.org/19602/LoTEType/EUPubEAAProvidersList

# Registrars and Registers List
http://uri.etsi.org/19602/LoTEType/EURegistrarsAndRegistersList
```

### 3.3 TSL Type URIs (TS 119 612)

```
# Generic EU Trusted List
http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric
```

### 3.4 Service Type Identifier URIs

#### 3.4.1 TS 119 602 Service Types

```
# PID Services
http://uri.etsi.org/19602/SvcType/PID/Issuance
http://uri.etsi.org/19602/SvcType/PID/Revocation

# Wallet Services
http://uri.etsi.org/19602/SvcType/WalletSolution/Issuance
http://uri.etsi.org/19602/SvcType/WalletSolution/Revocation

# Pub-EAA Services
http://uri.etsi.org/19602/SvcType/PubEAA/Issuance
http://uri.etsi.org/19602/SvcType/PubEAA/Revocation

# WRPAC Services
http://uri.etsi.org/19602/SvcType/WRPAC/Issuance
http://uri.etsi.org/19602/SvcType/WRPAC/Revocation

# WRPRC Services
http://uri.etsi.org/19602/SvcType/WRPRC/Issuance
http://uri.etsi.org/19602/SvcType/WRPRC/Revocation

# Register Service
http://uri.etsi.org/19602/SvcType/Register
```

#### 3.4.2 TS 119 612 Service Types

```
# TS 119 612 service types used in WP4 context (subset)
# Source reference for the full list: TS 119 612 clause 5.5.1.1

# Qualified certificate issuing trust service
http://uri.etsi.org/TrstSvc/Svctype/CA/QC

# Qualified certificate status service (OCSP)
http://uri.etsi.org/TrstSvc/Svctype/Certstatus/OCSP/QC

# Qualified certificate status service (CRL)
http://uri.etsi.org/TrstSvc/Svctype/Certstatus/CRL/QC

# Qualified time-stamping
http://uri.etsi.org/TrstSvc/Svctype/TSA/QTST

# Electronic attestation of attributes (non-qualified / qualified / public-body)
http://uri.etsi.org/TrstSvc/Svctype/EAA
http://uri.etsi.org/TrstSvc/Svctype/EAA/Q
http://uri.etsi.org/TrstSvc/Svctype/EAA/Pub-EAA
```

**Important profile separation**:
- TS 119 612 service types are used for Member State trusted lists under the TS 119 612 model.
- Wallet/PID/Pub-EAA/WRPAC/WRPRC/Registrars profiles in this document are modelled under **TS 119 602** and use the `http://uri.etsi.org/19602/...` URIs documented in section 3.4.1 and section 7.
- Implementations should not treat custom Wallet/PID/PUB_EAA identifiers as normative TS 119 612 service type URIs.
- Service types outside wallet trust and relying-party authentication/authorization scope are intentionally omitted from this subsection.

### 3.5 Status Determination Approach URIs

**TS 119 612 (EU Member State trusted lists):** the value shall be `http://uri.etsi.org/TrstSvc/TrustedList/StatusDetn/EUappropriate` (clause 5.3.8, annex D.5.2).

**TS 119 602 (LoTE profiles):**

```
# PID Providers
http://uri.etsi.org/19602/PIDProvidersList/StatusDetn/EU

# Wallet Providers
http://uri.etsi.org/19602/WalletProvidersList/StatusDetn/EU

# WRPAC Providers
http://uri.etsi.org/19602/WRPACProvidersList/StatusDetn/EU

# WRPRC Providers
http://uri.etsi.org/19602/WRPRCProvidersList/StatusDetn/EU

# Pub-EAA Providers
http://uri.etsi.org/19602/PubEAAProvidersList/StatusDetn/EU

# Registrars and Registers
http://uri.etsi.org/19602/RegistrarsAndRegistersList/StatusDetn/EU
```

### 3.6 Scheme Type/Community/Rules URIs

```
# PID Providers
http://uri.etsi.org/19602/PIDProviders/schemerules/EU

# Wallet Providers
http://uri.etsi.org/19602/WalletProvidersList/schemerules/EU

# WRPAC Providers
http://uri.etsi.org/19602/WRPACProvidersList/schemerules/EU

# WRPRC Providers
http://uri.etsi.org/19602/WRPRCProvidersList/schemerules/EU

# Pub-EAA Providers
http://uri.etsi.org/19602/PubEAAProvidersList/schemerules/EU

# Registrars and Registers
http://uri.etsi.org/19602/RegistrarsAndRegistersList/schemerules/EU
```

#### 3.6.1 Qualifiers in LoTL pointers

Each pointer in the JSON LoTL (`OtherLoTEPointer`) carries list type, scheme operator name, scheme territory and MIME type (TS 119 602 clause 6.3.13 c) makes scheme type/community/rules optional).

Each pointer in the XML LoTL (`OtherTSLPointer`) carries list type, scheme operator name, scheme territory and MIME type (TS 119 612 clause 5.3.13 c)).

**MIME type.** The value depends on the format of the file the pointer points to:

| The pointed-to list is… | List type | `MimeType` |
|---|---|---|
| a TS 119 612 XML trusted list | `http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric` | `application/vnd.etsi.tsl+xml` |
| a TS 119 602 LoTE in XML | `http://uri.etsi.org/19602/LoTEType/…` | `application/xml` |
| a TS 119 602 LoTE in JSON | `http://uri.etsi.org/19602/LoTEType/…` | `application/json` |

`application/vnd.etsi.tsl+xml` is the only registered value (TS 119 612 clause 6.2.2). TS 119 602 V1.1.1 requires a MIME type qualifier but registers no media type for LoTEs, so `application/xml` and `application/json` are a WP4 convention. External validators must be configured to accept them.

### 3.7 Service Status URIs

#### 3.7.1 TS 119 612 Status Values
```
http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/granted
http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/withdrawn
http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/suspended
http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/recognisedatnationallevel
http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/deprecatedatnationallevel
```

#### 3.7.2 TS 119 602 Pub-EAA Status Values
```
http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/notified
http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/withdrawn
```

### 3.8 Distribution Point URIs

These are HTTP/HTTPS endpoints where lists are published:

```
# Example TSL Distribution Point
https://trust-list.example.org/tsl/tsl.xml

# Example LoTE Distribution Point (JSON)
https://trust-list.example.org/lote/pid-providers.json

# Example LoTE Distribution Point (XML)
https://trust-list.example.org/lote/pid-providers.xml

# ListOfTrustedLists Distribution Point
https://trust-list.example.org/lists/list-of-trusted-lists.xml
```

### 3.9 Information URI Patterns

#### 3.9.1 Scheme Information URIs
These point to documentation about the scheme:
```
https://ec.europa.eu/pid-providers-list
https://ec.europa.eu/wallet-providers-list
```

#### 3.9.2 TE Information URIs
These point to information about trusted entities:
```
# PID Provider Information
http://uri.etsi.org/19602/ListOfTrustedEntities/PIDProvider/CC
# Where CC is ISO 3166-1 Alpha 2 country code

# Wallet Provider Information
http://uri.etsi.org/19602/ListOfTrustedEntities/WalletProvider/CC

# WRPAC Provider Information
http://uri.etsi.org/19602/ListOfTrustedEntities/WRPACProvider/CC

# WRPRC Provider Information
http://uri.etsi.org/19602/ListOfTrustedEntities/WRPRCProvider/CC

# Pub-EAA Provider Information
http://uri.etsi.org/19602/ListOfTrustedEntities/PubEAAProvider/CC

# Registrar Information
http://uri.etsi.org/19602/ListOfTrustedEntities/Registrar/CC
```

### 3.10 LoTE Tag URI

```
http://uri.etsi.org/19602/LoTETag
```

## 4. Implementation Tasks

### Phase 1: Core Infrastructure

#### Task 1.1: Choose Implementation Approach
- [ ] Decide: TS 119 612 (XML only) or TS 119 602 (JSON/XML)
- [ ] For TS 119 602: Choose JSON or XML binding
- [ ] For TS 119 602 XML: Use TS 119 612 schema or explicit schema

#### Task 1.2: Schema Integration

**For XML (TS 119 612 or TS 119 602):**
- [ ] Download/cache XSD schema from ETSI repository
- [ ] Integrate schema validation
- [ ] Implement XML serialization/deserialization
- [ ] Handle multilingual strings

**For JSON (TS 119 602):**
- [ ] Download/cache JSON schema from ETSI repository
- [ ] Integrate JSON schema validation
- [ ] Implement JSON serialization/deserialization
- [ ] Handle multilingual strings

#### Task 1.3: Data Model Implementation
- [ ] Implement scheme information structure
- [ ] Implement trusted entities/providers list structure
- [ ] Implement service information structure
- [ ] Implement service history tracking
- [ ] Add multilingual support

#### Task 1.4: Trusted List Manager Integration (TS 119 612)
- [ ] Integrate Trusted List Manager non-EU version
- [ ] Use for schema validation
- [ ] Use for trusted list creation and management

**Resources:**
- [Trusted List Manager non-EU](https://ec.europa.eu/digital-building-blocks/sites/display/TLSO/Trusted+List+Manager+non-EU)

### Phase 2: Profile Implementation

#### Task 2.1: PID Providers Profile (TS 119 602)
- [ ] Implement PID provider list structure
- [ ] Use correct LoTE type URI
- [ ] Use correct service type URIs
- [ ] Implement validation rules

#### Task 2.2: Wallet Providers Profile (TS 119 602)
- [ ] Implement wallet provider list structure
- [ ] Add service unique identifier extension
- [ ] Implement validation rules

#### Task 2.3: Other Profiles
- [x] WRPAC providers profile
- [x] WRPRC providers profile
- [ ] Pub-EAA providers profile
- [x] Registrars and Registers profile

### Phase 3: Digital Signatures

#### Task 3.1: JAdES Signature (JSON - TS 119 602)
- [ ] Implement Compact JAdES Baseline B signature generation
- [ ] Implement JAdES signature validation
- [ ] Handle certificate chain attachment

#### Task 3.2: XAdES Signature (XML - TS 119 612/602)
- [ ] Implement XAdES Baseline B signature generation
- [ ] Implement XAdES signature validation
- [ ] Handle enveloped signature format

### Phase 4: Distribution and Management

#### Task 4.1: Publication
- [ ] Implement distribution points
- [ ] Add HTTP/HTTPS transport support
- [ ] Implement update mechanisms
- [ ] Add version control
- [ ] Set appropriate MIME types

#### Task 4.2: Consumption
- [ ] Implement list fetching
- [ ] Add signature verification
- [ ] Implement entity lookup
- [ ] Add caching mechanisms

## 5. XML Implementation (TS 119 612)

### 5.1 XML Schema Integration

#### 5.1.1 Schema Location
```xml
<?xml version="1.0" encoding="UTF-8"?>
<TrustServiceStatusList xmlns="http://uri.etsi.org/02231/v2#"
                        xmlns:tslx="http://uri.etsi.org/02231/v2/additionaltypes#"
                        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                        xsi:schemaLocation="http://uri.etsi.org/02231/v2# https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd"
                        TSLTag="http://uri.etsi.org/19612/TSLTag"
                        Id="tsl-1">
  <!-- TSL content -->
</TrustServiceStatusList>
```

#### 5.1.2 Required Namespaces
- `http://uri.etsi.org/02231/v2#` - Main TSL namespace (default namespace above)
- `http://uri.etsi.org/02231/v2/additionaltypes#` - TSL additional types (`tslx:MimeType` on pointers)
- `http://www.w3.org/2001/XMLSchema-instance` - XML Schema instance
- `http://www.w3.org/2000/09/xmldsig#` - XML Digital Signature

### 5.2 Basic XML Structure

```xml
<?xml version="1.0" encoding="UTF-8"?>
<TrustServiceStatusList xmlns="http://uri.etsi.org/02231/v2#"
                        xmlns:tslx="http://uri.etsi.org/02231/v2/additionaltypes#"
                        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                        xsi:schemaLocation="http://uri.etsi.org/02231/v2# https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd"
                        TSLTag="http://uri.etsi.org/19612/TSLTag"
                        Id="tsl-1">

  <SchemeInformation>
    <!-- TS 119 612 clause 5.3.1: value shall be "6" -->
    <TSLVersionIdentifier>6</TSLVersionIdentifier>
    <TSLSequenceNumber>1</TSLSequenceNumber>
    <TSLType>http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric</TSLType>
    <SchemeOperatorName>
      <Name xml:lang="en">Wallet Trust Authority</Name>
    </SchemeOperatorName>
    <SchemeOperatorAddress>
      <PostalAddresses>
        <PostalAddress xml:lang="en">
          <StreetAddress>Via Roma 123</StreetAddress>
          <Locality>Roma</Locality>
          <PostalCode>00100</PostalCode>
          <CountryName>IT</CountryName>
        </PostalAddress>
      </PostalAddresses>
      <ElectronicAddress>
        <URI xml:lang="en">mailto:trust@wallet.gov.it</URI>
        <URI xml:lang="en">https://wallet.gov.it</URI>
      </ElectronicAddress>
    </SchemeOperatorAddress>
    <SchemeName>
      <Name xml:lang="en">IT:Wallet Trusted List</Name>
    </SchemeName>
    <SchemeInformationURI>
      <URI xml:lang="en">https://trust-list.example.org/scheme-info</URI>
    </SchemeInformationURI>
    <StatusDeterminationApproach>http://uri.etsi.org/TrstSvc/TrustedList/StatusDetn/EUappropriate</StatusDeterminationApproach>
    <SchemeTypeCommunityRules>
      <URI xml:lang="en">http://uri.etsi.org/TrstSvc/TrustedList/schemerules/EU</URI>
    </SchemeTypeCommunityRules>
    <SchemeTerritory>IT</SchemeTerritory>
    <HistoricalInformationPeriod>65535</HistoricalInformationPeriod>
    <ListIssueDateTime>2025-01-01T00:00:00Z</ListIssueDateTime>
    <NextUpdate>
      <dateTime>2025-07-01T00:00:00Z</dateTime>
    </NextUpdate>
    <DistributionPoints>
      <URI>https://trust-list.example.org/tsl/tsl.xml</URI>
    </DistributionPoints>
  </SchemeInformation>

  <TrustServiceProviderList>
    <TrustServiceProvider>
      <TSPInformation>
        <TSPName>
          <Name xml:lang="en">Wallet Provider IT S.p.A.</Name>
        </TSPName>
        <TSPAddress>
          <PostalAddresses>
            <PostalAddress xml:lang="en">
              <StreetAddress>Via Milano 456</StreetAddress>
              <Locality>Milano</Locality>
              <PostalCode>20100</PostalCode>
              <CountryName>IT</CountryName>
            </PostalAddress>
          </PostalAddresses>
          <ElectronicAddress>
            <URI xml:lang="en">mailto:info@wallet.example.it</URI>
            <URI xml:lang="en">https://wallet.example.it</URI>
          </ElectronicAddress>
        </TSPAddress>
        <TSPInformationURI>
          <URI xml:lang="en">https://wallet.example.it/info</URI>
        </TSPInformationURI>
      </TSPInformation>
      <TSPServices>
        <TSPService>
          <ServiceInformation>
            <ServiceTypeIdentifier>http://uri.etsi.org/TrstSvc/Svctype/CA/QC</ServiceTypeIdentifier>
            <ServiceName>
              <Name xml:lang="en">Issuance of qualified certificates</Name>
            </ServiceName>
            <ServiceDigitalIdentity>
              <DigitalId>
                <X509SubjectName>CN=QTSP-IT, O=Qualified Trust Service Provider IT S.p.A., C=IT</X509SubjectName>
              </DigitalId>
              <DigitalId>
                <X509SKI>MEIwEDEOMAwGA1UEAwwFZHVtbXk=</X509SKI>
              </DigitalId>
              <DigitalId>
                <X509Certificate>MIIBkTCB+wIJAKZ0dHVtbXkwDQYJKoZIhvcNAQELBQAwDTELMAkGA1UEAwwCY2E=</X509Certificate>
              </DigitalId>
            </ServiceDigitalIdentity>
            <ServiceStatus>http://uri.etsi.org/TrstSvc/TrustedList/Svcstatus/granted</ServiceStatus>
            <StatusStartingTime>2025-01-01T00:00:00Z</StatusStartingTime>
            <ServiceSupplyPoints>
              <ServiceSupplyPoint>https://wallet.example.it/api</ServiceSupplyPoint>
            </ServiceSupplyPoints>
          </ServiceInformation>
        </TSPService>
      </TSPServices>
    </TrustServiceProvider>
  </TrustServiceProviderList>

  <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
    <!-- XAdES signature -->
  </Signature>
</TrustServiceStatusList>
```

### 5.3 Schema Validation

```bash
# Validate TSL against official ETSI schema
xmllint --schema https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd tsl.xml

# Or with local cached schema
xmllint --schema 19612_xsd.xsd tsl.xml
```

## 6. JSON Implementation (TS 119 602)

### 6.1 JSON Schema Location

The JSON schema is available at:
**https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities**

### 6.2 Basic JSON Structure

**TS 119 602-1** defines the `1960201` JSON model: a `LoTE` root object, **PascalCase** property names (for example `ListAndSchemeInformation`, `LoTESequenceNumber`, `uriValue` in `NonEmptyMultiLangURI`), and separate **URI-only** `DistributionPoints` and `PointersToOtherLoTE` (with `OtherLoTEPointer`, `ServiceDigitalIdentities`, `LoTEQualifiers`) when the artifact is a list of lists (LoML). Entity LoTEs (e.g. PID providers) use `TrustedEntitiesList` instead. The ETSI schema file is the source of truth for the exact key set. The example below is a **minimal PID providers LoTE** with normative `1960201` names (one entity, one service).

```json
{
  "LoTE": {
    "ListAndSchemeInformation": {
      "LoTEVersionIdentifier": 1,
      "LoTESequenceNumber": 1,
      "LoTEType": "http://uri.etsi.org/19602/LoTEType/EUPIDProvidersList",
      "SchemeOperatorName": [
        { "lang": "en", "value": "European Commission" }
      ],
      "SchemeOperatorAddress": {
        "SchemeOperatorPostalAddress": [
          {
            "lang": "en",
            "StreetAddress": "Rue de la Loi 200",
            "Locality": "Brussels",
            "PostalCode": "1049",
            "Country": "BE"
          }
        ],
        "SchemeOperatorElectronicAddress": [
          { "lang": "en", "uriValue": "mailto:trust@ec.europa.eu" },
          { "lang": "en", "uriValue": "https://ec.europa.eu" }
        ]
      },
      "SchemeName": [
        { "lang": "en", "value": "EU:PID Providers List" }
      ],
      "SchemeInformationURI": [
        { "lang": "en", "uriValue": "https://ec.europa.eu/pid-providers-list" }
      ],
      "StatusDeterminationApproach": "http://uri.etsi.org/19602/PIDProvidersList/StatusDetn/EU",
      "SchemeTypeCommunityRules": [
        { "lang": "en", "uriValue": "http://uri.etsi.org/19602/PIDProviders/schemerules/EU" }
      ],
      "SchemeTerritory": "EU",
      "ListIssueDateTime": "2025-01-01T00:00:00Z",
      "NextUpdate": "2025-07-01T00:00:00Z"
    },
    "TrustedEntitiesList": [
      {
        "TrustedEntityInformation": {
          "TEName": [
            { "lang": "en", "value": "PID Provider Example Ltd." }
          ],
          "TETradeName": [
            { "lang": "en", "value": "PID-12345678" }
          ],
          "TEAddress": {
            "TEPostalAddress": [
              {
                "lang": "en",
                "StreetAddress": "Example Street 1",
                "Locality": "Example City",
                "PostalCode": "12345",
                "Country": "IT"
              }
            ],
            "TEElectronicAddress": [
              { "lang": "en", "uriValue": "mailto:info@pid-provider.example" },
              { "lang": "en", "uriValue": "https://pid-provider.example" }
            ]
          },
          "TEInformationURI": [
            { "lang": "en", "uriValue": "https://pid-provider.example/policies" },
            { "lang": "en", "uriValue": "http://uri.etsi.org/19602/ListOfTrustedEntities/PIDProvider/IT" }
          ]
        },
        "TrustedEntityServices": [
          {
            "ServiceInformation": {
              "ServiceTypeIdentifier": "http://uri.etsi.org/19602/SvcType/PID/Issuance",
              "ServiceName": [
                { "lang": "en", "value": "PID Issuance Service" }
              ],
              "ServiceDigitalIdentity": {
                "X509Certificates": [
                  { "val": "MIIF…" }
                ]
              }
            }
          }
        ]
      }
    ]
  }
}
```

### 6.3 Multilingual Format

**Multilingual String:**

```json
{
  "lang": "en",
  "value": "English text"
}
```

**NonEmptyMultiLangURI** (e.g. scheme or entity electronic address):

```json
{
  "lang": "en",
  "uriValue": "https://example.org/page"
}
```

### 6.4 Date-Time Format

All date-time values must be ISO 8601 format in UTC:
- Format: `YYYY-MM-DDTHH:mm:ssZ`
- Example: `2025-01-01T00:00:00Z`

### 6.5 JSON Schema Validation

```bash
# Using ajv-cli
npm install -g ajv-cli
ajv validate -s lote-schema.json -d lote.json

# Using Python
python -m jsonschema lote.json lote-schema.json
```

## 7. Profile-Specific Requirements

### 7.1 PID Providers List (TS 119 602, Annex D)

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EUPIDProvidersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/PIDProvidersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/PIDProviders/schemerules/EU`
- **Service Types**: 
  - `http://uri.etsi.org/19602/SvcType/PID/Issuance`
  - `http://uri.etsi.org/19602/SvcType/PID/Revocation`

#### Key Requirements
- ServiceStatus component **shall not** be used
- StatusStartingTime component **shall not** be used
- HistoricalInformationPeriod **shall not** be present
- Next update maximum: 6 months
- Signature: Compact JAdES Baseline B

### 7.2 Wallet Providers List (TS 119 602, Annex E)

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EUWalletProvidersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/WalletProvidersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/WalletProvidersList/schemerules/EU`
- **Service Types**:
  - `http://uri.etsi.org/19602/SvcType/WalletSolution/Issuance`
  - `http://uri.etsi.org/19602/SvcType/WalletSolution/Revocation`

#### Key Requirements
- ServiceStatus component **shall not** be used
- StatusStartingTime component **shall not** be used
- HistoricalInformationPeriod **shall not** be present
- ServiceUniqueIdentifier extension **shall** be used
- Next update maximum: 6 months
- Signature: Compact JAdES Baseline B

#### ServiceUniqueIdentifier value (WE BUILD)

Annex E uses `ServiceUniqueIdentifier` for the reference number of the wallet solution that the Commission publishes in the Official Journal (Article 5d of Regulation (EU) No 910/2014). The Trusted List Provider takes the value from the Wallet Provider's onboarding data ([UC-03, Data to be provided](../task1-use-cases/subtask1-1-onboarding/wallet-provider-onboarding.md)). It does not query a registry for it; registry integration is out of scope ([LoTL automation](../task4-trust-infrastructure-api/lotl-automation-and-tl-integration.md) §1).

| Situation | `ServiceUniqueIdentifier` value |
|-----------|---------------------------------|
| [MVP] Pilot: no Official Journal reference exists for any wallet solution yet | `not available` |
| [MVP+] The onboarding data holds the unique reference of the wallet solution (CIR 2025/849 Annex 2(a)) | That reference |
| [MVP+] The onboarding data holds no reference | `not provided` |

Every wallet solution service carries the extension, so the list meets the Annex E requirement that it is used. `not available` and `not provided` are WE BUILD placeholders, not URIs as clause 6.6.9.1 requires. They are replaced by the reference once it exists.

#### Normative sources of the published wallet information

Two lists publish information about wallet solutions:

- The **list of certified European Digital Identity Wallets**. The Commission publishes it in the Official Journal and keeps it in machine-readable form ([Regulation (EU) No 910/2014](https://eur-lex.europa.eu/eli/reg/2014/910/oj) Art. 5d(3)). Member States submit its content as set out in [CIR (EU) 2025/849](https://eur-lex.europa.eu/eli/reg_impl/2025/849/oj).
- The **Wallet Providers List** (`EUWalletProvidersList`). The Commission compiles and publishes it ([CIR (EU) 2024/2980](https://eur-lex.europa.eu/eli/reg_impl/2024/2980/oj) Art. 5(2)) in the format of ETSI TS 119 602 Annex E ([ARF Topic 31](https://eudi.dev/3.0.0/annexes/annex-2/annex-2.02-high-level-requirements-by-topic/#WPNot_05), WPNot_05). The WE BUILD pilot list follows this profile.

The two lists share the wallet solution's name and reference number: the Wallet Providers List carries the reference number under which the Commission publishes the solution pursuant to Art. 5d.

The table maps each item of the Wallet Providers List to its sources. Where an item has a name in [issue #69](https://github.com/webuild-consortium/wp4-trust-group/issues/69), the name is given in brackets. Sources and versions: Regulation (EU) No 910/2014 as amended by Regulation (EU) 2024/1183; CIR (EU) 2024/2980 Art. 5 and Annex II §2; CIR (EU) 2025/849 Art. 3 and Annex; [ARF v3.0.0](https://eudi.dev/3.0.0/annexes/annex-2/annex-2.02-high-level-requirements-by-topic/) Annex 2, Topic 31; [EC TS02](https://github.com/eu-digital-identity-wallet/eudi-doc-standards-and-technical-specifications/blob/main/docs/technical-specifications/ts2-notification-publication-provider-information.md) v1.0.1; ETSI TS 119 602 V1.1.1 Annex E. "—" means the source has no matching item.

| Published item | TS 119 602 Annex E component | eIDAS and implementing acts | ARF Topic 31 | EC TS02 | WE BUILD |
|----------------|------------------------------|-----------------------------|--------------|---------|----------|
| Location of the list (`ListOfCertifiedWalletsURL`) | Table E.1: `DistributionPoints` (6.3.16), `SchemeInformationURI` (6.3.7), `PointersToOtherLoTE` with a pointer to the list itself (6.3.13) | CIR 2024/2980 Art. 5(2) and 5(3) (signed or sealed, human-readable website, no authentication, state-of-the-art TLS), Art. 5(4)(b) (the Commission publishes the URL). Art. 5d and CIR 2025/849 name no URL for the list of certified wallets. | TLPub_03, TLPub_04, TLPub_05; TLPub_06 (LoTE locations in the Official Journal) | §3.2 item 3 (web endpoint for the lists) | [MVP] WP4 publishes the list and points to it from the LoTL ([LoTL automation](../task4-trust-infrastructure-api/lotl-automation-and-tl-integration.md)) |
| QR code of the list (`ListOfCertifiedWalletsQRCode`) | — | — (not found in Art. 5d, CIR 2025/849, CIR 2024/2980, CIR 2024/2977, 2024/2979, 2024/2981, 2024/2982) | — | — | Not published. **Unverified:** no source found |
| Webpage with information about the provider and the solution (`WalletSolutionInfoPageURL`) | Table E.2: `TEInformationURI` item b) (6.5.4) | CIR 2024/2980 Annex II §2(1)(f), "where applicable". Not in CIR 2025/849. | — | §2.1 `infoURI` | Onboarding item "URI to the Wallet Solution". Annex E holds it once per provider, not per solution. |
| QR code of the information page (`WalletSolutionInfoPageQRCode`) | — | — (same texts as above) | — | — | Not published. **Unverified:** no source found |
| Webpage with policies, terms and conditions | Table E.2: `TEInformationURI` item a) (6.5.4) | CIR 2024/2980 Annex II §2(1)(g) | — | §2.2 `policy` | Onboarding item "URI to terms and conditions" |
| Responsible Member State | Table E.2: `TEInformationURI` item c), `http://uri.etsi.org/19602/ListOfTrustedEntities/WalletProvider/CC` | CIR 2024/2980 Annex II §2(1)(d) | WPNot_02 point 1.i | §2.1 `country` | Onboarding item "Country" |
| Wallet solution name | Table E.3: `ServiceName` (6.6.2) | CIR 2024/2980 Annex II §2(1)(i); CIR 2025/849 Annex 2(a) | WPNot_02 point 4 | §2.8.8 `walletName` | Onboarding item "Name of the Wallet Solution" |
| Wallet solution reference (`WalletSolutionID`) | Table E.3: `ServiceUniqueIdentifier` extension (6.6.9) | CIR 2025/849 Annex 2(a) ("unique reference identifier of the wallet solution", submitted by the Member State, Art. 3(1)); CIR 2024/2980 Annex II §2(1)(i) (reference number as published pursuant to Art. 5d); Reg. 910/2014 Art. 5d(3) | WPNot_02 point 4 | §2.8.8 `refNum` | Value rule in [ServiceUniqueIdentifier value](#serviceuniqueidentifier-value-we-build). None of the sources says who assigns the identifier. |
| Wallet provider name and registration number | Table E.2: `TEName` (6.5.1), `TETradeName` (6.5.2) | CIR 2024/2980 Annex II §2(1)(a), (b); CIR 2025/849 Annex 2(a) | WPNot_02 point 1 | §2.1 `legalPerson` / `naturalPerson`, `identifier` | Onboarding items "Legal name", "Trade name" |
| Postal address and contact | Table E.2: `TEAddress` (6.5.3) items a) and b) | Contact email and phone: CIR 2024/2980 Annex II §2(1)(e). Address: CIR 2025/849 Annex 2(a). | — | §2.1 `postalAddress`, `email`, `phone` | Onboarding item "Legal address". The form does not ask for contact email and phone. |
| Body responsible for the solution | Table E.2: `OtherAssociatedBody` extension (6.5.5) | CIR 2024/2980 Annex II §2(1)(c) | — | §2.8.8 `solProvider` | Onboarding item "associated body" |
| Certificates for wallet unit components | Table E.3: `ServiceDigitalIdentity` (6.6.3) | CIR 2024/2980 Annex II §2(1)(h) | WPNot_02 point 2, WPNot_03, WPNot_04 | §2.2 `x5c` | [MVP] WP4 issues the certificate from the onboarding CSR |
| Status list for WIAs and KAs | — (Table E.3 defines the service type `WalletSolution/Revocation` but no field for this URL) | — (not in CIR 2024/2980 Annex II §2) | WPNot_02 points 3 and 5, WPNot_03a | — | Onboarding item "status list entry" (optional) |
| Withdrawn certification | Table E.3: `ServiceStatus` (6.6.4) is not used; the service entry is removed, and the provider entry once no certified solution is left | Reg. 910/2014 Art. 5d(1), (4) to (6); CIR 2025/849 Art. 3(3), Annex 1(c) | GenNot_05 asks for status Invalid instead of removal | — | — |
| Signature of the list | E.4: compact JAdES Baseline B | CIR 2024/2980 Art. 5(3)(a), Art. 5(4)(c) | WPNot_04 (sealed by the Commission), TLPub_05, TLPub_07 | — | [MVP] signed by WP4 |

### 7.3 Pub-EAA Providers List (TS 119 602, Annex H)

**Scope**: Annex H defines the LoTE profile for **Pub-EAA Providers** (EC-compiled list). It does **not** define a LoTE type for national non-qualified EAA or QEAA providers. Those providers appear on **TS 119 612** national Trusted Lists (see §7.3.1).

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EUPubEAAProvidersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/PubEAAProvidersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/PubEAAProvidersList/schemerules/EU`
- **Service Types**:
  - `http://uri.etsi.org/19602/SvcType/PubEAA/Issuance`
  - `http://uri.etsi.org/19602/SvcType/PubEAA/Revocation`
- **Service Status Values**:
  - `http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/notified`
  - `http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/withdrawn`

#### Key Requirements
- ServiceStatus component **shall** be present
- StatusStartingTime component **shall** be present
- HistoricalInformationPeriod **shall** be present with value `65535`
- Next update maximum: 6 months
- Signature: Compact JAdES Baseline B (JSON) or XAdES Baseline B (XML). When XML is used, the document root **must** be `ListOfTrustedEntities` in namespace `http://uri.etsi.org/019602/v1#` with a non-empty `LOTETag` (ETSI `1960201` XSD; the LoTE Tag URI of section 3.10); do not use outer `TrustedEntitiesList` as the root. Published LoTEs must also include `SchemeInformationURI`. Lists under Annex D/E/F/G/I must include a `PointersToOtherLoTE` self-pointer whose `LoTELocation` matches the publication URL; in a Pub-EAA providers list (Annex H) `PointersToOtherLoTE` **shall not** be present.
- Service history uses X509SKI (not X509Certificate)

> **LoTL vs participant LoTE.** The WP4-published **XML LoTL** (`list_of_trusted_lists.xml`) is a TS **119 612** list-of-pointers. Participant lists under Annex D/E/F/G/I are TS **119 602** LoTEs whose **normative** binding is JSON + JAdES. Pilot LoTL pointers may temporarily reference XML LoTE URLs; once a publisher exposes JSON/JAdES, set `tl_url_json` on the entry. Optional CI hard-gate: `LOTL_REQUIRE_JSON_BINDING=1`.

### 7.3.1 National EAA and QEAA Provider lists (TS 119 612)

**QEAA** and **non-qualified EAA** providers are trust services on Member State **TS 119 612** Trusted Lists (`TrustServiceStatusList`), not TS 119 602 Annex H LoTEs. Both use **TSLType** `http://uri.etsi.org/TrstSvc/TrustedList/TSLType/EUgeneric`. They are distinguished by **ServiceTypeIdentifier** (TS 119 612 clause 5.5.1.1):

| Provider class | LoTL folder | Distinguishing service type |
|----------------|-------------|-----------------------------|
| Non-qualified EAA | `eaa-provider` | `http://uri.etsi.org/TrstSvc/Svctype/EAA` |
| QEAA (QTSP) | `qeaa-provider` | `http://uri.etsi.org/TrstSvc/Svctype/EAA/Q` |
| Pub-EAA as a 612 service (when listed on a national TSL) | not the EC Annex H LoTE | `http://uri.etsi.org/TrstSvc/Svctype/EAA/Pub-EAA` |

**QEAA** trust anchors are published on **national QTSP Trusted Lists** (Article 22 eIDAS). **Non-qualified EAA** trust anchors, when published as a Trusted List pointed from the LoTL, use the same 612 TSL model. ARF TS11 still allows a **Rulebook** to use the TS 119 602 LoTE data model or OpenID Federation instead of a national TSL; that optional mechanism is **not** `EUPubEAAProvidersList` (Annex H is Pub-EAA only). The WP4 LoTL automation maps both `eaa-provider` and `qeaa-provider` to `TSLType/EUgeneric` in `tools/lotl/settings.py`.

Format: XML `TrustServiceStatusList` with enveloped XAdES Baseline B (enveloped-signature then exclusive C14N). JSON LoTE is not the 612 profile.

### 7.4 Issuer constraint extensions (ServiceInformationExtensions)

To support **issuer constraints** (which Credential Issuers are allowed to issue which attestation types), Trusted List entries may carry profile-specific data in the **ServiceInformationExtensions** component (ETSI TS 119 602, clause 6.6.9). The standard defines an extensible mechanism; profile-specific extensions are not defined in the ETSI annexes.

For the EUDI Wallet ecosystem, the following extensions are used when configuring allowed attestation types per issuer:

- **allowedAttestationType** (repeatable): List of attestation type identifiers (e.g. `eu.europa.ec.eudi.pid.1`, `eu.europa.ec.eudi.tax-residency.1`) that the listed provider is authorised to issue. When present in the Trusted List entry, the entry can be **self-contained** for validation (Wallet Units and Relying Parties need not retrieve a separate registration certificate).
- **registrationCertificateRef** (optional): URL or reference to the provider's registration certificate or Registrar API where the list of allowed attestation types is maintained. When absent, the Trusted List entry alone is sufficient if `allowedAttestationType` is embedded.

**Reference**: Full requirements, validation behaviour, and non-normative examples are in [Trusted List extensions for Credential Issuers](trusted-list-extensions-credential-issuers.md). A proposal for an optional `registrationCertificateHash` in ServiceInformationExtensions is also described there.

### 7.5 WRPAC Providers List (TS 119 602, Annex F)

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EUWRPACProvidersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/WRPACProvidersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/WRPACProvidersList/schemerules/EU`
- **Service Types**:
  - `http://uri.etsi.org/19602/SvcType/WRPAC/Issuance`
  - `http://uri.etsi.org/19602/SvcType/WRPAC/Revocation`

#### Key Requirements
- Trust anchors correspond to Access CA material used to validate relying party access certificates.
- Next update maximum: 6 months.
- **Format / signature (normative):** Compact JAdES Baseline B on the **JSON** schema binding (TS 119 602 Annex F — JSON only).
- Consumers must validate signature, URI consistency, and service status semantics according to Annex F profile rules.

### 7.6 WRPRC Providers List (TS 119 602, Annex G)

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EUWRPRCProvidersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/WRPRCProvidersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/WRPRCProvidersList/schemerules/EU`
- **Service Types**:
  - `http://uri.etsi.org/19602/SvcType/WRPRC/Issuance`
  - `http://uri.etsi.org/19602/SvcType/WRPRC/Revocation`

#### Key Requirements
- Trust anchors correspond to registration certificate provider material used to validate relying party registration certificates.
- Next update maximum: 6 months.
- **Format / signature (normative):** Compact JAdES Baseline B on the **JSON** schema binding (TS 119 602 Annex G — JSON only).
- Consumers must validate signature, URI consistency, and service status semantics according to Annex G profile rules.

### 7.7 Registrars and Registers List (TS 119 602, Annex I)

#### Required URIs
- **LoTE Type**: `http://uri.etsi.org/19602/LoTEType/EURegistrarsAndRegistersList`
- **Status Determination Approach**: `http://uri.etsi.org/19602/RegistrarsAndRegistersList/StatusDetn/EU`
- **Scheme Type/Community/Rules**: `http://uri.etsi.org/19602/RegistrarsAndRegistersList/schemerules/EU`
- **Service Type**:
  - `http://uri.etsi.org/19602/SvcType/Register`

#### Key Requirements
- Entries identify authoritative registrars and registers used for relying party registration and entitlement discovery.
- `ebwoid-provider` in the WP4 LoTL pipeline maps to this profile and LoTE type URI. It does **not** list EBWOID issuers. Those use [§7.8](#78-ebwoid-providers-list-we-build-extension).
- Next update maximum: 6 months.
- **Format / signature (normative):** Compact JAdES Baseline B on the **JSON** schema binding (TS 119 602 Annex I — JSON only).

### 7.8 EBWOID Providers List (WE BUILD extension)

TS 119 602 v1.1.1 has no Annex for providers of European Business Wallet Owner Identification Data. The pilot profile, including the extension URI `http://uri.etsi.org/19602/LoTEType/EUEBWOIDProvidersList`, is the [EBWOID provider profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md).

- Planned pipeline folder: `ebwoid-issuer`.
- Do not publish EBWOID issuers under §7.7 or under folder `ebwoid-provider`.
- The attestation remains a QEAA or PuB-EAA. This section is the pilot trust-anchor profile, not a replacement of the legal issuance form.

## 8. Digital Signature Implementation

### 8.1 JAdES Signature (compact JWS - TS 119 602)

#### Requirements
- **Format**: Attached compact JAdES Baseline B JWS, published as `list_of_trusted_lists.jws`
- **Standard**: ETSI TS 119 182-1

#### Implementation Steps
1. Create JWS header with algorithm
2. Build the schema-conformant LoTE JSON payload without a top-level signature member
3. Create JWS signature
4. Attach certificate chain in `x5c` header
5. Validate against JAdES Baseline B profile

The `.jws` file contains the compact serialization `BASE64URL(protected).BASE64URL(payload).BASE64URL(signature)`. The attached payload is the TS 119 602 JSON binding (`{"LoTE": ...}`); consumers verify the JWS before parsing that payload as a LoTE. The existing `.json` endpoint remains available in its legacy compatibility-wrapper format and is not itself valid against the ETSI JSON schema.

For the legacy JSON wrapper and XML lists, the LoTL publication validator
verifies the list signature and builds a certificate path to the certificate in
the corresponding LoTL pointer. The embedded chain starts with the signer;
intermediates may follow, and the trusted certificate need not be embedded.
A directly trusted signing certificate is also accepted. This check does not
perform revocation checking or apply service-specific authorization policies.
It validates list signatures, not WIA signatures or their LoTE authorization.
The current XAdES dependency may reject signatures that include additional
certificate digests in `SigningCertificate` or `SigningCertificateV2`, even
when the certificate path is valid.

### 8.2 XAdES Signature (XML - TS 119 612/602)

#### Requirements
- **Format**: XAdES Baseline B
- **Standard**: ETSI EN 319 132-1
- **Type**: Enveloped signature
- **Canonicalization**: Exclusive XML Canonicalization

#### Signature Structure
```xml
<Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
  <SignedInfo>
    <CanonicalizationMethod Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>
    <SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>
    <Reference URI="">
      <Transforms>
        <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
        <Transform Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>
      </Transforms>
      <DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/>
      <DigestValue>...</DigestValue>
    </Reference>
  </SignedInfo>
  <SignatureValue>...</SignatureValue>
  <KeyInfo>
    <X509Data>
      <X509Certificate>...</X509Certificate>
    </X509Data>
  </KeyInfo>
</Signature>
```

### 8.3 Certificate Requirements

#### Subject DN Requirements
- **Country code**: Must match Scheme Territory
- **Organization**: Must match Scheme Operator Name

#### Key Usage
- Digital signature
- Non-repudiation

## 9. Distribution and Transport

### 9.1 HTTP Transport

#### 9.1.1 MIME Types

**XML (TS 119 612):**
```
Content-Type: application/vnd.etsi.tsl+xml
```

**JSON (TS 119 602):**
```
Content-Type: application/json
# Or specific:
Content-Type: application/vnd.etsi.lote+json
```

#### 9.1.2 HTTP Headers

```
HTTP/1.1 200 OK
Content-Type: application/vnd.etsi.tsl+xml
Content-Length: 12345
Last-Modified: Wed, 01 Jan 2025 00:00:00 GMT
ETag: "tsl-version-1"
Cache-Control: max-age=3600
```

#### 9.1.3 Distribution Points

**XML:**
```xml
<DistributionPoints>
  <DistributionPoint>
    <URI>https://trust-list.example.org/tsl/tsl.xml</URI>
  </DistributionPoint>
</DistributionPoints>
```

**JSON** (`ListAndSchemeInformation` / `1960201` key names):
```json
{
  "LoTE": {
    "ListAndSchemeInformation": {
      "DistributionPoints": [
        "https://trust-list.example.org/lote/pid-providers.json"
      ]
    }
  }
}
```

### 9.2 Availability Requirements

- Minimum 99.9% availability
- 24/7 operation
- Redundant distribution points
- Load balancing support

### 9.3 Update Frequency

- Daily updates for status changes
- Weekly full updates
- Emergency updates within 1 hour
- Notification of updates

## 10. Examples

For **procedures for authenticating and using trusted lists** (LoTL and EUMS national trusted lists when validating trust service outputs), see **ETSI TS 119 615** clause 4 (e.g. PRO-4.1 authenticating the EC compiled list of trusted lists, PRO-4.2 authenticating an EUMS trusted list, PRO-4.3 obtaining listed services matching a certificate, and subsequent determination procedures). This profile does not duplicate those normative procedures.

### 10.1 Complete XML TSL Example (TS 119 612)

See section 5.2 for complete XML example.

### 10.2 Complete JSON LoTE Example (TS 119 602)

See section 6.2 for complete JSON example.

### 10.3 Service with history (Pub-EAA) — `TrustedEntityService` fragment

`ServiceHistory` is an **array** of `ServiceHistoryInstance` objects. `ServiceDigitalIdentity` uses `X509Certificates` (array of `PKIOb` with `val`) and optional `X509SKIs` as in the ETSI JSON schema.

```json
{
  "ServiceInformation": {
    "ServiceTypeIdentifier": "http://uri.etsi.org/19602/SvcType/PubEAA/Issuance",
    "ServiceName": [
      { "lang": "en", "value": "Pub-EAA Issuance Service" }
    ],
    "ServiceDigitalIdentity": {
      "X509Certificates": [{ "val": "MIIF…" }]
    },
    "ServiceStatus": "http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/notified",
    "StatusStartingTime": "2025-01-01T00:00:00Z"
  },
  "ServiceHistory": [
    {
      "ServiceName": [
        { "lang": "en", "value": "Pub-EAA Issuance Service" }
      ],
      "ServiceDigitalIdentity": {
        "X509SKIs": ["a1b2c3…"]
      },
      "ServiceStatus": "http://uri.etsi.org/19602/PubEAAProvidersList/SvcStatus/withdrawn",
      "StatusStartingTime": "2024-06-01T00:00:00Z"
    }
  ]
}
```

## 11. Testing and Validation

### 11.1 XML Schema Validation

```bash
# Validate TSL against official ETSI schema
xmllint --schema https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd tsl.xml
```

### 11.2 JSON Schema Validation

```bash
# Using ajv-cli
ajv validate -s lote-schema.json -d lote.json

# Using Python
python -m jsonschema lote.json lote-schema.json
```

### 11.3 Signature Validation

#### XAdES Validation
```bash
xmlsec1 --verify --pubkey-cert-pem cert.pem tsl.xml
```

#### JAdES Validation
Use appropriate JAdES validation library (see section 12).

### 11.4 Profile-Specific Validation Checklists

#### PID Providers List
- [ ] LoTE type URI is correct
- [ ] Status determination approach URI is correct
- [ ] Scheme type/community/rules URI is correct
- [ ] ServiceStatus is NOT present
- [ ] StatusStartingTime is NOT present
- [ ] HistoricalInformationPeriod is NOT present
- [ ] Next update is within 6 months
- [ ] Signature is Compact JAdES Baseline B

#### Wallet Providers List
- [ ] LoTE type URI is correct
- [ ] ServiceUniqueIdentifier extension is present
- [ ] Other requirements similar to PID Providers

#### Pub-EAA Providers List
- [ ] LoTE type URI is correct
- [ ] ServiceStatus is present
- [ ] StatusStartingTime is present
- [ ] HistoricalInformationPeriod is `65535`
- [ ] Service history uses X509SKI (not X509Certificate)

#### WRPAC Providers List
- [ ] LoTE type URI is `http://uri.etsi.org/19602/LoTEType/EUWRPACProvidersList`
- [ ] Status determination approach URI is correct
- [ ] Scheme type/community/rules URI is correct
- [ ] Service type URIs match Annex F (Issuance / Revocation)
- [ ] Trust anchors are Access CA certificates used to validate Access Certificates
- [ ] Next update is within 6 months
- [ ] Signature is Compact JAdES Baseline B (JSON only per Annex F)

#### WRPRC Providers List
- [ ] LoTE type URI is `http://uri.etsi.org/19602/LoTEType/EUWRPRCProvidersList`
- [ ] Status determination approach URI is correct
- [ ] Scheme type/community/rules URI is correct
- [ ] Service type URIs match Annex G (Issuance / Revocation)
- [ ] Trust anchors are Registration Certificate Provider certificates used to validate registration certificates
- [ ] Next update is within 6 months
- [ ] Signature is Compact JAdES Baseline B (JSON only per Annex G)

#### Registrars and Registers List (pipeline folder `ebwoid-provider`)
- [ ] LoTE type URI is `http://uri.etsi.org/19602/LoTEType/EURegistrarsAndRegistersList`
- [ ] Status determination approach URI is correct
- [ ] Scheme type/community/rules URI is correct
- [ ] Service type URI is `http://uri.etsi.org/19602/SvcType/Register`
- [ ] Entries identify authoritative registrars/registers used for relying-party registration and entitlement discovery — **not** EBWOID issuers ([EBW trust framework](../task2-trust-framework/european-business-wallet-trust-framework.md#lotl--lote-mapping-do-not-confuse-the-names))
- [ ] Next update is within 6 months
- [ ] Signature is Compact JAdES Baseline B (JSON only per Annex I)

#### EBWOID Providers List (WE BUILD extension; pipeline folder `ebwoid-issuer`)
- [ ] Profile applied: [EBWOID provider profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md)
- [ ] LoTE type URI is `http://uri.etsi.org/19602/LoTEType/EUEBWOIDProvidersList` (not registered in TS 119 602 v1.1.1)
- [ ] Entries are EBWOID issuers, not registrars, and not PID providers
- [ ] The list is not published in folder `ebwoid-provider`
- [ ] Signature is Compact JAdES Baseline B

## Implementation Checklist

### Core Implementation
- [ ] Choose standard (TS 119 612 or TS 119 602)
- [ ] Choose format (XML or JSON)
- [ ] Schema integration
- [ ] Data model implementation
- [ ] Multilingual support
- [ ] Date-time handling

### Profile Implementation
- [ ] PID Providers profile
- [ ] Wallet Providers profile
- [x] WRPAC Providers profile
- [x] WRPRC Providers profile
- [ ] Pub-EAA Providers profile
- [x] Registrars and Registers profile
- [ ] EBWOID Providers profile (WE BUILD extension; [EBWOID provider profile](../task1-use-cases/subtask1-1-onboarding/EBWOID-provider-profile.md))

### Signature Implementation
- [ ] XAdES signature generation (XML)
- [ ] XAdES signature validation (XML)
- [ ] JAdES signature generation (JSON)
- [ ] JAdES signature validation (JSON)

### Distribution and Management
- [ ] Distribution points implementation
- [ ] HTTP/HTTPS transport
- [ ] Update mechanisms
- [ ] Version control
- [ ] List consumption API

## References

### Standards
- [ETSI TS 119 612 v2.4.1](https://www.etsi.org/deliver/etsi_ts/119600_119699/119612/02.04.01_60/ts_119612v020401p.pdf)
- [ETSI TS 119 602 v1.1.1](https://www.etsi.org/deliver/etsi_ts/119600_119699/119602/01.01.01_60/ts_119602v010101p.pdf)
- [ETSI TS 119 182-1](https://www.etsi.org/deliver/etsi_ts/119100_119199/11918201/01.02.01_60/ts_11918201v010201p.pdf) - JAdES
- [ETSI EN 319 132-1](https://www.etsi.org/deliver/etsi_en/319100_319199/31913201/01.03.01_60/en_31913201v010301p.pdf) - XAdES

### Schema Repositories
- [ETSI TS 119 612 XSD Schema](https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_xsd.xsd)
- [ETSI TS 119 612 SIE XSD Schema](https://forge.etsi.org/rep/esi/x19_612_trusted_lists/-/raw/v2.4.1/19612_sie_xsd.xsd)
- [ETSI TS 119 602 JSON/XML Schema](https://forge.etsi.org/rep/esi/x19_60201_lists_of_trusted_entities)

### Tools
- [Trusted List Manager non-EU](https://ec.europa.eu/digital-building-blocks/sites/display/TLSO/Trusted+List+Manager+non-EU)

### External Resources
- [eIDAS Dashboard validation tests](https://eidas.ec.europa.eu/efda/validation-tests) – TL validation against official eIDAS requirements

### Regulations
- [Regulation (EU) No 910/2014](https://eur-lex.europa.eu/eli/reg/2014/910/oj) - eIDAS
- [Commission Implementing Regulation (EU) 2024/2980](https://eur-lex.europa.eu/eli/reg_impl/2024/2980/oj)
- [Commission Implementing Regulation (EU) 2025/1569](https://eur-lex.europa.eu/eli/reg_impl/2025/1569/oj)
- [Commission Implementing Regulation (EU) 2025/2164](https://eur-lex.europa.eu/eli/reg_impl/2025/2164/oj) – trusted lists / TS 119 612 (marked Done in ARF v3.0.0 STS list)

---

**Document Version**: 1.1  
**Last Updated**: 2025-02-02  
**ARF alignment**: v3.0.0 (ETSI TS 119 602 title "Lists of trusted entities; Data model" V1.1.1 (2025-11); Annex H for Pub-EAA Providers only; national non-qualified EAA and QEAA on TS 119 612 / CIR 2025/2164, distinguished by `Svctype/EAA` vs `Svctype/EAA/Q`)

