# Agent 081 — Windows smoke-host identifier repair

## Assignment and source

Agent `/root/a081_windows_shadow_fix` investigated the Windows editor smoke-host
compile failure and prepared a minimal correction within HOST-005. The reviewed
source is commit `8ca56c496dbad166de5d988557baaf81004caf99`,
`tests/cpp/vst3_windows_photo_window_test.cpp`, Git blob
`8216c06ab321f8bc8f46d8823967799654bae4f4`. The operating contract, completion
review contract, README, roadmap, generated project state and canonical HOST-005
definition were read through the GitHub connector.

## Observed failure

The actual log for [Windows VST3 job 142932500615](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46728350588/job/142932500615)
reports C2220 at source line 190 because warning C4458 is treated as an error.
The warning specifically identifies the parameter `iid` as hiding
`Steinberg::IPlugFrame::iid`. This is a test-host compilation failure; the log
does not establish that the attached native editor test executed or failed at
runtime.

`HostFrame` inherits `sdk::IPlugFrame`. Its `queryInterface` implementation uses
a parameter named `iid` and compares that parameter with the explicitly qualified
IPlugFrame and FUnknown interface identifiers. The inherited static member name
therefore explains the diagnostic without requiring a compiler flag change.

## Prepared correction

Rename the parameter to `requested_iid` and rename its two uses as the first
argument to `sdk::FUnknownPrivate::iidEqual`. Preserve the qualified interface
identifiers, signature types, calling convention, ownership operations and return
values. This changes exactly three identifier tokens. It does not change the
production plug-ins, DSP, public class identities, test assertions, warning policy
or native lifecycle coverage.

A JavaScript content check against the connector-fetched source established that
each expected replacement appears exactly once, the replacement identifier occurs
three times, and reversing those replacements reproduces the original file
exactly. The source retains its 437 split-line entries.

## Execution and handoff

The normal executor call failed before starting a process. A subsequent TTY Bash
call started in `/home/agent`; explicitly changing to the assigned checkout
reported that the directory did not exist. Consequently this worker made no
filesystem changes and did not run project CLI checks, compilation or CTest.
The exact patch and this report were returned to the integrator for application
and persistence. No Git publication or canonical state mutation was attempted.

The next required observation is a native Windows build with warnings still
treated as errors, followed by the existing loaded-module/editor gate. A source
rename alone is not a Windows pass. Preserve the original failing log and record
the new source revision and result separately. Native DAW operation, display
scaling, photograph-pixel equivalence and audio-device timing remain outside this
repair's evidence.
