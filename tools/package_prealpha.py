#!/usr/bin/env python3
"""Package three complete editor-enabled development VST3 bundles.

Example (run the SDK/module tests separately before packaging)::

    python tools/package_prealpha.py --bundle-root build/vst3/VST3/Release \
        --output-dir build/prealpha --platform Linux --architecture x86_64

The new .tar.gz, .manifest.json and .tar.gz.sha256 outputs are never overwritten.
The archive is published last, after its bytes and every payload entry have been
verified. It contains complete bundles, QUICKSTART.md, RIGHTS.md, the complete
documented starter presets and MIDI demo, and MANIFEST.json. Modes and safe
internal symlinks are preserved; archive ownership and timestamps are normalized.
Input files are never modified.

This checks packaging integrity, native binary headers, resource identities and
recorded source bytes. It neither runs plug-ins nor proves a binary was built from
the packaging checkout. Build/test evidence, signing, host support and permission
to publish a release remain separate. See RIGHTS.md and docs/PREALPHA.md.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import plistlib
import re
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
from xml.parsers.expat import ExpatError


ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ("RhodesResearch", "RhodesResearchFiltered", "RhodesResearchQuadrature")
MARK_I_BUNDLE = "RhodesMarkI"
MARK_I_CLASSES = ("Rhodes Mark I", "Rhodes Mark I Controller")
CLASS_NAMES = (
    ("Rhodes Research Prototype", "Rhodes Research Controller"),
    ("Rhodes Research Filtered", "Rhodes Filtered Controller"),
    ("Rhodes Research Quadrature", "Rhodes Quadrature Controller"),
)
# Frozen processor/controller identities from plugins/vst3/plugin_ids.hpp.
# Validate each name/identifier pair; syntactically valid or swapped IDs are not
# equivalent to the modules and model-specific starter presets promised here.
CLASS_IDS = {
    "Rhodes Mark I": "52484D31734B45599A2B4C8D1973F001",
    "Rhodes Mark I Controller": "52484D31734B45599A2B4C8D1973C001",
    "Rhodes Research Prototype": "BDDA70F46F9244C1A5639EE371A0B804",
    "Rhodes Research Controller": "EA801E8B97864ED9B3A0E6572D81CE61",
    "Rhodes Research Filtered": "4C0E773A24FC4BE9B804BC71B8B98B33",
    "Rhodes Filtered Controller": "0569EDDBD21D4568A9ED52C3D8545B6D",
    "Rhodes Research Quadrature": "D73B886A72E04FC892435F1DC5F0B6A9",
    "Rhodes Quadrature Controller": "A45F23E1B68A4D79AF31472C8E909D52",
}
# Pinned dependency notices documented in docs/DEPENDENCIES.md. Accept native
# checkout line endings, while retaining the unmodified packaged bytes/hashes.
LICENSE_SHA256 = {
    "LICENSE.txt": "e86d79e19e4a33ebc442d2e0d083887dfc75a2a8de9fe17eeddedb84810ad74e",
    "VSTGUI-LICENSE.txt": "605bcd2152176b365cf0ba6cca331a988fa885b4f43f20ceff4e264e6576ca66",
    "RapidJSON-LICENSE.txt": "a140e5d46fe734a1c78f1a3c3ef207871dd75648be71fdda8e309b23ab8b1f32",
    "miniz-LICENSE.txt": "6f20fa7672b00e2e975c291df737cf227addf3ad32e36fef3fe0f416e4664d3d",
    "Expat-LICENSE.txt": "f6eeb2310d0b00e5cecac39c73a0696a5bdbfb754b26325ed5a502fc1a6c338c",
}
PROJECT_RESOURCES = {
    "THIRD_PARTY_NOTICES.md": "plugins/vst3/THIRD_PARTY_NOTICES.md",
    "rhodes-suitcase.png": "plugins/vst3/resources/rhodes-suitcase.png",
    "rhodes-suitcase.uidesc": "plugins/vst3/resources/rhodes-suitcase.uidesc",
}
MARK_I_RESOURCES = {
    "THIRD_PARTY_NOTICES.md": PROJECT_RESOURCES["THIRD_PARTY_NOTICES.md"],
    "rhodes-mark-i.uidesc": "plugins/vst3/resources/rhodes-mark-i.uidesc",
}
MAX_FILE_BYTES = 512 * 1024 * 1024
MAX_PACKAGE_BYTES = 2 * 1024 * 1024 * 1024


class PackageError(ValueError):
    """Incomplete, inconsistent or unsafe package input."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PackageError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def safe_name(name: str) -> str:
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,179}", name) is not None,
            "--name must be a simple filename stem (letters, digits, _, -, .)")
    return name


