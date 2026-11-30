"""Tests for vendored TS 119 602 LoTE XSD validation."""

from __future__ import annotations

from tools.lotl.lote_xml_validate import get_lote_xsd_path, validate_lote_against_xsd


def test_lote_xsd_is_vendored() -> None:
    assert get_lote_xsd_path().is_file()


def test_wrong_root_fails_xsd() -> None:
    xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <TrustedEntitiesList xmlns="http://uri.etsi.org/019602/v1#" Id="x" LOTETag="http://example/tag"/>
    """
    errors = validate_lote_against_xsd(xml)
    assert errors
    assert any("LoTE XSD:" in e or "TrustedEntitiesList" in e for e in errors)


def test_minimal_list_of_trusted_entities_loads_schema() -> None:
    # Not fully schema-valid (missing children), but root name is accepted by XSD
    # as the document element; expect child/content errors rather than load failure.
    xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <ListOfTrustedEntities xmlns="http://uri.etsi.org/019602/v1#"
        xmlns:ds="http://www.w3.org/2000/09/xmldsig#"
        Id="root-1" LOTETag="http://example/tag">
      <ListAndSchemeInformation>
        <LoTEVersionIdentifier>1</LoTEVersionIdentifier>
        <LoTESequenceNumber>1</LoTESequenceNumber>
        <SchemeOperatorName>
          <Name xml:lang="en">WP4</Name>
        </SchemeOperatorName>
        <ListIssueDateTime>2026-01-01T00:00:00Z</ListIssueDateTime>
        <NextUpdate><dateTime>2026-07-01T00:00:00Z</dateTime></NextUpdate>
      </ListAndSchemeInformation>
    </ListOfTrustedEntities>
    """
    errors = validate_lote_against_xsd(xml)
    assert not any("Failed to load" in e for e in errors)
