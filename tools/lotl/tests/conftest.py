"""Pytest fixtures for LoTL tests."""

import sys
from pathlib import Path

# Add project root to path so tools.lotl can be imported
_project_root = Path(__file__).resolve().parents[2]  # tools/lotl/tests -> wp4-trust-group
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import tempfile

import pytest

from tools.lotl.settings import LOTL_SCHEME_OPERATOR_NAME, LOTL_SCHEME_TERRITORY
from tools.lotl.tl_entry import TLEntry


def make_self_signed_cert_pem(
    *,
    not_before_days: int,
    not_after_days: int,
) -> bytes:
    """Return a self-signed ECDSA P-256 certificate PEM with the given validity window."""
    import datetime

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    now = datetime.datetime.now(datetime.timezone.utc)
    subject = issuer = x509.Name(
        [
            x509.NameAttribute(NameOID.COUNTRY_NAME, LOTL_SCHEME_TERRITORY),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, LOTL_SCHEME_OPERATOR_NAME),
            x509.NameAttribute(NameOID.COMMON_NAME, "LoTL Test Cert"),
        ]
    )
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(1)
        .not_valid_before(now + datetime.timedelta(days=not_before_days))
        .not_valid_after(now + datetime.timedelta(days=not_after_days))
        .sign(key, hashes.SHA256())
    )
    return cert.public_bytes(serialization.Encoding.PEM)


@pytest.fixture
def valid_cert_pem() -> str:
    """Currently valid self-signed certificate PEM."""
    return make_self_signed_cert_pem(not_before_days=-1, not_after_days=30).decode()


@pytest.fixture
def expired_cert_pem() -> str:
    """Already-expired self-signed certificate PEM."""
    return make_self_signed_cert_pem(not_before_days=-60, not_after_days=-1).decode()


@pytest.fixture
def signing_key_and_cert(tmp_path: Path) -> tuple[Path, Path]:
    """Generate a temporary EC P-256 key and self-signed certificate (LoTL default key type)."""
    import datetime

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    pubkey = key.public_key()
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, LOTL_SCHEME_TERRITORY),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, LOTL_SCHEME_OPERATOR_NAME),
        x509.NameAttribute(NameOID.COMMON_NAME, "LoTL Test Signer"),
    ])
    now = datetime.datetime.utcnow()
    cert_builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(pubkey)
        .serial_number(1)
        .not_valid_before(now)
        .not_valid_after(now + datetime.timedelta(days=365))
    )
    # Add extensions required for signxml cert validation
    ski = x509.SubjectKeyIdentifier.from_public_key(pubkey)
    cert_builder = cert_builder.add_extension(ski, critical=False)
    cert_builder = cert_builder.add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_public_key(pubkey),
        critical=False,
    )
    cert_builder = cert_builder.add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True,
    )
    cert_builder = cert_builder.add_extension(
        x509.KeyUsage(
            digital_signature=True,
            key_encipherment=False,
            content_commitment=False,
            data_encipherment=False,
            key_agreement=False,
            key_cert_sign=False,
            crl_sign=False,
            encipher_only=False,
            decipher_only=False,
        ),
        critical=True,
    )
    cert_builder = cert_builder.add_extension(
        x509.SubjectAlternativeName([x509.DNSName("localhost")]),
        critical=False,
    )
    cert = cert_builder.sign(key, hashes.SHA256())

    key_path = tmp_path / "key.pem"
    cert_path = tmp_path / "cert.pem"
    key_path.write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ))
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return key_path, cert_path


@pytest.fixture
def sample_tl_entry(signing_key_and_cert: tuple[Path, Path]) -> TLEntry:
    """Sample TL entry for tests."""
    _key_path, cert_path = signing_key_and_cert
    return TLEntry(
        tl_type="pid-provider",
        participant_id="example-tlp",
        tl_url="https://example.com/pid_providers.json",
        tl_url_xml="https://example.com/pid_providers.xml",
        trust_anchor=cert_path.read_text(),
        metadata={"operator_name": "Example TLP", "country": "IT"},
    )


@pytest.fixture
def tl_entries_dir(tmp_path: Path, sample_tl_entry: TLEntry) -> Path:
    """Create a temporary tl_entries directory with sample entry."""
    import json

    entry_dir = tmp_path / "pid-provider"
    entry_dir.mkdir()
    entry_file = entry_dir / "example-tlp.json"
    entry_file.write_text(
        json.dumps({
            "tl_url": sample_tl_entry.tl_url,
            "tl_url_xml": sample_tl_entry.tl_url_xml,
            "trust_anchor": sample_tl_entry.trust_anchor,
            "metadata": sample_tl_entry.metadata,
        }, indent=2)
    )
    return tmp_path
