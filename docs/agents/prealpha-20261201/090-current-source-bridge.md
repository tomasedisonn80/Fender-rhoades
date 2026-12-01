# Agent 090 — Current source bridge

## Decision and frozen scope

**Pass for the inspected source bridge; this is not a new native execution or
whole-task acceptance.** Compared starting revision
`fe5d935521368567e3bb26ca786da43c9da12245`, the clean Linux delivery revision
`8ca56c496dbad166de5d988557baaf81004caf99`, repaired revision
`3c7613540a67f7b569b5331179dd533a8e332d9d`, and current working product inputs.

The [machine-readable bridge](../../validation/prealpha-20261201/current-source-bridge.json)
freezes the complete HOST-005 definition, dependencies, required evidence and
target. Definition SHA-256 is
`a46125f37600ff56ec023905a4291c60cff161ac86b50525476ae40df12d2841`.
Relevant clauses are C02's preservation of identities, parameter positions,
default audio and RHST compatibility, and C04's source applicability. Actual
preset loading and native execution remain separately evidenced by their runs.

## Independent observations

| Inspected group | Prior Linux revision to repaired revision |
| --- | --- |
| Production, offline applications and assets | All **48 files** unchanged in Git identity, mode and bytes. |
| Presets, MIDI demo and their guides | All **22 files** unchanged, including eighteen preset containers. |
| Packager's declared build-input inventory | **43 of 44** unchanged; only root CMake differs. |
| Build helper's full source/test/tool/input scope | **281 of 283** unchanged; root CMake and Windows window-test source differ. |
| Three native CI workflows | Foundation and VST3 workflows unchanged; Intel workflow changes one display label. |

There are exactly ten changed paths across those two commits. The root CMake
change enables Objective-C++ under both Apple and VST3 guards before entering the
SDK integration. The Windows test-host change renames a parameter and its two
uses, without changing its types, logic or assertions. The Intel workflow changes
only its configure-step name. The remaining seven additions are three immutable
reviews, three original failure logs and their text-conversion attributes.
Complete per-path identities and the three implementation diffs are retained.

Against the starting revision, **46 of 47 existing production/asset files** are
identical. The remaining existing file, `factory.cpp`, differs by exactly one
website URL replacement; direct replacement reproduces its current bytes. The
added `Info.plist.in` supplies macOS bundle metadata. It can affect discovery and
therefore requires native evaluation, but it does not alter synthesis or state.
The JSON also enumerates every added or changed helper/build input since start.

The identity header, controller registration, processor, state stream and all
state-codec headers are unchanged from start. This preserves the inspected six
class IDs, three model identities, 24 parameter positions/defaults and state
implementation. Independent container decoding also confirms each current Init
preset has the exact sixteen-byte RHST v1 component for its matching model.

## Method and limits

Read the operating/acceptance contracts and project essentials. Project
`validate`, `sync --check`, and `next --json` returned zero. Read Git trees and
blob bytes directly, independently recomputing each blob's Git SHA-1 and content
SHA-256. Two working-file reads and directory enumeration checked all **289**
selected paths, including untracked-input detection: every byte and executable
mode matches repaired revision, with no missing or extra selected input.
Other documentary work makes the whole checkout dirty; no clean-tree claim is made.

Bridge JSON SHA-256:
`32b6a5665c66e98d4a8ed89a0bc6d938d18e9416085c629e7b69c9304235200c`.
This is a time-bound observation. External SDK contents and later changes require
their own binding. Source equality establishes neither successful compilation
nor unchanged binaries across toolchains. No builds, product tests, module loads,
Git mutations or canonical-state changes occurred. Only this report and its JSON
were written. Native platform, DAW, listening, timing and fidelity conclusions
must use their separately retained observations.