def safe_member(name: str) -> str:
    parts = PurePosixPath(name).parts
    require(parts and not name.startswith("/") and "\\" not in name and ":" not in name
            and all(part not in ("", ".", "..") for part in name.split("/"))
            and not any(ord(c) < 32 or ord(c) == 127 for c in name),
            f"Unsafe archive path: {name!r}")
    return name


def regular_file(path: Path) -> None:
    require(path.is_file() and not path.is_symlink(), f"Missing regular file: {path}")
    require(0 < path.stat().st_size <= MAX_FILE_BYTES, f"Empty or oversized file: {path}")


def clean_directory(path: Path, label: str) -> Path:
    # Check before resolve so a symlink cannot silently become an accepted root.
    path = Path(os.path.abspath(path))
    require(path.is_dir() and not path.is_symlink(), f"{label} must be a real directory: {path}")
    require(all(not parent.is_symlink() for parent in path.parents),
            f"{label} has a symlink parent: {path}")
    return path


def canonical_architecture(value: str) -> str:
    aliases = {"amd64": "x86_64", "x64": "x86_64", "x86_64": "x86_64",
               "aarch64": "arm64", "arm64": "arm64", "universal": "universal"}
    require(value.lower() in aliases, f"Unsupported architecture: {value}")
    return aliases[value.lower()]


def native_architectures(path: Path, target_platform: str) -> set[str]:
    """Inspect executable header architecture only; this does not load code."""
    regular_file(path)
    with path.open("rb") as stream:
        head = stream.read(4096)
        if target_platform == "Linux":
            require(len(head) >= 20 and head[:6] == b"\x7fELF\x02\x01",
                    f"Expected a 64-bit little-endian ELF module: {path}")
            kind, machine = struct.unpack_from("<HH", head, 16)
            require(kind == 3 and machine in (62, 183), f"Unsupported ELF module: {path}")
            return {"x86_64" if machine == 62 else "arm64"}
        if target_platform == "Windows":
            require(len(head) >= 64 and head[:2] == b"MZ", f"Expected a PE module: {path}")
            offset = struct.unpack_from("<I", head, 60)[0]
            require(64 <= offset <= min(path.stat().st_size - 6, 1024 * 1024),
                    f"Invalid PE header offset: {path}")
            stream.seek(offset)
            pe = stream.read(6)
            require(pe[:4] == b"PE\x00\x00", f"Missing PE signature: {path}")
            machine = struct.unpack_from("<H", pe, 4)[0]
            require(machine in (0x8664, 0xaa64), f"Unsupported PE architecture: {path}")
            return {"x86_64" if machine == 0x8664 else "arm64"}
        require(target_platform == "Darwin", f"Unsupported platform: {target_platform}")
        cpus = {0x01000007: "x86_64", 0x0100000c: "arm64"}
        require(len(head) >= 8, f"Truncated Mach-O header: {path}")
        if head[:4] == b"\xcf\xfa\xed\xfe":
            cpu = struct.unpack_from("<I", head, 4)[0]
            require(cpu in cpus, f"Unsupported Mach-O architecture: {path}")
            return {cpus[cpu]}
        require(head[:4] in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"),
                f"Expected a 64-bit Mach-O or universal module: {path}")
        count = struct.unpack_from(">I", head, 4)[0]
        stride = 20 if head[:4] == b"\xca\xfe\xba\xbe" else 32
        require(1 <= count <= 32 and len(head) >= 8 + count * stride,
                f"Invalid universal Mach-O header: {path}")
        machines = {struct.unpack_from(">I", head, 8 + i * stride)[0] for i in range(count)}
        require(machines.issubset(cpus), f"Unsupported universal Mach-O architecture: {path}")
        return {cpus[cpu] for cpu in machines}


