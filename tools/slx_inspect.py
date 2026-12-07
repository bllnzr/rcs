#!/usr/bin/env python3
"""Inspect Simulink .slx models without MATLAB.

An .slx file is an OPC zip archive holding XML. This tool reads it directly
so that anyone can review the Regenerative Clutch System changes:

    python tools/slx_inspect.py functions MODEL.slx      # MATLAB Function code
    python tools/slx_inspect.py wiring    MODEL.slx      # top-level signal wiring
    python tools/slx_inspect.py diff      BASE.slx NEW.slx   # blocks added/removed

Standard library only.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
import zipfile


def _xml(path: str, member: str) -> ET.Element | None:
    with zipfile.ZipFile(path) as z:
        if member not in z.namelist():
            return None
        return ET.fromstring(z.read(member))


def matlab_functions(path: str) -> list[str]:
    """Return the source of every MATLAB Function block in the model."""
    root = _xml(path, "simulink/stateflow.xml")
    if root is None:
        return []
    return [p.text.strip() for p in root.iter("P") if p.get("Name") == "script" and p.text]


def _top_system(path: str) -> ET.Element:
    root = _xml(path, "simulink/blockdiagram.xml")
    return next(root.iter("System"))


def _name(block: ET.Element) -> str:
    return (block.get("Name") or "").replace("\n", " ")


def wiring(path: str) -> list[tuple[str, list[str]]]:
    """Top-level connections as (source, [destinations]) using block names."""
    top = _top_system(path)
    sid = {b.get("SID"): _name(b) for b in top.findall("Block")}

    def label(endpoint: str) -> str:
        s, port = endpoint.split("#")
        return f"{sid.get(s, '?')} {port}"

    out = []
    for line in top.findall("Line"):
        src = next((p.text for p in line.iter("P") if p.get("Name") == "Src"), None)
        dsts = [p.text for p in line.iter("P") if p.get("Name") == "Dst"]
        if src:
            out.append((label(src), [label(d) for d in dsts]))
    return out


def block_paths(path: str) -> dict[str, str]:
    """Every block as path -> BlockType, recursing into subsystems."""
    result: dict[str, str] = {}

    def walk(system: ET.Element, prefix: str) -> None:
        for b in system.findall("Block"):
            full = f"{prefix}/{_name(b)}"
            result[full] = b.get("BlockType") or ""
            for sub in b.findall("System"):
                walk(sub, full)

    walk(_top_system(path), "")
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("functions").add_argument("model")
    sub.add_parser("wiring").add_argument("model")
    d = sub.add_parser("diff")
    d.add_argument("base")
    d.add_argument("new")
    args = ap.parse_args(argv)

    if args.cmd == "functions":
        for i, src in enumerate(matlab_functions(args.model), 1):
            print(f"%% ---- MATLAB Function {i} ----\n{src}\n")
    elif args.cmd == "wiring":
        for src, dsts in wiring(args.model):
            print(f"{src}  ->  {'; '.join(dsts)}")
    else:
        a, b = block_paths(args.base), block_paths(args.new)
        for k in sorted(set(b) - set(a)):
            print(f"+ {k}  [{b[k]}]")
        for k in sorted(set(a) - set(b)):
            print(f"- {k}  [{a[k]}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
