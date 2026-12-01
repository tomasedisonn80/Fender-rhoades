# Agent 024 — Independent metadata parser review

## Outcome and scope

**No blocking defect found in the reviewed metadata-parser repair.** The
compatibility pass accepts trailing commas after nonempty object/array values
while retaining the strict decoder's remaining syntax, duplicate-key and finite
number checks. All six processor/controller identities remain gated by their
exact name/ID pairing.

Actual worker 024 read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, canonical state, the relevant implementation/tests,
`plugins/vst3/plugin_ids.hpp`, and workers 021/022's reports. This was a bounded
review under the integrator's existing HOST-005 claim. No production source,
regression-test file, preset, native bundle, Git state or canonical task state was
changed. No nested workers were launched.

The existing **34-test pass belongs to
[worker 022's recorded run](022-sdk-metadata-parser.md)**. Worker 024 inspected
that coverage and did not rerun the suite, build helper, packaging, archive
verification or native plug-ins while the integrator performed its own work.

## Review findings

| Boundary | Independent source and test review |
| --- | --- |
| Intended compatibility | `module_metadata_json` blanks only an unquoted comma whose next byte after optional JSON whitespace is `}` or `]`. The decoder validates the complete resulting grammar. No comments, unquoted keys, single quotes or other JSON5 extensions are introduced. |
| Leading/repeated commas and missing values | The previous significant **original** byte must not be `{`, `[`, `,` or `:`. Retaining an already blanked comma as the previous byte prevents a later comma from being normalized away. Invalid delimiters and incomplete tokens remain for the strict decoder to reject. Existing tests exercise these cases. |
| Quoted punctuation and escapes | The scanner skips all bytes while inside a string. Its escape flag consumes one byte after each unescaped backslash, preserving odd/even backslash parity and preventing an escaped quote from closing the string. Existing tests cover commas, braces/brackets, quoted punctuation, escaped quotes/backslashes, keys and values. |
| Whitespace | Only ASCII space, tab, CR and LF are skipped. Non-JSON whitespace remains visible to the strict decoder, whether it occurs before or after a comma. The bounded independent check below covers the missing explicit regression dimension. |
| Duplicate keys | `strict_json` uses an object-pairs hook after JSON string decoding. Nested duplicates and escaped-equivalent names such as `Name` and `\u004eame` therefore fail, including with SDK-style trailing commas. Existing tests cover both direct parsing and package entry. |
| Numeric boundaries | Nonfinite literal constants raise `PackageError`; floating-point conversion separately checks `math.isfinite`, rejecting positive and negative exponent overflow. Integer tokens retain the standard decoder's integer handling. Existing tests cover NaN, both infinities, both overflow signs and malformed number syntax. These checks apply to `strict_json` itself, not only the compatibility wrapper. |
| Exact identities | `validate_bundle` requires a two-element class list with the expected two names, 32 hexadecimal CID characters, and each normalized CID equal to the frozen value for its own name. Comparison against `plugin_ids.hpp` confirms all six constants. Lowercase hexadecimal and class ordering are intentionally tolerated; swapped, wrong and duplicated IDs are covered in ordinary and SDK-formatted metadata. |
| Original bytes | Normalization operates on a new bytearray. The package payload path continues to read the original resource file. Existing archive tests compare input bytes, archived bytes, manifest sizes and hashes for all three variants. No package-byte preservation experiment was rerun by this worker. |

## Additional bounded verification

The inspected regression suite contains Unicode string cases but no explicit
non-JSON-whitespace rejection cases. To resolve this concrete coverage gap,
worker 024 executed a fixed scratch-only probe:

```sh
python3 -B build/prealpha-review024/whitespace_probe.py
```

Observed result on Python **3.12.14**, exit code **0**:

```text
PASS: 78 outside-string inputs rejected; 13 quoted values preserved (Python 3.12.14).
```

The 13 code points were U+000B, U+000C, U+0085, U+00A0, U+1680, U+2000,
U+2007, U+2028, U+2029, U+202F, U+205F, U+3000 and interior U+FEFF. For each,
six inputs placed the character before/after a trailing comma or before a
leading comma in an array or object. Every input raised `JSONDecodeError`.
One additional SDK-style object per code point placed that character and comma
punctuation inside a quoted string; all decoded values matched exactly. This
was a fixed **91-case** boundary probe, not a fuzz campaign.

The reproducible scratch script and detailed result are retained at
`build/prealpha-review024/whitespace_probe.py` and
`build/prealpha-review024/whitespace_results.json`. They do not invoke the unit
suite, modify production inputs or produce packages.

## Source binding and handoff

| Reviewed path | SHA-256 |
| --- | --- |
| `tools/package_prealpha.py` | `78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05` |
| `tests/python/test_package_prealpha.py` | `726b5488fcb97cafb419d4695ee8d192205d5f72ace079f2cfee53ab434b2654` |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |

The implementation and regression-test hashes match worker 022's report. The
integrator can proceed with its source-bound build/package verification. The
whitespace cases are suitable future regression additions, but this review
found no implementation change required for that boundary. Native loading,
binary/source correspondence, DAW behavior, platform support and fidelity
claims remain outside this parser review.
