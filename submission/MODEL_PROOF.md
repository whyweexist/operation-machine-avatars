# Model proof

- Model and size: `qwen2.5-coder:1.5b`, 1.5B parameters, 986 MB installed.
- Quantization: Q4_K_M.
- Runtime: Ollama; `ollama ps` reported 100% CPU.
- Exact local review command:
    OLLAMA_NUM_GPU=0 CUDA_VISIBLE_DEVICES='' ollama run qwen2.5-coder:1.5b "Review these proposed bug fixes for likely edge cases: preserve 404 rather than wrapping HTTPException in a broad catch; select config records with kind=config and deleted_at=None; keep missing deleted_at treated as live; serialize updated_at as ISO text; use splitlines for CRLF env files; count every message; batch usage reads into one project query and one message query filtered by both user_id and owned project IDs; protect session counter read-modify-write with a lock; forward authorization and request id to downstream service. Return only overlooked edge cases and caution if uncertain. Do not invent repository facts."

- `python scripts/cpu_check.py` output:
  ```text
  platform: Linux-6.8.0-1073-azure-x86_64-with-glibc2.39
  cpu cores: 4
  RAM GB: 15.6
  NVIDIA GPU visible: none
  ```

