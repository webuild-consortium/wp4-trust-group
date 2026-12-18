"""CS-018 CRT-TV-04 CRL/OCSP checks for certificate paths."""

from __future__ import annotations

import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import ocsp
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from tools.lotl.cert_chain import validate_certificate_chain
from tools.lotl.cert_revocation import (
    check_certificate_revocation,
    check_path_revocation,
    clear_revocation_cache,
    crl_http_urls,
    ocsp_http_urls,
    path_certificates_and_issuers,
)


NOW = datetime.now(timezone.utc)


def _name(common_name: str) -> x509.Name:
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])


def make_ca(name: str = "issuer"):
    key = ec.generate_private_key(ec.SECP256R1())
    subject = _name(name)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(NOW - timedelta(days=1))
        .not_valid_after(NOW + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
        .sign(key, hashes.SHA256())
    )
    return key, cert


def make_leaf(issuer, *, crl_url=None, ocsp_url=None, serial=None):
    issuer_key, issuer_cert = issuer
    key = ec.generate_private_key(ec.SECP256R1())
    builder = (
        x509.CertificateBuilder()
        .subject_name(_name("leaf"))
        .issuer_name(issuer_cert.subject)
        .public_key(key.public_key())
        .serial_number(serial or x509.random_serial_number())
        .not_valid_before(NOW - timedelta(days=1))
        .not_valid_after(NOW + timedelta(days=10))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
    )
    if crl_url:
        builder = builder.add_extension(
            x509.CRLDistributionPoints(
                [
                    x509.DistributionPoint(
                        full_name=[x509.UniformResourceIdentifier(crl_url)],
                        relative_name=None,
                        reasons=None,
                        crl_issuer=None,
                    )
                ]
            ),
            critical=False,
        )
    if ocsp_url:
        builder = builder.add_extension(
            x509.AuthorityInformationAccess(
                [
                    x509.AccessDescription(
                        x509.AuthorityInformationAccessOID.OCSP,
                        x509.UniformResourceIdentifier(ocsp_url),
                    )
                ]
            ),
            critical=False,
        )
    return key, builder.sign(issuer_key, hashes.SHA256())


def make_crl(issuer, revoked_serials=(), *, next_update=None, last_update=None):
    issuer_key, issuer_cert = issuer
    builder = (
        x509.CertificateRevocationListBuilder()
        .issuer_name(issuer_cert.subject)
        .last_update(last_update or (NOW - timedelta(hours=1)))
        .next_update(next_update or (NOW + timedelta(days=1)))
    )
    for serial in revoked_serials:
        revoked = (
            x509.RevokedCertificateBuilder()
            .serial_number(serial)
            .revocation_date(NOW - timedelta(hours=2))
            .build()
        )
        builder = builder.add_revoked_certificate(revoked)
    return builder.sign(issuer_key, hashes.SHA256())


def make_ocsp(issuer, cert, status, *, next_update=None):
    issuer_key, issuer_cert = issuer
    builder = ocsp.OCSPResponseBuilder()
    kwargs = {
        "cert": cert,
        "issuer": issuer_cert,
        "algorithm": hashes.SHA256(),
        "cert_status": status,
        "this_update": NOW - timedelta(minutes=1),
        "next_update": next_update or (NOW + timedelta(hours=1)),
        "revocation_time": NOW - timedelta(hours=1) if status == ocsp.OCSPCertStatus.REVOKED else None,
        "revocation_reason": None,
    }
    builder = builder.add_response(**kwargs)
    builder = builder.responder_id(ocsp.OCSPResponderEncoding.NAME, issuer_cert)
    return builder.sign(issuer_key, hashes.SHA256())


