# Agent 005 — reusable pre-alpha packaging

## Scope and source

- Campaign: requested 100-agent pre-alpha development, 1 December 2026.
- Starting repository revision: `fe5d935521368567e3bb26ca786da43c9da12245`. The implementation below was tested as working-tree additions; this is not a claim that they were in that commit.
- Assigned implementation paths: `tools/package_prealpha.py` and `tests/python/test_package_prealpha.py`.
- Read the repository operating contract, current README, roadmap, canonical task state and project dashboard. This is a bounded integrator-assigned task; no canonical state or Git mutations were made.

## Delivered behavior

- Packages all three complete editor-enabled VST3 bundles, `QUICKSTART.md` from `docs/PREALPHA.md`, `RIGHTS.md`, and the starter `presets/` tree when present.
- Writes a compressed tar archive, an identical internal/external JSON manifest, and a SHA-256 sidecar. No existing output is overwritten. Staged archives are verified before atomic no-replace publication; the archive is published last.
- Records per-payload hashes, sizes and modes, safe internal symlink targets, source revision, dirty status and hashes of current core/plugin/CMake source inputs. It explicitly states that these are packaging-checkout metadata, not proof of the binary build inputs or successful plug-in execution.
- Checks pinned SDK/VSTGUI/RapidJSON/miniz/Expat notices, project editor resources, class-name metadata, expected native module path, native header architecture, and Unix executable mode. Notice verification permits LF/CRLF checkout line endings while preserving and hashing the original packaged bytes.
- Rejects incomplete bundles, missing/empty notices, unexpected resources, unsafe/dangling/escaping links, special files, unsafe/case-colliding archive names, output inside bundle inputs, and changed payload content. Preserves ordinary bundle modes and safe internal links; normalizes archive timestamps and ownership.

## CLI integration

```sh
python3 tools/package_prealpha.py --bundle-root build/vst3/VST3/Release --output-dir build/prealpha --platform Linux --architecture x86_64 --name rhodes-prealpha-linux
```

JSON stdout reports `archive`, `manifest`, `checksum`, `archive_sha256`, `payload_entries`, `source_revision`, and `source_dirty`. Platform choices are `Linux`, `Windows`, and `Darwin`; architecture aliases include x64/AMD64/x86_64 and ARM64/aarch64, with explicit Darwin universal support. Publishing requires local filesystem hard-link support. There is no overwrite flag.

## Executed verification

1. `python3 -m unittest discover -s tests/python -p test_package_prealpha.py -v` — **17 tests passed** on Linux/Python in this workspace. The initial 16-test pass was followed by a focused Git-porcelain preservation correction and the final 17-test pass.
2. `python3 tools/package_prealpha.py --help` — completed with exit code 0.
3. Compared the five configured license digests against the actual pinned local SDK/VSTGUI notices and repository Expat notice — **all five matched**.

The synthetic test fixtures cover archive byte/mode fidelity and checksum; source metadata; LF/CRLF notices; Linux x86-64/ARM64, PE ARM64, and universal Mach-O header handling; retained safe symlinks; missing/modified inputs; escaping/dangling links; wrong architecture/format/metadata; existing outputs; staged input mutation; and failed-publication rollback. Synthetic headers are intentionally non-loadable test data, not successful platform builds.

## Limits and next step

- A real built-bundle invocation is left to the integrator after the current native build. This report claims no actual plug-in loading, SDK validation, DAW session, listening test, Windows/macOS execution, signing/notarization, physical fidelity or release publication.
- This command packages experimental development artifacts. It grants no software/photo license and does not change `RIGHTS.md`.
- CI integration, native binary smoke tests, independent review and source-bound campaign evidence are owned by the integrator.

## Tested implementation hashes

| Path | SHA-256 |
|---|---|
| `tools/package_prealpha.py` | `cfc18800d27a317c0c60092fcd30cb1b9e417aa34a152c4148092346424ef650` |
| `tests/python/test_package_prealpha.py` | `a114c106081bce663955a61815aa0c54655b57878c2b4a9390724e230eaabcf5` |
