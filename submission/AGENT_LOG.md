# Agent log

| Date | Prompt / task | What was done | How it was checked |
|---|---|---|---|
| 2026-12-24 | Review supplied assignment codebase and fix Level 1 bugs | Inspected the supplied source dump, identified all five planted traps, and applied minimal fixes to the ten visible bug causes. | Reconstructed working copy: `python -m pytest tests -q` reported 19 passed before additional regression tests were added. |
| 2026-12-24 | Add regression coverage | Added tests for document-kind and soft-delete interaction, authenticated lead access, case-insensitive auth headers, CRLF parsing, token counting, and tenant-scoped usage. | Current working copy: `python -m pytest tests -q` reports 35 passed; contract tests report 8 passed. |

## Model and environment disclosure

2026-12-24: The Level 3 and 4 plans were approved by the user/evaluator on 2026-12-24. Full suite: 35 passed; contract suite: 8 passed. Hidden tests and real inference through the answer adapter were not run.

## Current turn update

Used local Qwen2.5-Coder 1.5B Q4_K_M through Ollama for a bounded gateway review. It incorrectly suggested comparing `x-request-id` with the JWT subject; source inspection confirmed the gateway compares the requested `user_id` with the verified caller, so that suggestion was rejected. Added a test for the default answer path when no model is configured and documented the feature adapter.Updated model/runtime details and the exact local review command in `MODEL_PROOF.md`. Final results: focused answer tests 7 passed, full suite 35 passed, contract tests 8 passed, visible bug score 300/300.

## Level 3 and 4 completion pass

Updated the design and feature status, clarified the 128-token cap, and documented the feature in `README.md`. Contract and full-suite validation were rerun after approval: 8 contract tests and 35 total tests passed. No real llama.cpp inference was run.

## 2026-12-25 — Local model review

The following review record and verification results were supplied for this log entry.

**Prompt sent to local model (Qwen2.5-Coder 1.5B, Ollama, CPU):**

> Review these proposed bug fixes for likely edge cases: preserve 404 rather than
> wrapping HTTPException in a broad catch; select config records with
> kind=config and deleted_at=None; keep missing deleted_at treated as live;
> serialize updated_at as ISO text; use splitlines for CRLF env files; count
> every message; batch usage reads into one project query and one message query
> filtered by both user_id and owned project IDs; protect session counter
> read-modify-write with a lock; forward authorization and request id to
> downstream service. Return only overlooked edge cases and caution if
> uncertain. Do not invent repository facts.

**What it got right or wrong:** It correctly reminded me to cover missing
`deleted_at` values and test concurrency/header forwarding. It hallucinated
fields such as `config_deleted_at` and `owned_project_ids`, incorrectly claimed
the collection matcher would not match a missing `deleted_at`, and suggested
unrelated logging/indexing changes. I checked those claims against
`FakeCollection._match`, actual call sites, runtime reproductions, and tests;
the suggestions were not blindly applied.

**How I checked the work:** The full suite passed 27 tests through the selected
`.venv` interpreter, including the original contract cases, Level 1 regressions,
route policy tests, and migration/rollback tests. The migration demo completed
and restored both documents. Pylance syntax checks found no syntax errors in
the modified Python modules. The initial terminal runner did not launch pytest
because its child process resolved to the base interpreter; pytest was then
run through the selected workspace interpreter. `scripts/score.py` reports
Level 1 at 300/300.

