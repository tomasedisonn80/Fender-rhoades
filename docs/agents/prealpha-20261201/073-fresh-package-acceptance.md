# Agent 073 — Fresh Linux package acceptance

## Disposition

**Accept the recorded Linux development-package gate.** Actual worker
`/root/a073_fresh_package_acceptance` independently read the completed run
`build/prealpha-vst3/prealpha-runs/20261201T192511568794Z-6fda14b2` and the
matching archive and sidecars in `build/prealpha-packages`. The audit executed
read-only Python JSON/XML/tar/hash comparisons and source/log inspection; it
did not build, run CTest, load/install modules, extract the archive, change Git
or canonical state, or create nested workers. This report is the only change.

## Executed run and source binding

`summary.json` records `status: passed`, `source_unchanged: true`,
`failed_stage: null`, and seven completed stages, each with exit code zero.
Every stage result equals its separate numbered JSON record and its argv
equals the corresponding plan entry; every stage has a nonempty execution log.
The run spans `2026-12-01T19:25:11.641901+00:00` through
`2026-12-01T19:25:50.928517+00:00`. The plan's `execution: planned-only` field
does not substitute for these actual execution records.

The commands below use these exact path abbreviations:

```text
S=/workspace/scratch/65a43d553c6e/Fender-rhoades
B=$S/build/prealpha-vst3
R=$B/prealpha-runs/20261201T192511568794Z-6fda14b2
P=$S/build/prealpha-packages
PY=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3
SDK=/workspace/scratch/65a43d553c6e/vst3sdk
NAME=rhodes-prealpha-linux-x86_64-20261201T192511568794Z-6fda14b2
```

| Stage | Recorded command, with the abbreviations above | Exit |
|---|---|---|
| 1: starter-presets | `$PY $S/tools/generate_starter_presets.py --check` | 0 |
| 2: prealpha-demo | `$PY $S/tools/generate_prealpha_demo.py --check` | 0 |
| 3: configure | `cmake -S $S -B $B -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DRHODES_BUILD_VST3=ON -DRHODES_BUILD_VST3_EDITOR=ON -DRHODES_VST3_SDK_ROOT=$SDK -DPython3_EXECUTABLE=$PY -DSMTG_CREATE_PLUGIN_LINK=OFF` | 0 |
| 4: build-all | `cmake --build $B --config Release --parallel 4` | 0 |
| 5: build-vst3-checks | `cmake --build $B --config Release --parallel 4 --target rhodes_vst3_checks` | 0 |
| 6: ctest | `ctest --test-dir $B -C Release --parallel 4 --output-on-failure --no-tests=error --output-junit $R/ctest.xml --output-log $R/ctest.log` | 0 |
| 7: package | `$PY $S/tools/package_prealpha.py --bundle-root $B/VST3/Release --output-dir $P --source-root $S --platform Linux --architecture x86_64 --name $NAME` | 0 |

The build reused the existing build tree: stage 4's log records nine build/link
steps including all three modules; stage 5 reports `ninja: no work to do.` This
is a fresh successful helper execution, not a claim of a clean rebuild.

The three source snapshots (`source-before.json`, `source-after-tests.json`,
`source-after.json`) contain identical inventories of **283 files**. Independently
recomputing SHA-256 of their canonical inventory serialization reproduces
`784cfe901d6a535d7563864222fb079e730dbcde2a9cb5225f51577b36e888dc`.
All 283 current files still matched those recorded sizes and hashes at audit;
the package's 44 build-input records exactly match their snapshot entries.
Snapshot file hashes differ because their capture timestamps differ.

## Test acceptance

JUnit contains **577 distinct cases**, all with `status="run"`, with zero
failures, errors, disabled cases, or skips. Both recorded CTest logs contain
577 `Passed` result lines and identical bytes. There are **13** native photo
lifecycle cases. The repaired `vst3.photo_lifecycle.reopen_cycles` case ran for
`1.36442` seconds and its output states `PASS native photo lifecycle reopen_cycles`.
The tested source snapshot and current lifecycle source both hash to
`e372043edbf3c5ff8f0f460d1087a0f95cbd56a1723c2fe4dc6566c05f46e32a`;
inspection confirms the `host.pump(false)` paint synchronization repair is present.
CTest's generated commands point the lifecycle case at the Direct bundle and
the loaded starter-preset test at all three bundles in `$B/VST3/Release`.