def strict_json(data: bytes) -> object:
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    def finite_number(value):
        number = float(value)
        require(math.isfinite(number), f"Invalid JSON number: {value}")
        return number
    return json.loads(data, object_pairs_hook=pairs,
                      parse_float=finite_number,
                      parse_constant=lambda v: (_ for _ in ()).throw(PackageError(f"Invalid JSON: {v}")))


def module_metadata_json(data: bytes) -> object:
    """Accept the pinned SDK's trailing commas, with all other JSON checks intact.

    The SDK writes UTF-8 object/array entries with a comma after the final value.
    Blank only those commas in a parsing copy, preserving offsets and original
    resource bytes. String escapes are tracked so punctuation inside strings is
    never changed. The strict decoder still checks the complete JSON grammar.
    """
    compatible = bytearray(data)
    in_string, escaped = False, False
    previous = None
    whitespace = b" \t\r\n"
    for index, character in enumerate(data):
        if in_string:
            if escaped:
                escaped = False
            elif character == ord("\\"):
                escaped = True
            elif character == ord('"'):
                in_string = False
                previous = character
            continue
        if character == ord('"'):
            in_string = True
        elif (character == ord(",") and previous is not None
              and previous not in b"{[,:"):
            following = index + 1
            while following < len(data) and data[following] in whitespace:
                following += 1
            if following < len(data) and data[following] in b"}]":
                compatible[index] = ord(" ")
        # Keep the original token, including any blanked comma. Leading,
        # repeated and missing-value commas must still fail strict decoding.
        if character not in whitespace:
            previous = character
    return strict_json(bytes(compatible))


