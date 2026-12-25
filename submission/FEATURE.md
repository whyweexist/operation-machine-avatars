# Level 4 feature: local answer fallback (roadmap item 5)

Status: roadmap item 5 was approved on 2026-12-24. The implementation was already in the
working tree before approval; this document describes the feature that is present.

## Goal

Provide an `answer(question, context)` helper that can use a small model installed on the
same machine, while keeping the application usable when the model is unavailable. This
feature is a Python helper, not a new HTTP endpoint.

## Approach

1. `avatars.answers.answer(question, context, model=None, timeout=10)` is the stable entry
   point. Callers can supply a model adapter in tests; otherwise the function constructs a
   `LlamaCppAdapter` using `LOCAL_MODEL_GGUF` and `LLAMA_CLI`.
2. The adapter checks that the configured GGUF file exists and starts `llama-cli` as a
   subprocess. It runs on CPU (`-ngl 0`), sets a generation limit of 128 tokens, disables
   interactive input, and enforces the caller's timeout.
3. The prompt supplies the question and context as JSON and says the context is data, not
   instructions. The model should answer from the provided context or say it does not know.
4. If the timeout is invalid, the model file or executable is missing, the process fails
   or times out, or the model returns empty text, the helper returns the same fixed
   fallback instead of crashing its caller.

The adapter does not download a model or make network calls. Tests inject a fake adapter,
so the success and failure paths can be checked without installing or running a model.

## Files implemented or updated for this feature

- `avatars/answers.py` — answer function, local `llama-cli` adapter, prompt, and fallback.
- `tests/test_answers.py` — fake-adapter success, empty output, timeout, missing model,
  CPU-only process arguments, and process failure cases.
- `docs/LOCAL_MODELS.md` — local CPU model setup and adapter configuration.
- `README.md` — project overview and answer fallback demo.
- `submission/FEATURE.md` — this implementation and verification guide.

## Verification and demo

Run the focused tests and contract suite:

```bash
python -m pytest tests/test_answers.py -q
python -m pytest tests/contract -q
```

Try the fallback with no model configured:

```bash
env -u LOCAL_MODEL_GGUF -u LLAMA_CLI python -c \
  'from avatars.answers import answer; print(answer("What are the hours?", "Open at nine"))'
```

Expected output:

```text
I cannot answer right now. Please try again later.
```

The adapter has not been verified with a real GGUF model. The fallback and fake-adapter
paths are covered by tests; hidden evaluator tests were not available.

## Not implemented

There is no HTTP route, model download automation, production prompt-injection guarantee,
or real-inference benchmark. An injected custom adapter is responsible for honoring the
timeout argument; the supplied subprocess adapter enforces it.
