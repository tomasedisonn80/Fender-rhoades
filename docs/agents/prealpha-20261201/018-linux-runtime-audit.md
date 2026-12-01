# Agent 018 — Linux runtime artifact audit

## Scope and outcome

Actual worker 018 inspected the three existing editor-enabled bundles in
`build/prealpha-vst3/VST3/Release` on 2026-12-01. This was a bounded read-only
review assigned by the integrator under HOST-005. AGENTS.md, README.md, the
canonical project state, PROJECT_STATE.md, ROADMAP.md, PREALPHA.md and the relevant
CMake/package implementation were read. No Git, task-state, source, bundle or
build changes were made; no full build or test suite was started.

**ELF dependency resolution passes on this one environment. Packaging has a
concrete metadata-parser blocker at the observed source snapshot.** All three
modules resolve their libraries and relocations both with the supplied build
environment and with `LD_LIBRARY_PATH` removed. The current packager rejects all
three SDK-generated `moduleinfo.json` files because they contain trailing commas.
This report records that failure; it does not change or normalize the inputs.

The retained [inspection data](018-linux-runtime-audit.json) records exact
commands, ELF output, dependency mappings, resource hashes, parser errors and
before/after bundle snapshots. Its SHA-256 is
`af3e1bb7f7228d58b3e3a6017615091eefc79bc4f27c8903034c412c43a01daf`.
The recorded inspection interval is 18:12:29.865738–18:12:30.483734 UTC.
All 30 bundle files and the inspected package-validator source stayed unchanged
during that interval. This binding is to observed artifact bytes; it does not
independently establish which source revision produced the binaries.

## Environment and method

The observed host identifies itself as Debian GNU/Linux 13 (trixie), version
13.7, Linux kernel 6.18.57, x86_64; `getconf GNU_LIBC_VERSION` reports glibc 2.41.
Commands were run after sourcing
`/workspace/scratch/65a43d553c6e/.tools/build-env.sh`.
The prepared environment selects runtime libraries under the workspace
`.sysroot/usr/lib/x86_64-linux-gnu` directory. A second `ldd -r` pass removes only
`LD_LIBRARY_PATH`; its libraries resolve under `/lib/x86_64-linux-gnu` on this
same host. That second pass is not another distro, container or machine test.

For each `.so`, inspection used `file -L`, `readelf -h`, `readelf -lW`,
`readelf -dW`, `readelf -n`, `readelf -VW`, `readelf --wide --dyn-syms`, and
`ldd -r`. Resource identity used SHA-256 and the read-only
`tools.package_prealpha.validate_bundle(...)` function. Python bytecode writing
was disabled for that import. The dependency-closure version scan reads each
library's **version needs**, excluding its version definitions.

## Exact modules and ELF boundary

| Variant | Module SHA-256 |
| --- | --- |
| Direct / `RhodesResearch.so` | `f1a4c21b92c2091cfa4e2bdd750c987e7aef0bff9b212a3893de177b8538573b` |
| Filtered / `RhodesResearchFiltered.so` | `9e643b72510f3e6e7c052ea73021a0fd315fc71ad9fb9a945de0c23baa808d37` |
| Quadrature / `RhodesResearchQuadrature.so` | `9bd66d2d1ea7202346d9ef1dfa30bbeca57d06e3d1f0bda960793c55424ab268` |

All three are stripped ELF64 little-endian GNU/Linux x86-64 shared objects
(`ET_DYN`) with entry address zero. None has a `PT_INTERP` segment, as expected
for a host-loaded shared module. The `/lib64/ld-linux-x86-64.so.2` shown by `ldd`
belongs to the dependency-trace context; it is not an embedded interpreter path
in these plug-ins. All three export `GetPluginFactory`, `ModuleEntry` and
`ModuleExit`.

None contains `DT_RPATH` or `DT_RUNPATH`. The modules therefore carry no observed
absolute workspace runtime search path. All direct `DT_NEEDED` entries are
SONAMEs, with no absolute paths. No GNU property note declares an ISA level;
this absence alone does not certify a minimum CPU instruction set. These are
x86-64 artifacts, with no arm64 or 32-bit module in the inspected bundles.

## Dynamic dependencies and ABI floor

Each variant has the same 18 direct dependencies:

