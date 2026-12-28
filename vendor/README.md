# Code from other projects

| Folder | From | Version | Changes |
|---|---|---|---|
| `tree-sitter/` | [tree-sitter](https://github.com/tree-sitter/tree-sitter), `lib/` | `master` as of 2026-12-07 (0b55811d) | None |
| `swift/` | [tree-sitter-swift](https://github.com/alex-pinkus/tree-sitter-swift), `src/` | `0.7.1-with-generated-files` | `scanner.c` gets memory for its state: `calloc(1, …)` instead of `calloc(0, …)` |
| `mimalloc/` | [mimalloc](https://github.com/microsoft/mimalloc) | v3.7.2 (d152301e) | None; only used on Linux |

`shim.c` is our own. It hands a whole syntax tree to Blood in one call.

Each folder keeps the license of its project. [`THIRD-PARTY.txt`](../THIRD-PARTY.txt) has all of them, since releases
contain this code.