## Archive acceptance

The archive is **7,592,379 bytes**. Its computed hash equals both the checksum
sidecar and stage 7's logged `archive_sha256`. Reading members without extracting
found **73 unique members: 72 payload entries plus `MANIFEST.json`**. The embedded
manifest is byte-identical to the external manifest.

All 72 payload paths, types, sizes, modes, and all 54 payload-file hashes match
the manifest. Every payload also matches its source/build file bytes and mode.
There are 18 directories and 55 regular files including the embedded manifest;
there are **no symlinks, hard links, special files, duplicate paths, absolute
paths, or traversal components**. All owners/groups and timestamps are normalized
to zero. The complete archive has 24 entries with mode `0755`, 29 with `0644`,
and 20 with `0600`; the embedded manifest is `0644`.

Each of the **three complete bundles** contains its native module, module metadata,
photo, editor description, and six notices/licenses: ten regular files per bundle.
The modules are ELF files with mode `0755` and match the corresponding actual
build outputs byte for byte:

| Module under `Contents/x86_64-linux/` | Bytes | SHA-256 |
|---|---:|---|
| `RhodesResearch.so` | 3,204,856 | `f1a4c21b92c2091cfa4e2bdd750c987e7aef0bff9b212a3893de177b8538573b` |
| `RhodesResearchFiltered.so` | 3,217,144 | `9e643b72510f3e6e7c052ea73021a0fd315fc71ad9fb9a945de0c23baa808d37` |
| `RhodesResearchQuadrature.so` | 3,208,952 | `9bd66d2d1ea7202346d9ef1dfa30bbeca57d06e3d1f0bda960793c55424ab268` |

The payload also contains **18 presets**, six each for Direct, Filtered, and
Quadrature, the starter guide and manifest, `RIGHTS.md`, the current quickstart,
and the MIDI demo with its guide. The quickstart equals current `docs/PREALPHA.md`;
the demo and guide equal current `demos/` files.

| Artifact | SHA-256 |
|---|---|
| `$NAME.tar.gz` | `374ce7d6232b0d96f07865a1daa3a2ae94344a47cd67467b2ba6cf779c3830b7` |
| `$NAME.manifest.json` / embedded `MANIFEST.json` | `d9ca7622c221900c05ddd2b4085ca3c16ecb78e23b9eded569f5008b113bc017` |
| `$NAME.tar.gz.sha256` | `89db68648d780193e6818ed6ff08e2185fd1dec34d4a2819a051c362806da10d` |
| `$R/summary.json` | `e23b3ab7fdae1a9eca0d38f9d49632e1f8427684e318c3fe473371622325006e` |
| `$R/ctest.xml` | `cc98fd44c39c0d978f197f238394471849df37e58e21290f9a76e339508ead91` |
| `$R/06-ctest.log` and `$R/ctest.log` | `84554257b2b732615206c4ad93339dcac898bffcd63a0d646fdcacd9ea8e21e3` |
| `QUICKSTART.md` — 15,870 bytes | `e7e655952be26818e3e87611f5099b3092fb9fce3dfd6f54a1ba5d9218ef8a21` |
| `demos/README.md` — 4,668 bytes | `929e173e75a43893cbe5614a9d5685d2ed04db4ff0e5b9471a15aea326cdc0bc` |
| `demos/prealpha-demo.mid` — **812 bytes** | `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199` |
| `presets/starter/manifest.json` — 14,513 bytes | `fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd` |

## Boundaries and handoff

The package correctly records **dirty source** at revision
`36512d6e846c679173dc825648ae6a5ab729acb2`; its provenance is the hashed working-tree
inputs and observed local execution, not pristine revision-only reproducibility.
The snapshot excludes the external SDK and Python caches. This review accepts
the Linux x86_64 archive and retained test evidence only. Native Windows execution
of the current changes remains **unrun**; native macOS editor behavior, named-DAW
operation, listening/device deadlines, measured instrument fidelity, and public
release authorization are not established by this gate. Earlier failed evidence
remains historical. The integrator may retain this exact package and run evidence
for the current delivery; overall HOST-005/campaign acceptance remains the
integrator's responsibility.
