# lake-zonemap

**Lake Kernel MOD-02: zone maps and manifest pruning.** `lake-zonemap` stores the min, max and null statistics of one column of one unit in 48 bytes, and decides from those bytes whether the unit can contain a match.

Status: specification version 1.0 (5 December 2026). Nothing is implemented yet; this repository is where the module gets built.

## Start here

Read these in order. Together they are everything needed to build this module without the other teams.

| Step | Document | What it gives you |
| --- | --- | --- |
| 1 | [spec/PROJECT.md](spec/PROJECT.md) | What the lake kernel is for and how the 13 modules fit together |
| 2 | [spec/COMMON-CONTRACT.md](spec/COMMON-CONTRACT.md) | Rules every module obeys: system requirements, shared definitions, registries, CI gates. Binding |
| 3 | [spec/MODULE-SPEC.md](spec/MODULE-SPEC.md) | This module's wire layout, Python API, requirements and golden vectors. Binding |
| 4 | Reference model (below) | Executable Python version of the rules, to seed your tests |

## What to build

- One C11 library exposed to CPython 3.13 or later as one extension module. Suggested names: distribution `lake-zonemap`, import package `lake_zonemap`.
- The public API exactly as listed under "Python API" in the module specification.
- No file, socket or HTTP access, no threads, and no import or link of any other `lake-*` module (REQ-SYS-001, REQ-SYS-012). Shared algorithms are vendored and pinned by the vectors in the Common contract, section 3.
- Identical bytes on x86_64 and aarch64, and identical behaviour on default and free-threaded CPython builds (REQ-SYS-009, REQ-SYS-010).

## Where it fits

Tier 1, the minimum write and read path. Write path, step 4 (Summarise), and read path, step 1 (Prune).

- Statistics follow the logical-type mapping in the Common contract, so they stay valid when `lake-schema` widens a column.
- Entry tables travel in `lake-frame` frames of payload type ZONEMAP (`0x03`).

## Definition of done

The module is done when it passes the five CI gates in the Common contract, section 6:

1. **Golden vectors:** output matches the frozen hex fixtures byte for byte on x86_64 and aarch64.
2. **Differential property tests:** at least 10,000 randomised inputs agree with a pure-Python reference model.
3. **Fuzzing under sanitisers:** every decode or deserialise entry point, under ASAN and UBSAN, with no leak, out-of-bounds access or undefined behaviour.
4. **Concurrency stress:** sixteen threads for 10 seconds, on the default and the free-threaded build.
5. **Integration scenarios:** every cross-module scenario that names this module.

Scenarios that name this module (Common contract, section 7):

- **I-3** Prune: zone maps built from the same chunks, random predicates.
- **I-5** Evolve: widen INT32 to INT64 and add a column, then query old objects.

## Open decisions

These design choices are written into the specification but still await the owner's confirmation. Build to the specification as written, and do not freeze fixtures that depend on one of them until it is closed.

| ID | Choice in the specification | Alternative under consideration |
| --- | --- | --- |
| D3 | DECIMAL precision is capped at 18 and schemas are flat. | 128-bit decimals and nested types, which need new codec and zone-map types. |
| D4 | Logical types include UINT32, UINT64, DATE and TIMESTAMP_MICROS; UINT32 widens to UINT64; columns can be dropped. | A smaller type set, or no drop. |
| D10 | BYTES16 zone maps never return ALL_MATCH for EQ or SKIP for NEQ. | Store value lengths in the two reserved bytes to allow exact answers. |

## Reference model

A pure-Python model of this module's rules is included. It is a starting point for the gate 2 reference model, not a finished one: it favours clarity over speed and does not cover every API. Where the model and the specification disagree, the specification wins; report the difference.

| File | What it does |
| --- | --- |
| [spec/zonemap_ref.py](spec/zonemap_ref.py) | Models entry building and decision tables A to D, and brute-forces about 340,000 random units and predicates for false SKIP and false ALL_MATCH results. |
| [spec/zonemap_vectors.py](spec/zonemap_vectors.py) | Serialises entries to the 48-byte layout and prints the golden vectors. |

```sh
python3 spec/zonemap_ref.py
python3 spec/zonemap_vectors.py
```

## Working rules

- **What is binding.** Wire layouts, requirement text, status names and golden vectors are normative. Sections titled Notes or Guidance are advice.
- **Cite requirement IDs.** Tests, commits and reviews refer to them, for example `REQ-ZM-001`.
- **Gaps and contradictions.** Open an issue in this repository with the requirement ID in the title. Do not patch the documents under `spec` locally; they are replaced as a whole when a new version is issued.
- **Shared definitions.** Payload types, stream kinds, logical types, hash bytes and predicate semantics change only in the Common contract, for every team at once.

## Suggested layout

This layout is a suggestion, not a requirement.

```
src/             C11 sources and headers
lake_zonemap/    CPython extension glue and the importable package
tests/golden/    frozen hex fixtures from the specification
tests/property/  differential tests against the reference model
fuzz/            one harness per decode or deserialise entry point
spec/            the hand-over documents and reference model
```

## Sibling repositories

| Module | Repository |
| --- | --- |
| MOD-01 | [lake-frame](https://github.com/rodmena-limited/lake-frame) |
| MOD-02 | [lake-zonemap](https://github.com/rodmena-limited/lake-zonemap) (this repository) |
| MOD-03 | [lake-roaring](https://github.com/rodmena-limited/lake-roaring) |
| MOD-04 | [lake-codec](https://github.com/rodmena-limited/lake-codec) |
| MOD-05 | [lake-sketch](https://github.com/rodmena-limited/lake-sketch) |
| MOD-06 | [lake-fst](https://github.com/rodmena-limited/lake-fst) |
| MOD-07 | [lake-kmerge](https://github.com/rodmena-limited/lake-kmerge) |
| MOD-08 | [lake-schema](https://github.com/rodmena-limited/lake-schema) |
| MOD-09 | [lake-compact](https://github.com/rodmena-limited/lake-compact) |
| MOD-10 | [lake-s3coalesce](https://github.com/rodmena-limited/lake-s3coalesce) |
| MOD-11 | [lake-s3writer](https://github.com/rodmena-limited/lake-s3writer) |
| `datashard` | [DataShard](https://github.com/rodmena-limited/DataShard) |
