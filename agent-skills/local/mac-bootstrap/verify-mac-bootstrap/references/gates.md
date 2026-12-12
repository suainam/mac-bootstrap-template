# Machine validation

Record parent and template revisions and check the template interpreter.
Use the parent Makefile targets and capture exit status and sanitized evidence.

- make doctor checks the base environment.
- make doctor-agent checks tooling and distributed instructions.
- make privacy-audit checks public and private boundaries.
- make check runs repository quality gates.

Continue independent checks if one fails. Distinguish missing dependencies,
confirmed pre-existing drift and new failures using current baseline evidence.
Nonzero exits are not passes. Report skipped gates and remaining risks.
Local results cannot establish remote or production health.
