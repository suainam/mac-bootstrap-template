## agy Autoresearch Loop (`gemini-4-neon`)

When running a self-improving autoresearch loop in `agy` (e.g., `agy --model gemini-4-neon --effort high` or `gemini-4-neon-high`):

- **Workspace layout**: keep `program.md` (loop rules & stop limits), one editable target file (e.g. `target.py`), one read-only grader (`eval.py` printing `SCORE: X/100`), and `results.tsv` (score log).
- **Guardrails**: never edit `eval.py`; verify it is untouched before keeping any win. Keep one small hypothesis per round, keep only if `SCORE` rises (or ties with shorter/simpler output), and `git` revert drops.
- **Cache & budget discipline**: keep `eval.py` under `60s` (must stay within the 5-minute prompt-cache window), cap runs at `15–20` rounds with `5`-miss early stop, prefer `High` effort over `xhigh`, and start a fresh session between phases instead of compacting mid-run.
- **Final check**: verify the winning version against a held-out test set outside the loop folder.
