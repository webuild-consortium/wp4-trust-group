"""Validate participant LoTE XML against the vendored TS 119 602 XSD.

Uses ``1960201_xsd_schema.xsd`` (offline imports: ``xml.xsd``,
``xmldsig-core-schema.xsd``), mirroring ``xml_validate.validate_against_xsd``
for the TS 119 612 LoTL schema.
"""

from __future__ import annotations

from pathlib import Path

from lxml import etree  # nosec B410

from tools.lotl.xml_safe import safe_fromstring, safe_parse


def get_schemas_dir() -> Path:
    return Path(__file__).resolve().parent / "schemas"


def get_lote_xsd_path() -> Path:
    return get_schemas_dir() / "1960201_xsd_schema.xsd"


def validate_lote_against_xsd(xml_content: bytes) -> list[str]:
    """Validate ``xml_content`` against the vendored TS 119 602 LoTE XSD."""
    xsd_path = get_lote_xsd_path()
    if not xsd_path.is_file():
        return [f"TS 119 602 LoTE XSD not found: {xsd_path}"]
    try:
        schema_doc = safe_parse(str(xsd_path))
        schema = etree.XMLSchema(schema_doc)
        doc = safe_fromstring(xml_content)
        if not schema.validate(doc):
            return [f"LoTE XSD: {e.message}" for e in schema.error_log]
    except etree.XMLSchemaParseError as e:
        return [f"Failed to load TS 119 602 LoTE XSD: {e}"]
    except etree.XMLSyntaxError as e:
        return [f"XML is not well-formed: {e}"]
    return []
