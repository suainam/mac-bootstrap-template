## agy Context Control

In Antigravity CLI (`agy`), apply these limits to default pre-reading:

- Follow the discovery order above. Use targeted `rg -l` or `rg -n` for
  literal searches and text-search fallback. Read the files you need to edit
  and their direct callers or callees first. In each parallel batch, read at
  most three files whose relevance is still uncertain.
- For files over 200 lines, locate the relevant lines first, then request
  explicit ranges of at most 200 lines per read.
- Bound command output at the source. Scope `rg` to relevant paths or matches,
  narrow directory listings, and start broad diffs with `git diff --stat` or
  `git diff --name-only` before reading per-file diffs. If output is truncated
  or a sample reaches its limit, narrow the scope and continue before drawing
  conclusions about completeness.
