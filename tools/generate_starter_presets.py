#!/usr/bin/env python3
"""Generate the small synthetic starter bank without requiring the VST3 SDK.

Container contract: Steinberg VST3 SDK 3.8.1, public.sdk/source/vst/
vstpresetfile.h and .cpp at public.sdk commit 586dc5e6c8012c3e4b01c79389375cbe96bdb1da.
Project state contract: include/rhodes/plugin_state.hpp. No SDK code is copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import struct
import sys
import tempfile
from xml.sax.saxutils import quoteattr


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "presets" / "starter"
STATE_FIELDS = ("monitoring_gain", "sustain", "expression", "bass", "treble",
                "intensity", "speed", "vibrato")
DEFAULT_STATE = (0.5, 0.0, 1.0, 0.5, 0.5, 0.0, 0.5, 0.0)
# FUID::toString uses these canonical hexadecimal words on Windows and POSIX;
# the different COM-compatible in-memory TUID byte order is not the file format.
VARIANTS = (
    {"directory": "Direct", "name": "Rhodes Research Prototype", "model": 1,
     "class_id": "BDDA70F46F9244C1A5639EE371A0B804"},
    {"directory": "Filtered", "name": "Rhodes Research Filtered", "model": 2,
     "class_id": "4C0E773A24FC4BE9B804BC71B8B98B33"},
    {"directory": "Quadrature", "name": "Rhodes Research Quadrature", "model": 3,
     "class_id": "D73B886A72E04FC892435F1DC5F0B6A9"},
)
# gain is a normalized monitoring control; physical effect settings use the
# current UI units. The bank does not change mechanical or pickup coefficients.
PRESETS = (
    {"file": "01-Init", "name": "Init", "gain": 0.5, "bass_db": 0.0,
     "treble_db": 0.0, "intensity": 0.0, "speed_hz": 6.25, "vibrato": False,
     "description": "Exact neutral defaults, including the legacy 16-byte state."},
    {"file": "02-Warm-Comp", "name": "Warm Comp", "gain": 0.3125, "bass_db": 2.0,
     "treble_db": -3.0, "intensity": 0.0, "speed_hz": 6.25, "vibrato": False,
     "description": "A modest low shelf lift and softer upper register."},
    {"file": "03-Bright-Bell", "name": "Bright Bell", "gain": 0.21875, "bass_db": -2.0,
     "treble_db": 3.0, "intensity": 0.0, "speed_hz": 6.25, "vibrato": False,
     "description": "Reduced bass and a modest treble lift."},
    {"file": "04-Mellow", "name": "Mellow", "gain": 0.3125, "bass_db": 1.0,
     "treble_db": -6.0, "intensity": 0.0, "speed_hz": 6.25, "vibrato": False,
     "description": "A darker shelf setting for quieter accompaniment."},
    {"file": "05-Slow-Pan", "name": "Slow Pan", "gain": 0.3125, "bass_db": 0.0,
     "treble_db": -2.0, "intensity": 0.25, "speed_hz": 2.5, "vibrato": True,
     "description": "Gentle opposed stereo amplitude modulation at 2.5 Hz."},
    {"file": "06-Gentle-Pulse", "name": "Gentle Pulse", "gain": 0.28125, "bass_db": -1.0,
     "treble_db": 1.0, "intensity": 0.375, "speed_hz": 5.0, "vibrato": True,
     "description": "A quicker opposed stereo amplitude pulse at 5 Hz."},
)


def canonical_state(values: tuple[float, ...]) -> tuple[float, ...]:
    """Validate and round normalized controls to the existing binary32 format."""
    if len(values) != len(STATE_FIELDS):
        raise ValueError("A preset needs exactly eight persistent controls")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value)
           or not 0.0 <= value <= 1.0 for value in values):
        raise ValueError("Preset controls must be finite normalized values in [0, 1]")
    if values[1] not in (0.0, 1.0) or values[7] not in (0.0, 1.0):
        raise ValueError("Sustain and vibrato must be exactly off or on")
    return struct.unpack("<8f", struct.pack("<8f", *(0.0 if x == 0 else x for x in values)))


def preset_state(preset: dict) -> tuple[float, ...]:
    return canonical_state((preset["gain"], 0.0, 1.0,
                            (preset["bass_db"] + 12.0) / 24.0,
                            (preset["treble_db"] + 12.0) / 24.0,
                            preset["intensity"], (preset["speed_hz"] - 0.5) / 11.5,
                            float(preset["vibrato"])))


def encode_state(model: int, values: tuple[float, ...]) -> bytes:
    if type(model) is not int or model not in (1, 2, 3):
        raise ValueError("Unsupported immutable model identity")
    state = canonical_state(values)
    neutral = state[3:] == DEFAULT_STATE[3:]
    version = (1 if state[2] == 1.0 else 2) if neutral else 3
    count = {1: 2, 2: 3, 3: 8}[version]
    return struct.pack("<4sHH", b"RHST", version, model) + struct.pack(
        f"<{count}f", *state[:count])


def metadata(variant: dict, preset: dict) -> bytes:
    attributes = (("PlugInName", variant["name"]), ("PlugInCategory", "Instrument|Synth"),
                  ("MusicalInstrument", "Keyboard|E. Piano"), ("Name", preset["name"]))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<MetaInfo>"]
    lines.extend(f"  <Attribute id={quoteattr(key)} value={quoteattr(value)} type=\"string\"/>"
                 for key, value in attributes)
    return ("\n".join((*lines, "</MetaInfo>")) + "\n").encode("utf-8")


def encode_preset(variant: dict, preset: dict) -> bytes:
    uid = variant["class_id"]
    if len(uid) != 32 or any(c not in "0123456789ABCDEF" for c in uid):
        raise ValueError("The processor class ID must be 32 uppercase hexadecimal characters")
    component = encode_state(variant["model"], preset_state(preset))
    info = metadata(variant, preset)
    offset = 48 + len(component) + len(info)
    header = struct.pack("<4sI32sq", b"VST3", 1, uid.encode("ascii"), offset)
    table = struct.pack("<4si", b"List", 2)
    table += struct.pack("<4sqq", b"Comp", 48, len(component))
    table += struct.pack("<4sqq", b"Info", 48 + len(component), len(info))
    return header + component + info + table


def generated_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    entries = []
    for variant in VARIANTS:
        for preset in PRESETS:
            path = f'{variant["directory"]}/{preset["file"]}.vstpreset'
            content = encode_preset(variant, preset)
            files[path] = content
            state = preset_state(preset)
            component = encode_state(variant["model"], state)
            entries.append({
                "path": path, "name": preset["name"], "variant": variant["name"],
                "model": variant["model"], "class_id": variant["class_id"],
                "description": preset["description"], "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
                "state_version": struct.unpack_from("<H", component, 4)[0],
                "state_bytes": len(component), "state_hex": component.hex(),
                "normalized_controls": dict(zip(STATE_FIELDS, state)),
            })
    manifest = {"schema_version": 1, "bank": "Synthetic starter bank", "preset_count": len(entries),
                "scope": "Synthetic digital panel settings; no specimen calibration or listening validation is claimed.",
                "generator": "tools/generate_starter_presets.py", "presets": entries}
    files["manifest.json"] = (json.dumps(manifest, indent=2, allow_nan=False) + "\n").encode("utf-8")
    return files


def validate_output_directory(output: Path) -> None:
    """Inspect each existing output ancestor without resolving links away."""
    # absolute() preserves '..' components. resolve() or lexical normalization
    # could conceal a symlink that the supplied path would otherwise traverse.
    absolute = output.absolute()
    for path in (*reversed(absolute.parents), absolute):
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(mode):
            raise ValueError(f"Refusing a symlink in bank output path: {path}")
        if not stat.S_ISDIR(mode):
            raise ValueError(f"Bank output path is not a directory: {path}")


def check_directory(output: Path, expected: dict[str, bytes]) -> list[str]:
    """Read-only check of this generated bank, including unexpected files."""
    try:
        validate_output_directory(output)
    except ValueError as error:
        return [str(error)]
    errors = []
    for name, content in expected.items():
        path = output / name
        if any((output / part).is_symlink() for part in Path(name).parents
               if part != Path(".")):
            errors.append(f"Symlink directory in generated path: {name}")
        elif path.is_symlink() or not path.is_file():
            errors.append(f"Missing or nonregular generated file: {name}")
        elif path.read_bytes() != content:
            errors.append(f"Generated file is stale: {name}")
    if output.is_dir():
        for path in output.rglob("*"):
            mode = path.lstat().st_mode
            name = path.relative_to(output).as_posix()
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode) or stat.S_ISLNK(mode)):
                errors.append(f"Refusing a nonregular file in generated bank: {name}")
            elif not stat.S_ISDIR(mode) and name not in expected:
                errors.append(f"Unexpected file in generated bank: {name}")
    return errors


def write_directory(output: Path, expected: dict[str, bytes]) -> None:
    # Inspect all destinations first; never silently follow links or remove a
    # user's additional presets. Normal regeneration replaces only owned files.
    validate_output_directory(output)
    if output.is_dir():
        for path in output.rglob("*"):
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise ValueError(f"Refusing a symlink inside generated bank: {path}")
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                raise ValueError(f"Refusing a nonregular file inside generated bank: {path}")
            if stat.S_ISREG(mode) and path.relative_to(output).as_posix() not in expected:
                raise ValueError(f"Refusing to modify a bank containing an unexpected file: {path}")
    for name in expected:
        path = output / name
        if path.exists() and not path.is_file():
            raise ValueError(f"Generated file destination is not a regular file: {path}")
        if any(parent.exists() and not parent.is_dir() for parent in path.parents):
            raise ValueError(f"Generated file parent is not a directory: {path}")
    for name, content in expected.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated bytes without changing files")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT,
                        help="Dedicated generated bank directory (default: presets/starter)")
    args = parser.parse_args(argv)
    try:
        expected = generated_files()
        if not args.check:
            write_directory(args.output_dir, expected)
        errors = check_directory(args.output_dir, expected)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        print(f"Starter bank is current: 18 presets and manifest in {args.output_dir}")
        return 0
    except (OSError, ValueError) as error:
        print(f"Starter preset error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
