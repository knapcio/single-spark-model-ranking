# Changelog

## 2026-11-28 — REXL3 Qwen-27B quality complete

- Pooled both 32K seeds: arithmetic 35/48 (72.9%), coding 20/32 (62.5%), MMLU-Pro 79/98 (80.6%), needles 18/18 codes. MMLU-Pro and needles retain 8K output caps.
- Added aggregate seed summaries and source hashes; refreshed ranking tables, quality/truncation notes and PNG. Best-for-what verdicts unchanged.
- Effort remains xhigh, sent only via `chat_template_kwargs.reasoning_effort`; sampling unchanged. Earlier failed API-field results excluded.

## 2026-11-28 — Initial public snapshot

- Eleven measured recipe rows across Inkling-2-Mini, Qwen3.8-Flash-Next, Qwen3.8-27B, Ornith-1.5-122B and GLM-5.3-Flash.
- Completed 32K arithmetic/coding follow-ups used where available; 16K first-pass results retained with explicit budgets and truncation counts.
- REXL3 Qwen-27B 32K quality pending until both seeds complete; REXL3 Flash-Next and Ornith NVFP4 speed-only.
- Added method, recipe pins/launch settings/credits, quality notes, caveats, minimal result summaries, and the dark PNG table.
- Incorporated the three-item Inkling recovery and Mia exact coding regrade; invalid/failed/cancelled/not-run artifacts excluded.
