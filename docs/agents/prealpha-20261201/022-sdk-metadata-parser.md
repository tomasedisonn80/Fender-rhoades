# Agent 022 — SDK module metadata compatibility

## Scope and outcome

Actual worker 022 fixed the reproduced metadata-parser blocker reported by
[agent 018](018-linux-runtime-audit.md) and the integrator's
`build/prealpha-vst3/prealpha-runs/20261201T180957040738Z-453fc900/06-package.log`.
The pinned SDK writes trailing commas in both objects and arrays; the ordinary
JSON decoder rejected its first nested object at line 12, column 5.

**The focused packaging suite passes 34 tests. All three actual Linux bundles
now pass the packager's read-only bundle validation with their original metadata
bytes unchanged.** This worker did not package the actual build or run native
plug-ins. Synthetic temporary archives were created only by the focused tests.

The worker read AGENTS.md, README.md, PROJECT_STATE.md, ROADMAP.md, canonical
state and the relevant packaging implementation and prior audit. The assignment
was a bounded contribution under the integrator's existing HOST-005 claim.
No repository Git operation, task-state mutation, dependency addition, native
build, preset change or nested-agent assignment was performed.

## Change and parser boundary

Only these implementation/test paths were edited:

- `tools/package_prealpha.py`
- `tests/python/test_package_prealpha.py`

`module_metadata_json` creates an in-memory parsing copy of the original bytes.
It tracks double-quoted strings and escape parity and blanks a comma only when
the following non-whitespace byte is `}` or `]`. A preceding opening delimiter,
colon or comma prevents this normalization, so leading commas, repeated commas
and missing values remain invalid. Only JSON whitespace is skipped. The final
strict decoder validates the complete remaining grammar. Blanking preserves
diagnostic byte offsets; resource files and archive payload bytes are untouched.

The existing `strict_json` function retains strict syntax and duplicate-key and
nonfinite-constant rejection. Its numeric conversion now also rejects overflow
such as `1e999`, which Python's default float conversion otherwise makes
infinite. Only the module metadata path uses the compatibility pass. There is no
comment support, single-quote support, general JSON5 parser or new dependency.

Tests use the exact direct-model SDK formatting captured from the actual file,
including nested `Factory Info.Flags`, `Sub Categories`, empty `Snapshots` and
the enclosing class array. Additional cases cover all JSON value types, CRLF
and tab whitespace, punctuation inside keys and values, escaped quotes,
backslash parity, Unicode, duplicate/escaped-equivalent keys, NaN/infinities,
numeric overflow, comments, single quotes, unquoted keys, leading/doubled commas,
missing values, invalid numbers, invalid escapes and mismatched delimiters.

Existing wrong, swapped and duplicate class-ID cases now run with both ordinary
JSON and SDK-formatted metadata. Wrong class names and duplicate keys remain
rejected through the full package entry point. A synthetic archive regression
checks all three original metadata byte sequences, their unchanged input files,
archive contents, manifest lengths and SHA-256 values.

## Executed verification

On 2026-12-01, from the repository root:

```sh
python3 tools/project.py validate
python3 tools/project.py sync --check
python3 tools/project.py next --json
python3 -B -m unittest discover -s tests/python -p 'test_package_prealpha.py' -v
```

The state check reported 18 valid tasks, 35 evidence records and unvalidated
fidelity; generated state was current. The focused unit run completed **34/34
tests, zero failures or skips, in 2.252 seconds**. Its packaging modules are
deliberately synthetic and non-loadable; native platform claims do not follow
from those tests.

A separate `python3 -B` inspection imported the packager and test fixture,
read each actual file under
`build/prealpha-vst3/VST3/Release/<bundle>.vst3/Contents/Resources/moduleinfo.json`,
and performed the following checks for every variant:

```python
raw = path.read_bytes()
# strict_json(raw) still raises JSONDecodeError at the SDK trailing comma.
metadata = packager.module_metadata_json(raw)
assert metadata["Name"] == stem
assert {entry["Name"] for entry in metadata["Classes"]} == set(names)
for entry in metadata["Classes"]:
    assert entry["CID"] == packager.CLASS_IDS[entry["Name"]]
module = packager.validate_bundle(bundle, root, "Linux", "x86_64", names)
assert path.read_bytes() == raw
# For the Direct variant, also checked fixtures.SDK_MODULEINFO == raw.
```

All three passed. Their returned executable paths were
`Contents/x86_64-linux/RhodesResearch.so`,
`Contents/x86_64-linux/RhodesResearchFiltered.so` and
`Contents/x86_64-linux/RhodesResearchQuadrature.so` respectively. The ordinary
strict decoder continued to fail at line 12, column 5, character offsets
306/314/316 respectively, demonstrating that the general parser was not made
permissive.

| Bundle | Metadata bytes | Original and final metadata SHA-256 |
| --- | ---: | --- |
| RhodesResearch | 1,070 | `cdcbf8bafb26ce344a92a78c505ab5bf98dee635b728eb02f2d33d1ea0ec8b3e` |
| RhodesResearchFiltered | 1,077 | `2e801cb6d5912d633b8c443aae9e842247b53c664a2a36f744c65c17522e497e` |
| RhodesResearchQuadrature | 1,083 | `f00b3c7c054130506e322627d5156832b22f4e6adce0d2aec34bdf5d8d4c5547` |

| Verified class name | Actual CID |
| --- | --- |
| Rhodes Research Prototype | `BDDA70F46F9244C1A5639EE371A0B804` |
| Rhodes Research Controller | `EA801E8B97864ED9B3A0E6572D81CE61` |
| Rhodes Research Filtered | `4C0E773A24FC4BE9B804BC71B8B98B33` |
| Rhodes Filtered Controller | `0569EDDBD21D4568A9ED52C3D8545B6D` |
| Rhodes Research Quadrature | `D73B886A72E04FC892435F1DC5F0B6A9` |
| Rhodes Quadrature Controller | `A45F23E1B68A4D79AF31472C8E909D52` |

The tested implementation SHA-256 is
`78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05`;
the tested Python regression file SHA-256 is
`726b5488fcb97cafb419d4695ee8d192205d5f72ace079f2cfee53ab434b2654`.

## Handoff and limits

The integrator can rerun actual packaging after worker 021's starter-bank
regeneration is complete, then retain the full archive and its verification
result. The current result resolves the reproduced SDK metadata incompatibility;
it does not independently establish binary/source correspondence, native DAW
operation, another platform, listening results, deployment compatibility or
release authorization. Prior audit failures remain immutable historical records.
