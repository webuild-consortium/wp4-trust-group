#!/usr/bin/env python3
"""Fetch a participant LoTE XML and write its trust_anchor PEM for DSS CI."""

from __future__ import annotations

import argparse
import json
import pathlib
import urllib.request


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

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    pem_path = pathlib.Path(str(args.out_prefix) + ".pem")
    xml_path = pathlib.Path(str(args.out_prefix) + ".xml")
    pem_path.write_text(trust_anchor, encoding="utf-8")
    urllib.request.urlretrieve(tl_url, xml_path)
    print(f"Fetched {tl_url} -> {xml_path} (anchor {pem_path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
