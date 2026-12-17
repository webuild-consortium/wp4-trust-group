#!/usr/bin/env python3
"""Fetch a participant LoTE XML and write its trust_anchor PEM for DSS CI."""

from __future__ import annotations

import argparse
import json
import pathlib
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

_FETCH_TIMEOUT = 60


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry_json", type=pathlib.Path)
    parser.add_argument("out_prefix", type=pathlib.Path, help="Writes <prefix>.xml and <prefix>.pem")
    args = parser.parse_args()

    data = json.loads(args.entry_json.read_text(encoding="utf-8"))
    tl_url = data["tl_url"]
    trust_anchor = data["trust_anchor"]
    if not isinstance(tl_url, str) or not tl_url:
        raise SystemExit(f"Missing tl_url in {args.entry_json}")
    if not isinstance(trust_anchor, str) or "BEGIN CERTIFICATE" not in trust_anchor:
        raise SystemExit(f"Missing trust_anchor PEM in {args.entry_json}")
    if urlparse(tl_url).scheme not in ("http", "https"):
        raise SystemExit(f"Refusing non-HTTP(S) tl_url: {tl_url}")

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    pem_path = pathlib.Path(str(args.out_prefix) + ".pem")
    xml_path = pathlib.Path(str(args.out_prefix) + ".xml")
    pem_path.write_text(trust_anchor, encoding="utf-8")

    req = Request(tl_url, headers={"User-Agent": "WP4-DSS-FetchEntry/1.0"})
    try:
        with urlopen(req, timeout=_FETCH_TIMEOUT) as resp:  # nosec B310
            xml_path.write_bytes(resp.read())
    except (URLError, TimeoutError, OSError) as exc:
        raise SystemExit(f"Failed to fetch {tl_url}: {exc}") from exc

    print(f"Fetched {tl_url} -> {xml_path} (anchor {pem_path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