| Family | Direct SONAMEs |
| --- | --- |
| X11/XCB and keyboard | `libxcb.so.1`, `libxcb-util.so.1`, `libxcb-cursor.so.0`, `libxcb-xkb.so.1`, `libxkbcommon.so.0`, `libxkbcommon-x11.so.0` |
| Drawing, text and fonts | `libcairo.so.2`, `libpangocairo-1.0.so.0`, `libpangoft2-1.0.so.0`, `libpango-1.0.so.0`, `libfontconfig.so.1` |
| Supporting libraries | `libglib-2.0.so.0`, `libgobject-2.0.so.0`, `libexpat.so.1` |
| Language and C runtime | `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6` |

Each `ldd -r` pass resolves 47 shared-library mappings, including indirect
dependencies, plus the loader/vDSO. All six passes exit zero with empty stderr
and no missing-library or undefined-symbol diagnostics. This is dependency and
relocation evidence, not a VST3 host, editor, audio or DAW result.

All three modules directly require the following maximum numeric versions:

| Provider | Observed requirement | Concrete imported symbol examples |
| --- | --- | --- |
| `libc.so.6` | `GLIBC_2.38` | `__isoc23_sscanf`, `__isoc23_strtol` |
| `libm.so.6` | `GLIBC_2.38` | `fmod` |
| `libstdc++.so.6` | `GLIBCXX_3.4.32`, `CXXABI_1.3.15` | `_ZSt21ios_base_library_initv`, `__cxa_call_terminate` |
| `libgcc_s.so.1` | `GCC_3.0` | Complete version-needs record is retained in the JSON |
| Both xkbcommon providers | `V_0.5.0` | Complete version-needs record is retained in the JSON |

The inspected prepared dependency closure has no numeric GLIBC requirement above
2.38, although it has other provider-specific/private requirements recorded in
the JSON. This describes those concrete library bytes. Because these libraries
are external to the bundles, another host can select different versions and
transitive requirements.

Consequently, glibc 2.38 and libstdc++ providers exposing **both** named C++
version sets are necessary ABI conditions for these modules. A lower provider
cannot satisfy the recorded imports. These conditions are not a minimum-OS
certification or a sufficient compatibility guarantee: all remaining symbols,
SONAMEs, host interfaces, X11 behavior and deployment conditions still matter.

## Resource completeness and packaging blocker

Each bundle contains its executable module and nine regular resource files:
`rhodes-suitcase.png`, `rhodes-suitcase.uidesc`, `moduleinfo.json`,
`THIRD_PARTY_NOTICES.md`, and the five SDK/VSTGUI/RapidJSON/miniz/Expat license
notices. The photo, UI description and project notices match the source hashes
in all three bundles. All five license files match the packager's pinned hashes
after its documented line-ending normalization. No inspected payload file is a
symlink. No third-party shared library is bundled, so the runtime dependencies
above must be supplied by the destination environment.

**Observed blocker:** all three `moduleinfo.json` files contain trailing commas
before closing objects and arrays, beginning with the `Factory Info.Flags`
object. The SDK-generated metadata and the packager's strict JSON parser disagree.
At the inspected `tools/package_prealpha.py` SHA-256
`8f4696fd14019f31b8b6a4e11e3247b4903595bc8019c92dd27a84f757503880`,
`validate_bundle(...)` fails with `PackageError: Malformed module metadata` for
all three files. The first error is line 12, column 5; character offsets are
306, 314 and 316 for Direct, Filtered and Quadrature respectively. The raw
metadata and complete failures are retained. Resource presence passes, but the
packaging validation gate does not pass at this snapshot.

The integrator was notified immediately. The next concrete step is a narrowly
scoped metadata compatibility fix that preserves duplicate-key, identifier and
class-name checks, followed by verification against these actual generated
files. Any later repair belongs in a new report; this report preserves the
original observation.

## Usable runtime boundary and remaining work

The observed modules have a viable local Linux x86-64 dependency/relocation
boundary on this prepared Debian host and on the same host's default library
paths. A destination needs a matching x86-64 VST3 host, the complete bundles,
compatible C/C++ runtime providers, the listed GUI libraries and an X11-capable
host/editor environment. The repository's quickstart already limits the editor
to X11 and leaves native Wayland operation unqualified.

No missing local library, absolute embedded search path or missing photo/UI
resource was found. The immediate delivery blocker is the metadata parser
mismatch. Older-runtime portability is also bounded by the explicit symbol
versions above; broad Linux support requires selecting a supported build
baseline and actually running the resulting artifacts on that baseline.
No other distro, ARM architecture, named DAW, display-scale configuration,
physical audio device, signing/release process or listening result was tested
by this audit. The integrator's separate build/test run remains responsible for
its own execution evidence.
