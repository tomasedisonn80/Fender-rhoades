# Agent 051 — Linux CI package ABI review

Actual worker 051 inspected the three modules inside
`build/prealpha-ci-36512d6/experimental-vst3-Linux-X64.zip` on 2026-12-01,
under the integrator's bounded HOST-005 assignment. The inner archive identifies
revision `36512d6e846c679173dc825648ae6a5ab729acb2`, run `46717637325`,
attempt `1`; its SHA-256 is
`752d2fa1190d7952e22fd0c025f6c8332314212e518cfc1a09ed108d454fe718`.
That digest matches its sidecar, and all three module hashes match the package
manifest. This review binds findings to these bytes, without independently
certifying the build-to-source relationship.

## Method and exact findings

Python inspected archive members for absolute/traversing paths and nonregular
payloads before copying only the three modules into the ignored
`build/prealpha-review051/` directory. ELF inspection used `readelf -hW`,
`-dW`, `-VW`, `--wide --dyn-syms`, and `-p .comment` per module: all 15 commands
exited zero. Raw output and `elf-summary.json` remain in that directory. No
module, loader, `ldd`, host or audio test was executed.

| Module | Bytes | SHA-256 |
| --- | ---: | --- |
| `RhodesResearch.so` | 3,528,576 | `afb29360ef8de98d6f677dce573526e6e9541e319f92d22b28b107aaf4ace3fe` |
| `RhodesResearchFiltered.so` | 3,540,864 | `5de4838cd312ef9f72b66b7b41d30e547ce2d54132d3f40914674ee7eba1ba66` |
| `RhodesResearchQuadrature.so` | 3,536,768 | `4f2d960c01cac77d51667e60850b1e2ec5ecb7f055f64b7b0578f51c1271aa22` |

All three are **ELF64, little-endian, x86-64, ET_DYN** shared objects. None has
`DT_RPATH` or `DT_RUNPATH`. Their identical 18 direct `DT_NEEDED` entries are:

| Family | Direct SONAMEs |
| --- | --- |
| X11/XCB and keyboard | `libxcb.so.1`, `libxcb-util.so.1`, `libxcb-cursor.so.0`, `libxcb-xkb.so.1`, `libxkbcommon.so.0`, `libxkbcommon-x11.so.0` |
| Drawing and fonts | `libcairo.so.2`, `libpangocairo-1.0.so.0`, `libpangoft2-1.0.so.0`, `libpango-1.0.so.0`, `libfontconfig.so.1` |
| Supporting libraries | `libglib-2.0.so.0`, `libgobject-2.0.so.0`, `libexpat.so.1` |
| Runtime | `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6` |

For every module, maximum numeric **required** versions are `GLIBC_2.38`,
`GLIBCXX_3.4.32`, and `CXXABI_1.3.15`. Concrete undefined imports include
`__isoc23_sscanf`, `__isoc23_strtol`, and `fmod` at GLIBC 2.38;
`_ZSt21ios_base_library_initv` at GLIBCXX 3.4.32; and `__cxa_call_terminate`
at CXXABI 1.3.15. Version-needs records, rather than provider definitions,
determine these maxima.

## CI environment and documentation boundary

The same-directory `vst3-diagnostics-Linux-X64.zip` contains
`ci-evidence/metadata-after.json` and `configure.log`. They record Linux x86_64,
`ImageOS=ubuntu26`, image `20261122.9.1`, kernel `7.0.0-1020-azure`, glibc 2.43,
GNU C/C++ 15.2.0, CMake 4.5.1, Unix Makefiles, and Release flags
`-O3 -DNDEBUG`. Every module's `.comment` independently contains
`GCC: (Ubuntu 15.2.0-16ubuntu1) 15.2.0`. The image identifier is reported
verbatim; no unrecorded distribution release is inferred.

[Agent 018](018-linux-runtime-audit.md) inspected different module hashes on a
Debian 13 host. These CI modules share its 18 direct dependencies, version
maxima, and absent runtime search paths. Its dependency-resolution results do
not transfer to these bytes.

The current [PREALPHA Linux note](../../PREALPHA.md#2-install-and-scan) correctly
limits its claims to agent 018's local binaries. **No numeric correction is
required.** To describe this CI package, add a separate citation to this report
and its revision/run identity. Keep the existing minimum-distribution and
Wayland qualifications: imported versions are necessary conditions, not proof
of complete dependency resolution, another distribution's support, or named-DAW
operation. Only this report and ignored inspection files were written; product,
Git and canonical task state were untouched.
