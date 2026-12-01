# Final Foundation evidence — 25f0f8a

The integrator inspected five completed Linux/Windows jobs from [Foundation run
46736783761](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783761),
all at `25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`. This report describes
recorded CI executions; the inspection did not rerun product tests.

| Job | Observed result | Explicit qualification |
| --- | --- | --- |
| Linux core, 142962696335 | 207/207 CTests passed; zero CTest skips | One internal comma-decimal-locale subcheck skipped. |
| Linux ASan/UBSan, 142962696651 | 207/207 CTests passed; zero CTest skips | Same internal locale skip; no sanitizer error diagnostic appears in retained output. |
| Windows core, 142962696351 | 204/204 CTests passed; zero CTest skips | The read-only-directory rejection subcheck skipped because the runner account could write there. |
| Linux contracts, 142962696402 | 1,065 Python tests: 1,014 successful, 51 skipped; no failures/errors | Optional NumPy/SciPy and Pillow checks remain skipped. |
| Windows contracts, 142962695765 | 1,065 Python tests: 993 successful, 72 skipped; no failures/errors | Optional dependencies and platform/filesystem capability skips remain explicit. |

The Windows intentionally undecodable-worker test logs a reader-thread
`UnicodeDecodeError`, then reports `ok`. The complete case and traceback are
retained. Initial inspection assumed one-line unittest outcomes; segmentation by
actual test boundaries correctly accounts for this interleaved output. A second
inspection assertion initially compared absolute checkout roots across operating
systems. The final inspection compares every other source field and records the
distinct roots. Neither correction changes any original artifact or test result.

All five artifact ZIPs match their API sizes and SHA-256 digests. Each before/after
snapshot is valid, clean and unchanged, and each command log matches its recorded
byte count/hash with command and wrapper return codes zero. All **1,940 source
files** match the exact committed Git objects, modes, sizes and SHA-256 hashes.
The source inventories agree across all five jobs; their common inventory hash is
`34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`.
Only platform checkout-root strings differ.

[inspection-result.json](inspection-result.json) records the complete results,
commands, environments, case skips and source checks. [observed.json](observed.json)
retains the public job/artifact mapping. The [inspection script](inspect_foundation.py)
is create-only and reads Git objects and previously downloaded ZIPs; it does not
execute archived build or test commands.

[foundation-diagnostics-full.tar.xz](foundation-diagnostics-full.tar.xz) preserves
all **765 decoded diagnostic payloads**, totaling **8,990,449 bytes**, plus
`RETENTION.json`. Every payload was reread and byte-compared with the original ZIP.
The archive is **295,512 bytes**, SHA-256
`673da5bb75f79ef00b9ef0951743dd4d32053dd37816a77e0b5311bfcc96e7f8`.
Original ZIP container metadata is not reconstructed; its API hashes remain in the
mapping. No signed download URLs are retained.

These results qualify these Foundation jobs only. Loaded VST3, native editor and
package results are separate. Current ARM macOS jobs were queued at observation;
this is not an all-platform workflow-green statement, a DAW/listening result,
measured device deadline, physical calibration or public-release approval.
