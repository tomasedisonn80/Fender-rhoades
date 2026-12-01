# Agent 078 — Windows core compiler failure

## Finding

At `8ca56c496dbad166de5d988557baaf81004caf99`, Foundation CI run
`46728350584`, job `142932500957`, failed during compilation, before CTest.
No relevant checked-in source or build-option change was identified against
the passing `36512d6e846c679173dc825648ae6a5ab729acb2` Windows artifact.
This remains an unresolved compiler failure; neither a reproducible source
regression nor a harmless transient has been established.

## Exact failure boundary

The [retained job log](../../validation/prealpha-20261201/ci-8ca56c4/windows-core-first-attempt.log)
records `photo_key_highlight_test.cpp` followed at 19:37:43 UTC by:

```text
predefined C++ types (compiler internal)(426,1): fatal error C1001: Internal compiler error.
[...\build\rhodes_photo_key_highlight_tests.vcxproj]
(compiler file 'msc1.cpp', line 1678)
```

The compiler executable is under `MSVC/14.52.37025/bin/HostX64/x64/CL.exe`;
CMake identifies it as **MSVC 19.52.37029.0**. The build exits 1 at 19:38:12 UTC.
The diagnostic supplies a compiler-internal pseudo-file, **not a project source
line**. It is not a failing geometry assertion or runtime test.

The translation unit includes only two project headers:
`plugins/vst3/photo_key_highlight.hpp` and `photo_geometry.hpp`. The former builds
the 73-key table with `make_key_highlights()` at line 346 and checks bounded
contours at lines 349–355; the test adds static assertions at lines 19–25.
These are relevant investigation boundaries, not proven crash locations.

## Comparison with retained passing evidence

Reviewed the [Windows Foundation archive](../../validation/prealpha-20261201/ci-36512d6/foundation-cpp-Windows-X64.zip)
in place: its clean before/after manifests, configuration, build commands/log,
CMake cache and CTest output. Git object IDs match the failing commit exactly:

| Input | Identical Git object |
| --- | --- |
| `CMakeLists.txt` | `da10dafff23c26f5d3d2acead74e3ada87dfc379` |
| Highlight test | `c17d32c46e0c5c9936a48494f5eee98b2410212a` |
| Highlight header | `d2c77f17aea35a14c44732923a739e53990c890a` |
| Geometry header | `5cfcbc031a1dad70a4f018c5fc6668eed9a0ed51` |

Both runs report Windows image `20261123.321.1`, Visual Studio 18 2026,
the same compiler version/path and MSBuild `18.12.3-1.26559.12+8df097b6f`.
Configure/build commands are identical, including Release and `--parallel 2`.
The prior run built this executable and passed **204/204 tests**, including all
five highlight cases.

Crucially, **both commits already specify `/constexpr:steps1000000`** for this
target. They also retain C++20, `/W4 /permissive- /fp:precise /WX`; prior Release
cache flags are `/O2 /Ob2 /DNDEBUG`. The new workflow lines affect the Python
contract job; the C++ job is unchanged. Changed VST3 CMake code is outside this
core-only build. The diagnostics wrapper is unchanged. No actual failing-run
`cl.exe` command line or preprocessed translation unit is retained in this log.

## Next action and limits

Retry the unchanged Windows job once after its parent workflow becomes terminal,
preserving this failure and the retry evidence separately. Retain failure artifact
`15532161803` for cache/metadata comparison. If it repeats, capture the full compiler
command/version and a preprocessed reproducer. Microsoft identifies `msc1.cpp`
as a probable parser failure and requests a preprocessed reproducer for that
class of crash ([C1001](https://learn.microsoft.com/en-us/cpp/error-messages/compiler-errors-1/fatal-error-c1001),
[reporting guidance](https://learn.microsoft.com/en-us/cpp/overview/how-to-report-a-problem-with-the-visual-cpp-toolset)).
The observed message does not diagnose constexpr-step exhaustion; increasing its
existing budget or changing optimization is unsupported by this evidence.

Source/log/archive review only: no local Windows build, retry, source/flag changes,
test skips, Git mutation or canonical-state mutation was performed.
