"""Validate unsigned LoTE JSON (LoTL) for TS 119 602-1 / ``1960201`` interop.

- **JSON Schema** via ``jsonschema``:
  - default: vendored official ETSI ``1960201_json_schema.json`` (with local RFC refs),
  - override: ``LOTE_JSON_SCHEMA`` path,
  - fallback: local subset schema if official schema is unavailable.
- **Semantic checks** — required fields, LoTL profile, ISO-8601 datetimes, pointer / qualifier invariants
  (aligned with ``sirosfoundation/g119612`` ``ListOfTrustedEntities.Validate`` where applicable).
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Generator

from tools.lotl.lotl_profile import (
    electronic_address_errors,
    pointer_mime_type_errors,
    postal_address_errors,
    scheme_name_errors,
)
from tools.lotl.settings import (
    LOTL_LOTE_TYPE_URI,
    LOTL_SCHEME_RULES_URI,
    TL_TYPE_TO_REFERENCE_URI,
)

_SUBSET_NAME = "1960201_lote_lotl_subset.schema.json"
_OPTIONAL_OFFICIAL = "1960201_json_schema.json"


def get_schemas_dir() -> Path:
    return Path(__file__).resolve().parent / "schemas"


def _load_json(path: Path) -> Any:
    import json

    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _iter_validation_errors(
    instance: Any,
    schema: Any,
) -> Generator[str, None, None]:
    try:
        from jsonschema import FormatChecker, validators
    except ImportError:
        yield (
            "JSON Schema validation could not be performed because the "
            "'jsonschema' package is not installed"
        )
        return

    validator_cls = validators.validator_for(schema)
    validator_cls.check_schema(schema)
    v = validator_cls(schema, format_checker=FormatChecker())
    for e in v.iter_errors(instance):
        path = " / ".join(str(p) for p in e.absolute_path) or "$"
        yield f"{path}: {e.message}"


def validate_json_schema(
    document: dict[str, Any],
    *,
    schema: dict[str, Any],
) -> list[str]:
    """Validate ``document`` with the given JSON Schema. Returns a list of messages."""
    return list(_iter_validation_errors(document, schema))


def _subset_schema() -> dict[str, Any]:
    return _load_json(get_schemas_dir() / _SUBSET_NAME)


def _optional_official_schema_path() -> Path | None:
    env = os.environ.get("LOTE_JSON_SCHEMA", "").strip()
    if env:
        p = Path(env)
        return p if p.is_file() else None
    p = get_schemas_dir() / _OPTIONAL_OFFICIAL
    return p if p.is_file() else None


def _validate_datetime_utc(s: str, name: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(s, str) or not s:
        return [f"{name} must be a non-empty string"]
    if not re.match(
        r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$",
        s,
    ):
        errors.append(
            f"{name} must be a UTC instant in form YYYY-MM-DDThh:mm:ssZ (TS 119 602 clause 6.1.3)"
        )
        return errors
    try:
        t = s[:-1] + "+00:00" if s.endswith("Z") else s
        datetime.fromisoformat(t)
    except ValueError:
        errors.append(f"{name} is not a valid date-time: {s!r}")
    return errors


def _validate_list_and_scheme(s: Any) -> list[str]:
    if not isinstance(s, dict):
        return ["ListAndSchemeInformation must be an object"]
    err: list[str] = []
    for req in (
        "LoTEVersionIdentifier",
        "LoTESequenceNumber",
        "LoTEType",
        "SchemeOperatorName",
        "SchemeOperatorAddress",
        "SchemeTypeCommunityRules",
        "PolicyOrLegalNotice",
        "ListIssueDateTime",
        "NextUpdate",
    ):
        if req not in s:
            err.append(f"ListAndSchemeInformation missing required field: {req}")
    if err:
        return err
    if not isinstance(s.get("LoTEVersionIdentifier"), int):
        err.append("LoTEVersionIdentifier must be an integer")
    if not isinstance(s.get("LoTESequenceNumber"), int):
        err.append("LoTESequenceNumber must be an integer")
    lote_type = s.get("LoTEType", "")
    if lote_type != LOTL_LOTE_TYPE_URI:
        err.append(
            f"ListAndSchemeInformation.LoTEType must be the EU LoTL type "
            f"{LOTL_LOTE_TYPE_URI!r} for this LoTL producer (got {lote_type!r})"
        )
    if not s.get("SchemeOperatorName"):
        err.append("SchemeOperatorName must be a non-empty name set")
    rules = s.get("SchemeTypeCommunityRules")
    if not isinstance(rules, list) or not rules:
        err.append(
            "SchemeTypeCommunityRules must be a non-empty array "
            "(TS 119 602 Table 1 explicit scheme / issue #174)"
        )
    else:
        rule_uris = []
        for i, item in enumerate(rules):
            if isinstance(item, dict) and item.get("uriValue"):
                rule_uris.append(str(item["uriValue"]))
            elif isinstance(item, str) and item.strip():
                rule_uris.append(item.strip())
            else:
                err.append(
                    f"SchemeTypeCommunityRules[{i}] must carry uriValue "
                    "(NonEmptyMultiLangURI)"
                )
        if rule_uris and LOTL_SCHEME_RULES_URI not in rule_uris:
            err.append(
                f"SchemeTypeCommunityRules must include {LOTL_SCHEME_RULES_URI!r}"
            )
    policy = s.get("PolicyOrLegalNotice")
    if not isinstance(policy, list) or not policy:
        err.append(
            "PolicyOrLegalNotice must be a non-empty array "
            "(TS 119 602 Table 1 explicit scheme / issue #174)"
        )
    else:
        for i, item in enumerate(policy):
            if not isinstance(item, dict):
                err.append(f"PolicyOrLegalNotice[{i}] must be an object")
                continue
            if not item.get("LoTELegalNotice") and not item.get("LoTEPolicy"):
                err.append(
                    f"PolicyOrLegalNotice[{i}] must include LoTELegalNotice or LoTEPolicy"
                )
    err.extend(
        _validate_datetime_utc(s.get("ListIssueDateTime", ""), "ListIssueDateTime")
    )
    err.extend(_validate_datetime_utc(s.get("NextUpdate", ""), "NextUpdate"))
    addr = s.get("SchemeOperatorAddress")
    if not isinstance(addr, dict):
        err.append("SchemeOperatorAddress must be an object")
    else:
        for k in ("SchemeOperatorPostalAddress", "SchemeOperatorElectronicAddress"):
            if k not in addr or not isinstance(addr[k], list):
                err.append(f"SchemeOperatorAddress must contain a {k} array")
        eaddr = addr.get("SchemeOperatorElectronicAddress", [])
        if isinstance(eaddr, list):
            for i, m in enumerate(eaddr):
                if not isinstance(m, dict) or "uriValue" not in m:
                    err.append(
                        f"SchemeOperatorElectronicAddress[{i}] must be NonEmptyMultiLangURI "
                        "with uriValue"
                    )
            err.extend(
                electronic_address_errors(
                    [str(m.get("uriValue", "")) for m in eaddr if isinstance(m, dict)],
                    "SchemeOperatorElectronicAddress",
                )
            )
        postal = addr.get("SchemeOperatorPostalAddress", [])
        for i, pa in enumerate(postal if isinstance(postal, list) else []):
            if isinstance(pa, dict):
                err.extend(
                    postal_address_errors(
                        {k: pa.get(k) for k in ("StreetAddress", "Locality", "Country")},
                        f"SchemeOperatorPostalAddress[{i}]",
                    )
                )
    dps = s.get("DistributionPoints", [])
    if dps is not None:
        if not isinstance(dps, list):
            err.append("DistributionPoints must be an array of URI strings")
        else:
            for i, u in enumerate(dps):
                if not isinstance(u, str) or not u.strip():
                    err.append(
                        f"DistributionPoints[{i}] must be a non-empty string (URI per clause 6.3.16)"
                    )
    ptrs = s.get("PointersToOtherLoTE", [])
    if not isinstance(ptrs, list):
        return err + ["PointersToOtherLoTE must be an array"]
    for i, p in enumerate(ptrs):
        if not isinstance(p, dict):
            err.append(f"PointersToOtherLoTE[{i}] must be an object")
            continue
        if not p.get("LoTELocation"):
            err.append(f"PointersToOtherLoTE[{i}].LoTELocation is required and non-empty")
        sdis = p.get("ServiceDigitalIdentities", [])
        if not isinstance(sdis, list) or not sdis:
            err.append(
                f"PointersToOtherLoTE[{i}] must include a non-empty ServiceDigitalIdentities array "
                "(clause 6.3.13)"
            )
        quals = p.get("LoTEQualifiers", [])
        if not isinstance(quals, list) or not quals:
            err.append(
                f"PointersToOtherLoTE[{i}] must have a non-empty LoTEQualifiers array (clause 6.3.13)"
            )
        else:
            for j, q in enumerate(quals):
                if not isinstance(q, dict):
                    err.append(f"PointersToOtherLoTE[{i}].LoTEQualifiers[{j}] must be an object")
                    continue
                for qk in ("LoTEType", "SchemeOperatorName", "MimeType"):
                    if not q.get(qk):
                        err.append(
                            f"PointersToOtherLoTE[{i}].LoTEQualifiers[{j}].{qk} is required"
                        )
                # Referenced list type: known to our policy map (includes qeaa TSL EUgeneric)
                qt = q.get("LoTEType")
                if isinstance(qt, str) and qt not in set(TL_TYPE_TO_REFERENCE_URI.values()):
                    err.append(
                        f"PointersToOtherLoTE[{i}].LoTEQualifiers[{j}].LoTEType "
                        f"is not a known TL/LoTE type URI: {qt!r}"
                    )
                err.extend(
                    pointer_mime_type_errors(
                        f"PointersToOtherLoTE[{i}].LoTEQualifiers[{j}]",
                        qt if isinstance(qt, str) else None,
                        [str(q["MimeType"])] if q.get("MimeType") else [],
                    )
                )
    names = s.get("SchemeName")
    if isinstance(names, list):
        err.extend(
            scheme_name_errors(
                [str(n.get("value", "")) for n in names if isinstance(n, dict)],
                s.get("SchemeTerritory"),
            )
        )
    return err


def validate_lote_semantics(lote: dict[str, Any]) -> list[str]:
    """g119612-style + LoTL policy checks (no ``TrustedEntitiesList`` for LoTL-only)."""
    if not isinstance(lote, dict):
        return ["LoTE value must be an object"]
    if "ListAndSchemeInformation" not in lote:
        return ['LoTE must contain "ListAndSchemeInformation"']
    err = _validate_list_and_scheme(lote["ListAndSchemeInformation"])
    if "TrustedEntitiesList" in lote:
        err.append(
            "This LoTL producer must not include TrustedEntitiesList in JSON (use pointers only)"
        )
    if set(lote.keys()) != {"ListAndSchemeInformation"}:
        err.append(
            f"LoTE for LoTL must contain only ListAndSchemeInformation, got {set(lote.keys())!r}"
        )
    return err


def extract_unsigned_lote(
    data: dict[str, Any],
) -> dict[str, Any] | None:
    """Return the ``LoTE`` object, tolerating a signed JAdES wrapper (``signature`` key)."""
    if "LoTE" in data and isinstance(data["LoTE"], dict):
        return data["LoTE"]
    return None


def validate_unsigned_lote_root(document: dict[str, Any]) -> list[str]:
    """
    Validate the root **unsigned** document ``{"LoTE": {...}}`` (no ``signature``), or
    extract ``LoTE`` from a full signed file.
    """
    if "signature" in document and "LoTE" in document:
        inner = {"LoTE": document["LoTE"]}
    elif "LoTE" in document and isinstance(document.get("LoTE"), dict):
        inner = document
    else:
        return ['Root must contain a "LoTE" object (signed files may add "signature")']
    if not isinstance(document.get("LoTE", {}), dict):
        return ["LoTE must be an object"]
    return validate_lote_json(inner)


def validate_lote_json(document: dict[str, Any]) -> list[str]:
    """Run JSON Schema validation (official preferred) and semantic checks.

    ``document`` is ``{"LoTE": {...}}`` (unsigned only).
    """
    errors: list[str] = []
    off = _optional_official_schema_path()
    if off is not None:
        try:
            official = _load_json(off)
            if isinstance(official, dict) and "$id" not in official:
                # Ensure relative $ref (e.g. rfcs/rfc7517.json) resolve from file location.
                official = dict(official)
                official["$id"] = off.resolve().as_uri()
            errors.extend(validate_json_schema(document, schema=official))
        except (OSError, json.JSONDecodeError, ValueError) as e:
            errors.append(f"Failed to load official schema, falling back to subset: {e}")
            errors.extend(validate_json_schema(document, schema=_subset_schema()))
    else:
        errors.extend(validate_json_schema(document, schema=_subset_schema()))
    lote = document.get("LoTE", {})
    if isinstance(lote, dict):
        errors.extend(validate_lote_semantics(lote))
    return errors
