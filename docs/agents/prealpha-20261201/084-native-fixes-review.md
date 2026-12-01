# Agent 084 — Independent native build repair review

## Scope and decision

Reviewed the uncommitted repairs against baseline
`8ca56c496dbad166de5d988557baaf81004caf99` under HOST-005. **Pass for source
integration; native execution remains pending.** This review does not complete
the task or establish a platform pass. Read the operating and acceptance
contracts, README, roadmap, canonical state and reports 081/082.

## Independent observations

Fetched actual job logs through the GitHub connector. [Windows job
142932500615](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46728350588/job/142932500615)
reports C2220 and C4458 at the smoke host's line 190, explicitly naming inherited
`Steinberg::IPlugFrame::iid`. [Intel macOS job
142932501901](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46728350976/job/142932501901)
reports five missing `CMAKE_OBJCXX_COMPILE_OBJECT` errors during current-source
generation. Neither diagnostic establishes a runtime test failure.

The Windows edit renames the `queryInterface` parameter and its two uses to
`requested_iid`. A Python comparison confirmed exactly three occurrences and
that reversing them restores the baseline bytes. Parameter types, calling
convention, interface comparisons, reference counting, assertions and native
window operations are unchanged. Parameter names do not form part of the C++
function type. The target still invokes `rhodes_target_options`, retaining
`/W4 /permissive- /fp:precise` and default `/WX`.

The root project enables CXX, then includes `cmake/Vst3.cmake` in its own scope.
That integration adds the SDK subdirectory before creating root-level targets,
including loader support using `module_mac.mm`. Enabling OBJCXX before that
include supplies language initialization at their shared ancestor. Both APPLE
and RHODES_BUILD_VST3 guards remain necessary and present; core-only and
non-Apple configurations acquire no new language requirement. The addition
does not suppress diagnostics or change policy, ARC flags, frameworks, SDK pins,
deployment settings, public identities or production source. A reversal check
confirmed it is exactly the five-line addition shown in report 082.

The Intel workflow changes only the configure step's descriptive name. Reversal
restores its complete baseline bytes; the existing path trigger therefore sees
the workflow edit without changing commands, test selection, failure handling
or artifact gates. `cmake/Vst3.cmake` and the original Foundation/VST3 workflows
also match the baseline exactly.

## Source binding and checks

| Reviewed file | SHA-256 |
| --- | --- |
| `CMakeLists.txt` | `fa7d237fe3ec44a85b89c4b34451396adb1089488e65c42c783d02ea2cc3127a` |
| Windows smoke-host test | `3bcbcc8e0c9a29e558a64a7f4f02d57cdf70b26cd8bfff2b1f4ce2d3c1ac0ca1` |
| Intel workflow | `c484f94ee93f331477856b28b2774bfb9f32305d74a3dc3d3aaa89590f29d38e` |

`project.py validate`, `sync --check`, and `next --json` returned zero; validation
reported 18 tasks, 35 evidence records and unvalidated fidelity. The scoped
`git diff --check` passed. No compilation, CTest, binary comparison or DAW
operation was run. Only this report was written by this reviewer.

## Required follow-up

Run native Windows and Intel macOS CI with these exact repairs, retaining the
original failures and evaluating subsequent stages independently. The separate
Windows core C1001 compiler crash is not repaired by these changes. These source
checks provide no signing, minimum-OS, display-scaling, device-timing, listening
or physical-fidelity evidence.
