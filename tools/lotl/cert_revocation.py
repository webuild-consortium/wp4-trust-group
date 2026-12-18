"""CRL and OCSP revocation checks for certificate paths (CS-018 CRT-TV-04)."""

from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.x509 import ocsp
from cryptography.x509.oid import (
    AuthorityInformationAccessOID,
    ExtendedKeyUsageOID,
    ExtensionOID,
)

from tools.lotl.log import get_logger

logger = get_logger(__name__)

_FETCH_TIMEOUT = 15
_MAX_CRL_BYTES = 8 * 1024 * 1024
_MAX_OCSP_BYTES = 64 * 1024
_CLOCK_SKEW = timedelta(minutes=5)
_USER_AGENT = "WP4-LoTL-Validator/1.0"

# url -> (body, expires_at or None)
_CRL_CACHE: dict[str, tuple[bytes, Optional[datetime]]] = {}


def clear_revocation_cache() -> None:
    """Drop cached CRLs. Used by tests."""
    _CRL_CACHE.clear()


def _now_utc(now: Optional[datetime] = None) -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone.utc)
    return now.astimezone(timezone.utc)


def _as_utc(value: Optional[datetime]) -> Optional[datetime]:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def same_certificate(left: x509.Certificate, right: x509.Certificate) -> bool:
    """Return True when two certificates are the same DER object."""
    return left.fingerprint(hashes.SHA256()) == right.fingerprint(hashes.SHA256())


def crl_http_urls(cert: x509.Certificate) -> list[str]:
    """HTTP(S) CRL distribution point URIs from the certificate."""
    try:
        extension = cert.extensions.get_extension_for_oid(ExtensionOID.CRL_DISTRIBUTION_POINTS)
    except x509.ExtensionNotFound:
        return []
    urls: list[str] = []
    for point in extension.value:
        if point.full_name is None:
            continue
        for name in point.full_name:
            if isinstance(name, x509.UniformResourceIdentifier):
                url = name.value
                if urlparse(url).scheme in {"http", "https"} and url not in urls:
                    urls.append(url)
    return urls


def ocsp_http_urls(cert: x509.Certificate) -> list[str]:
    """HTTP(S) OCSP responder URIs from Authority Information Access."""
    try:
        extension = cert.extensions.get_extension_for_oid(ExtensionOID.AUTHORITY_INFORMATION_ACCESS)
    except x509.ExtensionNotFound:
        return []
    urls: list[str] = []
    for description in extension.value:
        if description.access_method != AuthorityInformationAccessOID.OCSP:
            continue
        location = description.access_location
        if isinstance(location, x509.UniformResourceIdentifier):
            url = location.value
            if urlparse(url).scheme in {"http", "https"} and url not in urls:
                urls.append(url)
    return urls


