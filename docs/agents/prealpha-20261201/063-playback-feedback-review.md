# Agent 063 — Playback feedback form review

Date: 2026-12-01. Scope: independent repository review of
`.github/ISSUE_TEMPLATE/prealpha-playback.yml`; no issue submission or product edits.
Reviewed form SHA-256:
`4e5860bc66f34c89350fe0913685cf33fcbafd57f5972333ca496eecba40be90`.

## Result

**Accept within this static-review scope.** No blocking form defect or misleading
instrument identity was found. This is not a GitHub-rendering or DAW observation.

- A focused inline Python/PyYAML check parsed the YAML with duplicate-key rejection:
  11 body elements, 10 unique input IDs, eight required answers and two optional
  answers. Field types, labels, boolean validations and dropdown options are
  structurally consistent. Required answers cover build, platform, host, variant,
  audio setup, input source, expected/actual behavior and reproduction steps.
- The build prompt correctly names `source.revision` and `source.dirty`, which
  `tools/package_prealpha.py` places inside `MANIFEST.json`. Archive name, CI
  run/artifact link, local changes and optional archive SHA-256 provide useful
  provenance. The packer's source metadata describes the packaging checkout;
  retaining the requested CI/build evidence remains necessary to establish which
  source produced a binary.
- Full OS version, CPU architecture, host architecture and translation/bridging,
  driver/backend, sample rate, block size and mono/stereo cover the distinctions in
  `docs/PREALPHA.md`. MIDI channel/pitch and pedal/automation prompts distinguish
  input delivery from synthesis; editor keys are explicitly included. “Unknown”
  and “not applicable” allow scan failures to be reported without invented audio
  observations. Logs and prior-build comparisons are appropriately optional.
- Dropdown identities match `plugins/vst3/plugin_ids.hpp`: Prototype, Filtered
  and Quadrature. “(Direct)” clarifies the Prototype's preset folder without
  inventing a fourth instrument. The form contains no URLs or Markdown links, so
  there are no broken or wrong-repository links in the reviewed file.

## Optional improvements

For saved-project failures, explicitly request the producing build and exact
preset filename or project history. Current streams accept model-specific
16/20/40-byte v1/v2/v3 states; cross-variant rejection and older-reader limits can
explain a recall failure. The broad recall-actions prompt permits this information
but does not specifically solicit it. Wire version should remain optional.

Offer the bundled `demos/prealpha-demo.mid` with the matching Warm Comp preset as
an optional shared reproduction, recording host tempo and whether CC64 survives
import. Its documented channel-1, eight-bar phrase provides a useful comparison;
the form should not require playback or imply that DAW import was already verified.

Verification used read-only `rg`, `cat`, `sed` and the focused YAML check against
the guide, packer, plug-in identities/state declarations and demo documentation.
No suites, native hosts, network link checks, Git writes or canonical-state writes
were performed. Only this report was added. Next step: integrator may accept the
form as-is or adopt the two optional prompt refinements.