class _Handler(BaseHTTPRequestHandler):
    crl_bytes = b""
    ocsp_bytes = b""
    ocsp_fail_post = False

    def log_message(self, format, *args):  # noqa: A003
        return

    def do_GET(self):  # noqa: N802
        if self.path.startswith("/crl"):
            self._send(self.crl_bytes, "application/pkix-crl")
            return
        if self.path.startswith("/ocsp"):
            self._send(self.ocsp_bytes, "application/ocsp-response")
            return
        self.send_error(404)

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        self.rfile.read(length)
        if self.path.startswith("/ocsp"):
            if self.ocsp_fail_post:
                self.send_error(405)
                return
            self._send(self.ocsp_bytes, "application/ocsp-response")
            return
        self.send_error(404)

    def _send(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def revocation_server():
    clear_revocation_cache()
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    base = f"http://{host}:{port}"
    try:
        yield base, _Handler
    finally:
        server.shutdown()
        thread.join(timeout=2)
        clear_revocation_cache()


def test_urls_extracted_from_certificate(revocation_server):
    base, _handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl", ocsp_url=f"{base}/ocsp")
    assert crl_http_urls(leaf) == [f"{base}/crl"]
    assert ocsp_http_urls(leaf) == [f"{base}/ocsp"]


def test_trust_anchor_is_skipped():
    issuer = make_ca()
    pairs = path_certificates_and_issuers([issuer[1]], issuer[1])
    assert pairs == []
    check_path_revocation([issuer[1]], issuer[1])


def test_path_includes_intermediate_and_excludes_trust_anchor():
    root = make_ca("root")
    intermediate = make_ca("intermediate")
    _key, leaf = make_leaf(intermediate)
    pairs = path_certificates_and_issuers([leaf, intermediate[1]], root[1])
    assert [cert.subject.rfc4514_string() for cert, _issuer in pairs] == [
        "CN=leaf",
        "CN=intermediate",
    ]
    assert pairs[0][1].fingerprint(hashes.SHA256()) == intermediate[1].fingerprint(
        hashes.SHA256()
    )
    assert pairs[1][1].fingerprint(hashes.SHA256()) == root[1].fingerprint(hashes.SHA256())


def test_crl_good_status(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(issuer).public_bytes(serialization.Encoding.DER)
    check_certificate_revocation(leaf, issuer[1])
    check_path_revocation([leaf], issuer[1])


def test_crl_revoked_status(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(issuer, revoked_serials=[leaf.serial_number]).public_bytes(
        serialization.Encoding.DER
    )
    with pytest.raises(ValueError, match="revoked according to CRL"):
        check_certificate_revocation(leaf, issuer[1])


def test_expired_crl_falls_back_to_ocsp(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl", ocsp_url=f"{base}/ocsp")
    handler.crl_bytes = make_crl(
        issuer,
        last_update=NOW - timedelta(days=3),
        next_update=NOW - timedelta(days=1),
    ).public_bytes(serialization.Encoding.DER)
    handler.ocsp_bytes = make_ocsp(issuer, leaf, ocsp.OCSPCertStatus.GOOD).public_bytes(
        serialization.Encoding.DER
    )
    check_certificate_revocation(leaf, issuer[1])


def test_ocsp_good_and_revoked(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, ocsp_url=f"{base}/ocsp")
    handler.ocsp_bytes = make_ocsp(issuer, leaf, ocsp.OCSPCertStatus.GOOD).public_bytes(
        serialization.Encoding.DER
    )
    check_certificate_revocation(leaf, issuer[1])
    handler.ocsp_bytes = make_ocsp(issuer, leaf, ocsp.OCSPCertStatus.REVOKED).public_bytes(
        serialization.Encoding.DER
    )
    with pytest.raises(ValueError, match="revoked according to OCSP"):
        check_certificate_revocation(leaf, issuer[1])


def test_ocsp_get_fallback(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, ocsp_url=f"{base}/ocsp")
    handler.ocsp_fail_post = True
    handler.ocsp_bytes = make_ocsp(issuer, leaf, ocsp.OCSPCertStatus.GOOD).public_bytes(
        serialization.Encoding.DER
    )
    check_certificate_revocation(leaf, issuer[1])
    handler.ocsp_fail_post = False


def test_missing_locations_fail():
    issuer = make_ca()
    _key, leaf = make_leaf(issuer)
    with pytest.raises(ValueError, match="no CRL distribution point or OCSP location"):
        check_certificate_revocation(leaf, issuer[1])


def test_unreachable_status_fails(revocation_server):
    base, _handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/missing")
    with pytest.raises(ValueError, match="cannot be obtained"):
        check_certificate_revocation(leaf, issuer[1])


def test_chain_validation_enforces_revocation(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    leaf_key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(issuer, revoked_serials=[leaf.serial_number]).public_bytes(
        serialization.Encoding.DER
    )
    pem = issuer[1].public_bytes(serialization.Encoding.PEM)
    with pytest.raises(ValueError, match="Certificate revocation check failed"):
        validate_certificate_chain([leaf], pem)

    handler.crl_bytes = make_crl(issuer).public_bytes(serialization.Encoding.DER)
    clear_revocation_cache()
    validate_certificate_chain([leaf], pem)
    assert leaf_key is not None


def test_pem_crl_and_cache(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(issuer).public_bytes(serialization.Encoding.PEM)
    check_certificate_revocation(leaf, issuer[1])
    handler.crl_bytes = b"not-a-crl"
    # Cached good CRL is reused until nextUpdate.
    check_certificate_revocation(leaf, issuer[1])


def test_non_http_distribution_point_ignored():
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url="ldap://example.test/cn=crl")
    assert crl_http_urls(leaf) == []
    with pytest.raises(ValueError, match="no CRL distribution point or OCSP location"):
        check_certificate_revocation(leaf, issuer[1])


def test_ocsp_unknown_status(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, ocsp_url=f"{base}/ocsp")
    handler.ocsp_bytes = make_ocsp(issuer, leaf, ocsp.OCSPCertStatus.UNKNOWN).public_bytes(
        serialization.Encoding.DER
    )
    with pytest.raises(ValueError, match="cannot be obtained"):
        check_certificate_revocation(leaf, issuer[1])


def test_delegated_ocsp_responder(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    responder_key = ec.generate_private_key(ec.SECP256R1())
    responder_cert = (
        x509.CertificateBuilder()
        .subject_name(_name("ocsp-responder"))
        .issuer_name(issuer[1].subject)
        .public_key(responder_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(NOW - timedelta(days=1))
        .not_valid_after(NOW + timedelta(days=10))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.OCSP_SIGNING]),
            critical=False,
        )
        .add_extension(x509.OCSPNoCheck(), critical=False)
        .sign(issuer[0], hashes.SHA256())
    )
    _key, leaf = make_leaf(issuer, ocsp_url=f"{base}/ocsp")
    builder = ocsp.OCSPResponseBuilder()
    builder = builder.add_response(
        cert=leaf,
        issuer=issuer[1],
        algorithm=hashes.SHA256(),
        cert_status=ocsp.OCSPCertStatus.GOOD,
        this_update=NOW - timedelta(minutes=1),
        next_update=NOW + timedelta(hours=1),
        revocation_time=None,
        revocation_reason=None,
    )
    builder = builder.responder_id(ocsp.OCSPResponderEncoding.NAME, responder_cert)
    builder = builder.certificates([responder_cert])
    handler.ocsp_bytes = builder.sign(responder_key, hashes.SHA256()).public_bytes(
        serialization.Encoding.DER
    )
    check_certificate_revocation(leaf, issuer[1])


def test_fetch_rejects_non_http():
    from tools.lotl.cert_revocation import _fetch

    with pytest.raises(ValueError, match="non-HTTP"):
        _fetch("file:///tmp/crl", limit=10)


def test_invalid_crl_bytes_fail(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = b"not-a-crl"
    with pytest.raises(ValueError, match="cannot be obtained"):
        check_certificate_revocation(leaf, issuer[1])


def test_wrong_crl_issuer_fails(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    other = make_ca("other")
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(other).public_bytes(serialization.Encoding.DER)
    with pytest.raises(ValueError, match="cannot be obtained"):
        check_certificate_revocation(leaf, issuer[1])


def test_naive_now_is_accepted(revocation_server):
    base, handler = revocation_server
    issuer = make_ca()
    _key, leaf = make_leaf(issuer, crl_url=f"{base}/crl")
    handler.crl_bytes = make_crl(issuer).public_bytes(serialization.Encoding.DER)
    check_certificate_revocation(leaf, issuer[1], now=datetime.now())


def test_empty_chain_rejected():
    issuer = make_ca()
    with pytest.raises(ValueError, match="No signing certificate"):
        path_certificates_and_issuers([], issuer[1])