def _fetch(
    url: str,
    *,
    data: Optional[bytes] = None,
    content_type: Optional[str] = None,
    limit: int,
    timeout: int = _FETCH_TIMEOUT,
) -> bytes:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"refusing non-HTTP(S) revocation URL: {url}")
    headers = {"User-Agent": _USER_AGENT, "Accept": "*/*"}
    if content_type:
        headers["Content-Type"] = content_type
    request = Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urlopen(request, timeout=timeout) as response:  # nosec B310
            body = response.read(limit + 1)
    except HTTPError as exc:
        raise ValueError(f"HTTP {exc.code} fetching {url}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise ValueError(f"failed to fetch {url}: {exc}") from exc
    if len(body) > limit:
        raise ValueError(f"revocation response from {url} exceeds {limit} bytes")
    if not body:
        raise ValueError(f"empty revocation response from {url}")
    return body


def _load_crl(data: bytes) -> x509.CertificateRevocationList:
    try:
        if b"-----BEGIN" in data:
            return x509.load_pem_x509_crl(data)
        return x509.load_der_x509_crl(data)
    except ValueError as exc:
        raise ValueError(f"invalid CRL: {exc}") from exc


def _verify_signature(public_key, signature: bytes, data: bytes, hash_alg, sig_oid) -> None:
    try:
        if isinstance(public_key, ec.EllipticCurvePublicKey):
            public_key.verify(signature, data, ec.ECDSA(hash_alg))
            return
        if isinstance(public_key, rsa.RSAPublicKey):
            pad = (
                padding.PSS(mgf=padding.MGF1(hash_alg), salt_length=padding.PSS.MAX_LENGTH)
                if sig_oid.dotted_string == "1.2.840.113549.1.1.10"
                else padding.PKCS1v15()
            )
            public_key.verify(signature, data, pad, hash_alg)
            return
    except InvalidSignature as exc:
        raise ValueError("revocation object signature is invalid") from exc
    raise ValueError(f"unsupported public key type for revocation signature: {type(public_key)!r}")


def _check_freshness(
    this_update: Optional[datetime],
    next_update: Optional[datetime],
    now: datetime,
    label: str,
) -> None:
    this_update = _as_utc(this_update)
    next_update = _as_utc(next_update)
    if this_update is not None and this_update - _CLOCK_SKEW > now:
        raise ValueError(f"{label}: thisUpdate is in the future")
    if next_update is not None and next_update + _CLOCK_SKEW < now:
        raise ValueError(f"{label}: nextUpdate {next_update.isoformat()} has passed")


def _crl_covers_certificate(
    crl: x509.CertificateRevocationList, cert: x509.Certificate, url: str
) -> bool:
    if crl.issuer != cert.issuer:
        return False
    try:
        idp = crl.extensions.get_extension_for_oid(ExtensionOID.ISSUING_DISTRIBUTION_POINT).value
    except x509.ExtensionNotFound:
        return True
    if idp.full_name:
        names = [
            name.value
            for name in idp.full_name
            if isinstance(name, x509.UniformResourceIdentifier)
        ]
        if names and url not in names:
            return False
    return True


def _status_from_crl(
    cert: x509.Certificate,
    issuer: x509.Certificate,
    crl: x509.CertificateRevocationList,
    url: str,
    now: datetime,
) -> str:
    if not crl.is_signature_valid(issuer.public_key()):
        raise ValueError("CRL signature is invalid")
    if not _crl_covers_certificate(crl, cert, url):
        raise ValueError("CRL issuer or distribution point does not match the certificate")
    last_update = getattr(crl, "last_update_utc", None) or crl.last_update
    next_update = getattr(crl, "next_update_utc", None) or crl.next_update
    _check_freshness(last_update, next_update, now, "CRL")
    revoked = crl.get_revoked_certificate_by_serial_number(cert.serial_number)
    return "revoked" if revoked is not None else "good"


def _cached_crl(url: str, now: datetime) -> bytes:
    cached = _CRL_CACHE.get(url)
    if cached is not None:
        body, expires = cached
        if expires is None or expires + _CLOCK_SKEW >= now:
            return body
    body = _fetch(url, limit=_MAX_CRL_BYTES)
    crl = _load_crl(body)
    next_update = getattr(crl, "next_update_utc", None) or crl.next_update
    _CRL_CACHE[url] = (body, _as_utc(next_update))
    return body


def _check_crl(
    cert: x509.Certificate,
    issuer: x509.Certificate,
    now: datetime,
) -> Optional[str]:
    """Return 'good'/'revoked' if a CRL answers, else None after trying every CDP."""
    errors: list[str] = []
    for url in crl_http_urls(cert):
        try:
            crl = _load_crl(_cached_crl(url, now))
            return _status_from_crl(cert, issuer, crl, url, now)
        except ValueError as exc:
            errors.append(f"{url}: {exc}")
            logger.debug("CRL check failed for %s: %s", url, exc)
    if errors:
        logger.debug("No usable CRL for %s: %s", cert.subject.rfc4514_string(), "; ".join(errors))
    return None


def _ocsp_request(cert: x509.Certificate, issuer: x509.Certificate) -> bytes:
    builder = ocsp.OCSPRequestBuilder()
    builder = builder.add_certificate(cert, issuer, hashes.SHA256())
    return builder.build().public_bytes(serialization.Encoding.DER)


def _load_ocsp(data: bytes) -> ocsp.OCSPResponse:
    try:
        return ocsp.load_der_ocsp_response(data)
    except ValueError as exc:
        raise ValueError(f"invalid OCSP response: {exc}") from exc


def _issuer_ski_digest(issuer: x509.Certificate) -> Optional[bytes]:
    try:
        ski = issuer.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_KEY_IDENTIFIER).value
    except x509.ExtensionNotFound:
        return None
    return ski.digest


def _delegated_ocsp_responder(
    response: ocsp.OCSPResponse, issuer: x509.Certificate
) -> Optional[x509.Certificate]:
    for candidate in response.certificates:
        try:
            candidate.verify_directly_issued_by(issuer)
            eku = candidate.extensions.get_extension_for_oid(ExtensionOID.EXTENDED_KEY_USAGE).value
        except (ValueError, TypeError, InvalidSignature, x509.ExtensionNotFound):
            continue
        if ExtendedKeyUsageOID.OCSP_SIGNING in eku:
            return candidate
    return None


def _responder_certificate(
    response: ocsp.OCSPResponse, issuer: x509.Certificate
) -> x509.Certificate:
    if response.responder_name is not None and response.responder_name == issuer.subject:
        return issuer
    if (
        response.responder_key_hash is not None
        and response.responder_key_hash == _issuer_ski_digest(issuer)
    ):
        return issuer
    try:
        _verify_signature(
            issuer.public_key(),
            response.signature,
            response.tbs_response_bytes,
            response.signature_hash_algorithm,
            response.signature_algorithm_oid,
        )
        return issuer
    except ValueError:
        delegated = _delegated_ocsp_responder(response, issuer)
        if delegated is not None:
            return delegated
        raise ValueError(
            "OCSP response is not signed by the issuer or an authorized responder"
        ) from None