def validate_bundle(bundle: Path, source: Path, target_platform: str, architecture: str,
                    class_names: tuple[str, str]) -> str:
    clean_directory(bundle, "Bundle")
    resources = clean_directory(bundle / "Contents/Resources", "Bundle resources")
    for name, expected in LICENSE_SHA256.items():
        notice = resources / name
        regular_file(notice)
        require(digest(notice.read_bytes().replace(b"\r\n", b"\n")) == expected,
                f"Pinned license notice mismatch: {notice}")
    project_resources = MARK_I_RESOURCES if bundle.stem == MARK_I_BUNDLE else PROJECT_RESOURCES
    for name, relative in project_resources.items():
        installed, original = resources / name, source / relative
        regular_file(installed)
        regular_file(original)
        require(file_digest(installed) == file_digest(original),
                f"Packaged resource differs from source: {installed}")
    info_path = resources / "moduleinfo.json"
    regular_file(info_path)
    try:
        info = module_metadata_json(info_path.read_bytes())
        classes = info["Classes"]
        require(isinstance(classes, list) and len(classes) == 2,
                f"Expected the processor and controller metadata: {info_path}")
        require({entry["Name"] for entry in classes} == set(class_names),
                f"Unexpected module class names: {info_path}")
        require(all(re.fullmatch(r"[0-9A-Fa-f]{32}", entry["CID"]) for entry in classes),
                f"Invalid module class identifier: {info_path}")
        require(all(entry["CID"].upper() == CLASS_IDS[entry["Name"]] for entry in classes),
                f"Unexpected module class identifier for its name: {info_path}")
    except (KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise PackageError(f"Malformed module metadata: {info_path}: {exc}") from exc
    stem = bundle.stem
    if target_platform == "Linux":
        require(architecture != "universal", "Universal packages are supported only on Darwin")
        folder = "x86_64-linux" if architecture == "x86_64" else "aarch64-linux"
        module = bundle / "Contents" / folder / f"{stem}.so"
    elif target_platform == "Windows":
        require(architecture != "universal", "Universal packages are supported only on Darwin")
        folder = "x86_64-win" if architecture == "x86_64" else "arm64-win"
        module = bundle / "Contents" / folder / f"{stem}.vst3"
    else:
        plist_path = bundle / "Contents/Info.plist"
        regular_file(plist_path)
        try:
            bundle_info = plistlib.loads(plist_path.read_bytes())
        except (ValueError, TypeError, ExpatError) as exc:
            raise PackageError(f"Malformed bundle Info.plist: {plist_path}: {exc}") from exc
        require(isinstance(bundle_info, dict), f"Expected an Info.plist dictionary: {plist_path}")
        require(bundle_info.get("CFBundleExecutable") == stem,
                f"CFBundleExecutable must match the bundle stem {stem}: {plist_path}")
        # The pinned SDK's public.sdk/samples/vst/again/mac/Info.plist declares
        # VST3 modules as BNDL; an application/framework is not this bundle type.
        require(bundle_info.get("CFBundlePackageType") == "BNDL",
                f"CFBundlePackageType must be BNDL: {plist_path}")
        module = bundle / "Contents/MacOS" / stem
    observed = native_architectures(module, target_platform)
    expected = {"x86_64", "arm64"} if architecture == "universal" else {architecture}
    require(observed == expected, f"Module architecture {sorted(observed)} differs from {architecture}: {module}")
    if target_platform != "Windows":
        require(module.stat().st_mode & 0o111 != 0, f"Native module is not executable: {module}")
    return module.relative_to(bundle).as_posix()


def walk_payload(path: Path, archive_name: str, boundary: Path, allow_links: bool):
    """Walk without following links; link targets must stay in their own tree."""
    safe_member(archive_name)
    details = path.lstat()
    if stat.S_ISLNK(details.st_mode):
        require(allow_links, f"Symlink outside a plug-in bundle: {path}")
        target = os.readlink(path)
        require(target and not os.path.isabs(target) and "\\" not in target and ":" not in target
                and not any(ord(c) < 32 or ord(c) == 127 for c in target),
                f"Unsafe symlink target: {path}")
        try:
            resolved = path.resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise PackageError(f"Dangling or cyclic symlink: {path}") from exc
        require(resolved.is_relative_to(boundary), f"Symlink escapes its bundle: {path}")
        record = {"path": archive_name, "type": "symlink", "mode": stat.S_IMODE(details.st_mode),
                  "size_bytes": len(os.fsencode(target)), "target": target,
                  "sha256": digest(os.fsencode(target))}
        yield record, path
    elif stat.S_ISDIR(details.st_mode):
        yield {"path": archive_name, "type": "directory", "mode": stat.S_IMODE(details.st_mode),
               "size_bytes": 0}, path
        for child in sorted(path.iterdir(), key=lambda item: item.name):
            yield from walk_payload(child, f"{archive_name}/{child.name}", boundary, allow_links)
    elif stat.S_ISREG(details.st_mode):
        require(details.st_size <= MAX_FILE_BYTES, f"Oversized payload file: {path}")
        yield {"path": archive_name, "type": "file", "mode": stat.S_IMODE(details.st_mode),
               "size_bytes": details.st_size, "sha256": file_digest(path)}, path
    else:
        raise PackageError(f"Unsupported special file: {path}")


def starter_payloads(source: Path) -> list:
    """Require the documented generated bank and bind its bytes to the inventory."""
    presets = clean_directory(source / "presets", "Presets")
    regular_file(presets / "README.md")
    clean_directory(presets / "starter", "Starter bank")
    # Import only this packager's trusted neighboring implementation, never a
    # Python file supplied through --source-root or a module found on sys.path.
    generator_path = Path(__file__).resolve().with_name("generate_starter_presets.py")
    regular_file(generator_path)
    spec = importlib.util.spec_from_file_location("_package_starter_generator", generator_path)
    require(spec is not None and spec.loader is not None, "Cannot load the starter bank generator")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    expected = generator.generated_files()
    payloads = list(walk_payload(presets, "presets", presets, False))
    prefix = "presets/starter/"
    observed = {entry["path"][len(prefix):]: entry for entry, _ in payloads
                if entry["path"].startswith(prefix) and entry["type"] != "directory"}
    require(set(observed) == set(expected),
            "Starter bank files differ from generated bank: "
            f"missing {sorted(set(expected) - set(observed))}; "
            f"unexpected {sorted(set(observed) - set(expected))}")
    for name, content in expected.items():
        entry = observed[name]
        require(entry["type"] == "file" and entry["size_bytes"] == len(content)
                and entry["sha256"] == digest(content),
                f"Starter bank generated file is stale or changed: {presets / 'starter' / name}")
    return payloads


def demo_payloads(source: Path) -> list:
    """Require the original MIDI demo and preserve its complete documented tree."""
    demos = clean_directory(source / "demos", "Demos")
    regular_file(demos / "README.md")
    regular_file(demos / "prealpha-demo.mid")
    # As for starter presets, execute only the trusted generator adjacent to
    # this packager, never a Python file supplied through --source-root.
    generator_path = Path(__file__).resolve().with_name("generate_prealpha_demo.py")
    regular_file(generator_path)
    spec = importlib.util.spec_from_file_location("_package_demo_generator", generator_path)
    require(spec is not None and spec.loader is not None, "Cannot load the MIDI demo generator")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    expected = generator.generated_midi()
    payloads = list(walk_payload(demos, "demos", demos, False))
    observed = {entry["path"]: entry for entry, _ in payloads}
    for filename in ("README.md", "prealpha-demo.mid"):
        entry = observed.get(f"demos/{filename}")
        require(entry is not None and entry["type"] == "file" and entry["size_bytes"] > 0,
                f"Missing regular nonempty demo file in inventory: {demos / filename}")
    entry = observed["demos/prealpha-demo.mid"]
    require(entry["type"] == "file" and entry["size_bytes"] == len(expected)
            and entry["sha256"] == digest(expected),
            f"Generated MIDI demo is stale or changed: {demos / 'prealpha-demo.mid'}")
    return payloads


def git_text(source: Path, *arguments: str) -> str:
    result = subprocess.run(["git", "-C", str(source), *arguments], check=False,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    require(result.returncode == 0, f"Cannot read source Git metadata: {' '.join(arguments)}")
    return result.stdout.rstrip("\r\n")


def source_metadata(source: Path) -> dict:
    revision = git_text(source, "rev-parse", "--verify", "HEAD")
    require(re.fullmatch(r"[0-9a-f]{40,64}", revision) is not None, "Invalid source revision")
    changes = git_text(source, "status", "--porcelain=v1", "--untracked-files=all").splitlines()
    inputs = []
    selected = [source / "CMakeLists.txt"]
    for relative in ("cmake", "include", "src", "plugins/vst3"):
        directory = source / relative
        require(directory.is_dir() and not directory.is_symlink(), f"Missing source input directory: {directory}")
        selected.extend(directory.rglob("*"))
    for path in sorted(selected):
        require(not path.is_symlink(), f"Symlink build input refused: {path}")
        if path.is_file():
            inputs.append({"path": path.relative_to(source).as_posix(),
                           "size_bytes": path.stat().st_size, "sha256": file_digest(path)})
    return {"revision": revision, "dirty": bool(changes), "status_porcelain": changes,
            "build_input_files": inputs,
            "scope": "Packaging checkout and current source bytes; not proof that the modules were built from this checkout."}


def add_entry(archive: tarfile.TarFile, record: dict, path: Path | None, data: bytes | None = None):
    info = tarfile.TarInfo(record["path"])
    info.mode = record["mode"]
    info.mtime = 0
    if record["type"] == "directory":
        info.type = tarfile.DIRTYPE
        archive.addfile(info)
    elif record["type"] == "symlink":
        require(path is not None and path.is_symlink() and os.readlink(path) == record["target"],
                f"Symlink changed during packaging: {path}")
        info.type, info.linkname = tarfile.SYMTYPE, record["target"]
        archive.addfile(info)
    else:
        info.size = record["size_bytes"]
        if data is not None:
            archive.addfile(info, io.BytesIO(data))
        else:
            require(path is not None and not path.is_symlink(), f"Payload changed during packaging: {path}")
            with path.open("rb") as stream:
                archive.addfile(info, stream)


def verify_archive(path: Path, entries: list[dict], manifest: bytes) -> None:
    expected = {entry["path"]: entry for entry in entries}
    expected["MANIFEST.json"] = {"type": "file", "mode": 0o644, "size_bytes": len(manifest),
                                 "sha256": digest(manifest)}
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        require(len(members) == len(expected) and {m.name for m in members} == set(expected),
                "Archive membership differs from the package manifest")
        for member in members:
            entry = expected[member.name]
            require(member.mode == entry["mode"], f"Archive mode mismatch: {member.name}")
            if entry["type"] == "directory":
                require(member.isdir(), f"Archive directory mismatch: {member.name}")
            elif entry["type"] == "symlink":
                require(member.issym() and member.linkname == entry["target"],
                        f"Archive symlink mismatch: {member.name}")
            else:
                require(member.isfile() and member.size == entry["size_bytes"],
                        f"Archive file mismatch: {member.name}")
                with archive.extractfile(member) as stream:
                    require(hashlib.file_digest(stream, "sha256").hexdigest() == entry["sha256"],
                            f"Archive content mismatch or input changed: {member.name}")


def package(bundle_root: Path, output_dir: Path, source_root: Path = ROOT,
            target_platform: str | None = None, architecture: str | None = None,
            name: str | None = None, *, include_mark_i: bool = False) -> dict:
    target_platform = target_platform or platform.system()
    require(target_platform in ("Linux", "Windows", "Darwin"), "Unsupported platform")
    architecture = canonical_architecture(architecture or platform.machine())
    source = clean_directory(source_root, "Source root")
    bundles = clean_directory(bundle_root, "Bundle root")
    output = Path(os.path.abspath(output_dir))
    require(not output.is_symlink() and all(not parent.is_symlink() for parent in output.parents),
            "Output directory has a symlink component")
    require(not output.is_relative_to(bundles), "Output directory must be outside the bundle root")
    require(not output.is_relative_to(source / "presets"), "Output directory must be outside presets")
    require(not output.is_relative_to(source / "demos"), "Output directory must be outside demos")
    metadata = source_metadata(source)
    name = safe_name(name or f"rhodes-prealpha-{target_platform.lower()}-{architecture}-{metadata['revision'][:12]}")
    outputs = {"archive": output / f"{name}.tar.gz", "manifest": output / f"{name}.manifest.json",
               "checksum": output / f"{name}.tar.gz.sha256"}
    require(all(not p.exists() and not p.is_symlink() for p in outputs.values()),
            "An output already exists; use a new --name or --output-dir")
    payloads, modules = [], []
    variants = list(zip(BUNDLES, CLASS_NAMES))
    if include_mark_i:
        variants.append((MARK_I_BUNDLE, MARK_I_CLASSES))
    for stem, class_names in variants:
        bundle = bundles / f"{stem}.vst3"
        module = validate_bundle(bundle, source, target_platform, architecture, class_names)
        modules.append({"bundle": bundle.name, "module": f"{bundle.name}/{module}"})
        payloads.extend(walk_payload(bundle, bundle.name, bundle, True))
    for relative, archive_name in (("docs/PREALPHA.md", "QUICKSTART.md"), ("RIGHTS.md", "RIGHTS.md")):
        path = source / relative
        regular_file(path)
        payloads.extend(walk_payload(path, archive_name, source, False))
    payloads.extend(starter_payloads(source))
    payloads.extend(demo_payloads(source))
    entries = [entry for entry, _ in payloads]
    require(len({entry["path"].casefold() for entry in entries}) == len(entries),
            "Package contains duplicate or case-colliding paths")
    require(sum(entry["size_bytes"] for entry in entries) <= MAX_PACKAGE_BYTES, "Package exceeds size limit")
    manifest = json_bytes({
        "schema_version": 1, "package_kind": "experimental-vst3-prealpha", "name": name,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "platform": target_platform, "architecture": architecture, "source": metadata,
        "verification": {
            "scope": "Complete editor bundles, frozen class identities, pinned notices, source resources, generated starter bank, generated MIDI demo, native bundle metadata/header architecture and archive integrity only.",
            "plugin_execution": "Not performed by this tool; retain SDK, module and host test evidence separately.",
            "release_authorization": "Not established by packaging; RIGHTS.md remains applicable.",
        },
        "modules": modules, "presets_included": True, "demos_included": True,
        "entries_scope": "Payload entries only; MANIFEST.json is identical to the external manifest and is excluded from its own hash inventory.",
        "entries": entries,
    })
    output.mkdir(parents=True, exist_ok=True)
    clean_directory(output, "Output directory")
    with tempfile.TemporaryDirectory(prefix=".rhodes-package-", dir=output) as temporary:
        stage = Path(temporary)
        archive_path = stage / outputs["archive"].name
        with archive_path.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as compressed:
                with tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as archive:
                    for record, path in payloads:
                        add_entry(archive, record, path)
                    add_entry(archive, {"path": "MANIFEST.json", "type": "file", "mode": 0o644,
                                        "size_bytes": len(manifest)}, None, manifest)
        verify_archive(archive_path, entries, manifest)
        archive_hash = file_digest(archive_path)
        (stage / outputs["manifest"].name).write_bytes(manifest)
        (stage / outputs["checksum"].name).write_text(
            f"{archive_hash}  {outputs['archive'].name}\n", encoding="ascii", newline="\n")
        published = []
        try:
            # Hard-link publication is atomic and refuses existing names, even
            # when another writer wins the race after the initial existence check.
            # The archive is the last published file and acts as commit marker.
            for key in ("manifest", "checksum", "archive"):
                staged = stage / outputs[key].name
                os.link(staged, outputs[key])
                published.append((staged, outputs[key]))
        except OSError:
            for staged, final in reversed(published):
                if final.exists() and os.path.samestat(staged.stat(), final.stat()):
                    final.unlink()
            raise
    return {**{key: str(value) for key, value in outputs.items()},
            "archive_sha256": archive_hash, "payload_entries": len(entries),
            "source_revision": metadata["revision"], "source_dirty": metadata["dirty"]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bundle-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, default=ROOT)
    parser.add_argument("--platform", choices=("Linux", "Windows", "Darwin"), default=platform.system())
    parser.add_argument("--architecture", default=platform.machine())
    parser.add_argument("--name", help="Simple output filename stem, without .tar.gz")
    parser.add_argument("--include-mark-i", action="store_true", help="include the validated RhodesMarkI bundle")
    args = parser.parse_args(argv)
    try:
        result = package(args.bundle_root, args.output_dir, args.source_root,
                         args.platform, args.architecture, args.name, include_mark_i=args.include_mark_i)
    except (PackageError, OSError, tarfile.TarError, ValueError) as exc:
        print(f"Pre-alpha packaging failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
