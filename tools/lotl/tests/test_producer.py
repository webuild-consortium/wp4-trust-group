"""Tests for producer."""

import base64
import json
from pathlib import Path

import pytest
from unittest.mock import patch

from tools.lotl.producer import get_next_sequence_number, produce
from tools.lotl.settings import (
    LOTL_JSON_FILENAME,
    LOTL_JWS_FILENAME,
    LOTL_TSL_TYPE_URI,
    LOTL_XML_FILENAME,
    NS_TSL,
)


def test_produce_validate_only(tl_entries_dir: Path, tmp_path: Path) -> None:
    """validate_only exits 0 without signing."""
    code = produce(
        tl_entries_dir=tl_entries_dir,
        output_dir=tmp_path,
        validate_only=True,
    )
    assert code == 0


def test_produce_rejects_expired_signing_cert(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
    expired_cert_pem: str,
) -> None:
    """Produce fails when the LoTL signing certificate is expired."""
    key_path, _cert_path = signing_key_and_cert
    code = produce(
        tl_entries_dir=tl_entries_dir,
        output_dir=tmp_path,
        signing_key=key_path.read_text(),
        signing_cert=expired_cert_pem,
    )
    assert code == 1


def test_produce_rejects_scheme_operator_cert_mismatch(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """Produce fails when SchemeOperatorName does not match signing cert O (#175)."""
    key_path, cert_path = signing_key_and_cert
    with patch(
        "tools.lotl.producer.generate_lotl_json",
        side_effect=lambda *a, **k: __import__(
            "tools.lotl.json_generator", fromlist=["generate_lotl_json"]
        ).generate_lotl_json(
            *a,
            **{
                **k,
                "scheme_operator_name": "WE BUILD WP4 Trust Group",
            },
        ),
    ):
        code = produce(
            tl_entries_dir=tl_entries_dir,
            output_dir=tmp_path,
            signing_key=key_path.read_text(),
            signing_cert=cert_path.read_text(),
        )
    assert code == 1


def test_produce_requires_signing(tl_entries_dir: Path, tmp_path: Path) -> None:
    """Produce without key/cert returns 1."""
    code = produce(
        tl_entries_dir=tl_entries_dir,
        output_dir=tmp_path,
        signing_key=None,
        signing_cert=None,
        validate_only=False,
    )
    assert code == 1


def test_produce_success(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """Produce creates signed JSON and XML."""
    key_path, cert_path = signing_key_and_cert
    code = produce(
        tl_entries_dir=tl_entries_dir,
        output_dir=tmp_path,
        signing_key=key_path.read_text(),
        signing_cert=cert_path.read_text(),
    )
    assert code == 0
    json_path = tmp_path / LOTL_JSON_FILENAME
    jws_path = tmp_path / LOTL_JWS_FILENAME
    xml_path = tmp_path / LOTL_XML_FILENAME
    assert json_path.exists()
    assert jws_path.exists()
    assert xml_path.exists()
    data = json.loads(json_path.read_text())
    assert "signature" in data
    assert "LoTE" in data
    compact_parts = jws_path.read_text(encoding="ascii").split(".")
    assert len(compact_parts) == 3
    payload_b64 = compact_parts[1]
    payload_b64 += "=" * ((4 - len(payload_b64) % 4) % 4)
    jws_payload = json.loads(base64.urlsafe_b64decode(payload_b64))
    assert jws_payload == {"LoTE": data["LoTE"]}
    assert data["signature"] == {
        "protected": compact_parts[0],
        "signature": compact_parts[2],
    }
    xml_text = xml_path.read_bytes()
    assert LOTL_TSL_TYPE_URI.encode() in xml_text
    assert b"PointersToOtherTSL" in xml_text
    assert b"OtherTSLPointer" in xml_text
    assert NS_TSL.encode() in xml_text


def test_get_next_sequence_number_from_json_legacy_pilot_shape(tmp_path: Path) -> None:
    """Read sequence from pre-migration (pilot) JSON shape."""
    (tmp_path / LOTL_JSON_FILENAME).write_text(
        json.dumps({"schemeInformation": {"loteSequenceNumber": 7}})
    )
    assert get_next_sequence_number(tmp_path) == 8


def test_get_next_sequence_number_empty(tmp_path: Path) -> None:
    """No existing LoTL returns 1."""
    assert get_next_sequence_number(tmp_path) == 1


def test_get_next_sequence_number_from_json(tmp_path: Path) -> None:
    """Read sequence from existing JSON."""
    (tmp_path / LOTL_JSON_FILENAME).write_text(
        json.dumps(
            {"LoTE": {"ListAndSchemeInformation": {"LoTESequenceNumber": 5}}}
        )
    )
    assert get_next_sequence_number(tmp_path) == 6


def test_get_next_sequence_number_from_xml(tmp_path: Path) -> None:
    """Read sequence from existing XML (legacy 19612 namespace)."""
    xml_content = """<?xml version="1.0"?>
<TrustServiceStatusList xmlns="http://uri.etsi.org/19612/v2.4.1#">
  <SchemeInformation>
    <TSLSequenceNumber>3</TSLSequenceNumber>
  </SchemeInformation>
</TrustServiceStatusList>"""
    (tmp_path / LOTL_XML_FILENAME).write_text(xml_content)
    assert get_next_sequence_number(tmp_path) == 4


def test_get_next_sequence_number_from_xml_02231(tmp_path: Path) -> None:
    """Read sequence from TS 119 612 namespace XML."""
    xml_content = f"""<?xml version="1.0"?>
<TrustServiceStatusList xmlns="{NS_TSL}">
  <SchemeInformation>
    <TSLSequenceNumber>9</TSLSequenceNumber>
  </SchemeInformation>
</TrustServiceStatusList>"""
    (tmp_path / LOTL_XML_FILENAME).write_text(xml_content)
    assert get_next_sequence_number(tmp_path) == 10


def test_produce_validation_failure(tmp_path: Path) -> None:
    """Produce with invalid tl_entries exits 1."""
    (tmp_path / "pid-provider").mkdir()
    (tmp_path / "pid-provider" / "bad.json").write_text('{"tl_url": "x"}')  # missing trust_anchor
    code = produce(tl_entries_dir=tmp_path, output_dir=tmp_path, validate_only=False)
    assert code == 1


def test_produce_empty_entries_returns_one(
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """Produce fails clearly when no TL entries are available."""
    key_path, cert_path = signing_key_and_cert
    code = produce(
        tl_entries_dir=tmp_path,
        output_dir=tmp_path,
        signing_key=key_path.read_text(),
        signing_cert=cert_path.read_text(),
        validate_only=False,
    )
    assert code == 1


def test_produce_generation_exception_returns_one(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """Generation exceptions are handled as non-zero exit."""
    from tools.lotl import producer

    key_path, cert_path = signing_key_and_cert
    with patch.object(producer, "generate_lotl_json", side_effect=RuntimeError("boom")):
        code = produce(
            tl_entries_dir=tl_entries_dir,
            output_dir=tmp_path,
            signing_key=key_path.read_text(),
            signing_cert=cert_path.read_text(),
        )
    assert code == 1


def test_produce_validation_exception_returns_one(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """Validation exceptions are handled as non-zero exit."""
    from tools.lotl import producer

    key_path, cert_path = signing_key_and_cert
    with patch.object(producer, "validate_lote_json", side_effect=RuntimeError("boom")):
        code = produce(
            tl_entries_dir=tl_entries_dir,
            output_dir=tmp_path,
            signing_key=key_path.read_text(),
            signing_cert=cert_path.read_text(),
        )
    assert code == 1


def test_produce_xml_validation_errors_returns_one(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """XML semantic/schema errors are handled as non-zero exit."""
    from tools.lotl import producer

    key_path, cert_path = signing_key_and_cert
    with patch.object(producer, "validate_lotl_xml", return_value=["bad xml"]):
        code = produce(
            tl_entries_dir=tl_entries_dir,
            output_dir=tmp_path,
            signing_key=key_path.read_text(),
            signing_cert=cert_path.read_text(),
        )
    assert code == 1


def test_produce_xml_validation_exception_returns_one(
    tl_entries_dir: Path,
    tmp_path: Path,
    signing_key_and_cert: tuple[Path, Path],
) -> None:
    """XML validation exceptions are handled as non-zero exit."""
    from tools.lotl import producer

    key_path, cert_path = signing_key_and_cert
    with patch.object(producer, "validate_lotl_xml", side_effect=RuntimeError("boom")):
        code = produce(
            tl_entries_dir=tl_entries_dir,
            output_dir=tmp_path,
            signing_key=key_path.read_text(),
            signing_cert=cert_path.read_text(),
        )
    assert code == 1