def _status_from_ocsp(
    cert: x509.Certificate,
    issuer: x509.Certificate,
    response: ocsp.OCSPResponse,
    now: datetime,
) -> str:
    if response.response_status != ocsp.OCSPResponseStatus.SUCCESSFUL:
        raise ValueError(f"OCSP response status is {response.response_status.name}")
    responder = _responder_certificate(response, issuer)
    _verify_signature(
        responder.public_key(),
        response.signature,
        response.tbs_response_bytes,
        response.signature_hash_algorithm,
        response.signature_algorithm_oid,
    )
    if response.serial_number != cert.serial_number:
        raise ValueError("OCSP response serial number does not match the certificate")
    this_update = getattr(response, "this_update_utc", None) or response.this_update
    next_update = getattr(response, "next_update_utc", None) or response.next_update
    _check_freshness(this_update, next_update, now, "OCSP")
    if response.certificate_status == ocsp.OCSPCertStatus.GOOD:
        return "good"
    if response.certificate_status == ocsp.OCSPCertStatus.REVOKED:
        return "revoked"
    raise ValueError("OCSP responder returned unknown certificate status")


def _fetch_ocsp(url: str, request_der: bytes) -> bytes:
    try:
        return _fetch(
            url,
            data=request_der,
            content_type="application/ocsp-request",
            limit=_MAX_OCSP_BYTES,
        )
    except ValueError as post_error:
        get_url = url.rstrip("/") + "/" + quote(base64.b64encode(request_der).decode("ascii"))
        try:
            return _fetch(get_url, limit=_MAX_OCSP_BYTES)
        except ValueError as get_error:
            raise ValueError(f"{post_error}; GET fallback failed: {get_error}") from get_error


def _check_ocsp(
    cert: x509.Certificate,
    issuer: x509.Certificate,
    now: datetime,
) -> Optional[str]:
    errors: list[str] = []
    request_der = _ocsp_request(cert, issuer)
    for url in ocsp_http_urls(cert):
        try:
            response = _load_ocsp(_fetch_ocsp(url, request_der))
            return _status_from_ocsp(cert, issuer, response, now)
        except ValueError as exc:
            errors.append(f"{url}: {exc}")
            logger.debug("OCSP check failed for %s: %s", url, exc)
    if errors:
        logger.debug("No usable OCSP for %s: %s", cert.subject.rfc4514_string(), "; ".join(errors))
    return None


def check_certificate_revocation(
    cert: x509.Certificate,
    issuer: x509.Certificate,
    *,
    now: Optional[datetime] = None,
) -> None:
    """Require a good CRL or OCSP status for *cert*, using locations in the certificate.

    Prefers a CRL (CS-018 CRT-TV-05). Raises ValueError when the certificate is
    revoked or its status cannot be determined.
    """
    instant = _now_utc(now)
    subject = cert.subject.rfc4514_string()
    crl_urls = crl_http_urls(cert)
    ocsp_urls = ocsp_http_urls(cert)
    if not crl_urls and not ocsp_urls:
        raise ValueError(
            f"certificate {subject} has no CRL distribution point or OCSP location"
        )

    crl_status = _check_crl(cert, issuer, instant) if crl_urls else None
    if crl_status == "revoked":
        raise ValueError(f"certificate {subject} is revoked according to CRL")
    if crl_status == "good":
        return

    ocsp_status = _check_ocsp(cert, issuer, instant) if ocsp_urls else None
    if ocsp_status == "revoked":
        raise ValueError(f"certificate {subject} is revoked according to OCSP")
    if ocsp_status == "good":
        return

    sources = []
    if crl_urls:
        sources.append("CRL")
    if ocsp_urls:
        sources.append("OCSP")
    raise ValueError(
        f"revocation status of certificate {subject} cannot be obtained via {'/'.join(sources)}"
    )


def path_certificates_and_issuers(
    chain: list[x509.Certificate],
    trust_anchor: x509.Certificate,
) -> list[tuple[x509.Certificate, x509.Certificate]]:
    """Return (certificate, issuer) pairs for every path cert except the trust anchor."""
    if not chain:
        raise ValueError("No signing certificate in signature")
    path = list(chain)
    if not any(same_certificate(cert, trust_anchor) for cert in path):
        path.append(trust_anchor)
    pairs: list[tuple[x509.Certificate, x509.Certificate]] = []
    for index, cert in enumerate(path):
        if same_certificate(cert, trust_anchor):
            continue
        issuer = path[index + 1] if index + 1 < len(path) else trust_anchor
        pairs.append((cert, issuer))
    return pairs


def check_path_revocation(
    chain: list[x509.Certificate],
    trust_anchor: x509.Certificate,
    *,
    now: Optional[datetime] = None,
) -> None:
    """CRT-TV-04: check CRL/OCSP status of each path certificate except the trust anchor."""
    for cert, issuer in path_certificates_and_issuers(chain, trust_anchor):
        check_certificate_revocation(cert, issuer, now=now)
