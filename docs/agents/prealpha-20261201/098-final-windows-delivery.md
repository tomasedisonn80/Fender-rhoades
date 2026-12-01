# Agent 098 — Final Windows native delivery

## Decision and source

**Accept this Windows x86_64 development package and its recorded native
verification.** [Job 142962696959](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/job/142962696959),
run `46736783778`, attempt 1, completed successfully at source
`25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`. This is a bounded HOST-005 review,
not acceptance of the entire cross-platform workflow or a public release.

The [artifact mapping](../../validation/prealpha-20261201/ci-25f0f8a/windows-native/artifact-mapping.json)
records install artifact **15537026353** and diagnostics **15537380263**. Both
downloaded ZIPs match their API sizes and SHA-256 digests and pass CRC checks.
Before/after project, baseline and SDK inventories are clean and identical;
the after record correctly hashes its before record. All **1,940 project files**
independently match the exact commit's Git objects, modes, sizes and content
hashes. All six SDK revisions match the frozen pins. Source-inventory SHA-256:
`34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`.

Eight command/log records rehash correctly and return zero. The retained
toolchain comparison confirms identical baseline/candidate compilers and
generators: MSVC **19.52.37029.0**, Visual Studio 18 2026 x64/Release,
CMake/CTest **4.5.0**, Windows image `20261123.321.1`, Python **3.11.9**.

## Native gate and repaired smoke host

The selected VST3 suite passed **313/313 distinct CTests**, with zero failures,
errors, disabled cases or CTest skips. This is separate from Foundation core
testing. Three SDK validators report **47 passes each**; all three module-info
validators passed. Eighteen passing Expression cases explicitly report that
host-arithmetic injection is unavailable; this limitation is not hidden by the
zero CTest-skip count.

The attached-window case passed in **5.07989 seconds**, reporting **873 checks,
12 attachments, 12 removals and 135 HWND-less timer messages**. Direct, Filtered
and Quadrature each pass attachment, resizing, focus, removal and reopening.
Their observed default-context DPI is 96. The full output records **11 ordinary
20 ms observation deadlines with queued messages** and continued assertions.
No strict teardown, `WM_QUIT` or wait-error failure appears.

JUnit truncates this case's output at 1,024 bytes. The complete counts and variant
outcomes above come from the retained `LastTest.log`; its prefix agrees with
JUnit. The initial inspector rejected the truncated text, then was corrected
to use that complete record. No artifact or product test was changed or rerun.
The prior generic resize-pump failure in [091](091-windows-native-delivery.md)
remains preserved; this pass does not retrospectively prove its precise cause.

Starter loading passes **18 files, 36 format cases, 324 rejections, 2,520 callbacks
and 608,256 compared samples**. Legacy evidence covers **72 fixtures, 216 captures,
144 exact baseline/current pairs, 36 dense partition groups and 608,256 paired
stereo frames**. All **649 raw-manifest files** rehash correctly, and every one
of the 144 paired trace byte streams was independently compared for equality.

## Install archive

The [install artifact](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/artifacts/15537026353)
contains the TAR.GZ, external manifest and checksum. The inner archive is
**9,857,673 bytes**, SHA-256
`313bfbe32ab7c7f2c50b74e7bcc21f16a9436c76e99ede6fe8f51b8c9e3945e7`.
Its **79 members** comprise **78 verified payload entries** plus the embedded
manifest. Every path, type, mode, size and payload hash matches; internal and
external manifests are identical. No traversal, duplicate/case-colliding path,
link, special file or PAX override was accepted.

All three complete bundles contain x64 PE32+ DLL modules, Windows decorations,
photo/UI resources, metadata, notices and five license texts. Module bytes match
both current-module diagnostics and legacy-recorder inventories. Frozen class
identities, resource and license hashes, all 44 source build-input records,
18 independently decoded presets, demo bytes and packaged guides are verified.
The archive includes the corrected first-play instructions and original MIDI
demo; it does not substitute the older incomplete package.

## Retention and limits

The [inspection JSON](../../validation/prealpha-20261201/ci-25f0f8a/windows-native/inspection-result.json)
and [inspection script](../../validation/prealpha-20261201/ci-25f0f8a/windows-native/inspect_windows_delivery.py)
retain reproducible checks and detailed results. The
[raw archive](../../validation/prealpha-20261201/ci-25f0f8a/windows-native/windows-diagnostics-full-25f0f8a.tar.xz)
preserves **996 diagnostic/log payloads, 21,289,393 bytes**, plus its retention
manifest. Every payload was reread against its original bytes. Compressed size:
**1,008,224 bytes**; SHA-256
`61e9927d1810ee7c88cb219e8064e586c59dcef238490d07061d26f112abc892`.
Original ZIP container metadata is described, not reconstructed. No signed
download URL was saved.

This worker inspected retained execution and package bytes; it did not execute
modules, install a bundle, rerun CTest or change production, Git or canonical
state. Native photograph pixels, gestures, non-unit DPI, fresh-machine deployment,
minimum Windows versions, named DAWs, listening, audio-device deadlines, signing
and physical fidelity remain outside this observation.
