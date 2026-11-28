#!/usr/bin/env python3
"""Render the public summary tables from results/ranking.json (standard library only)."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / 'results/ranking.json').read_text())
SPEED = [('sb_ALL', 'All-73'), ('sb_prose', 'Prose'), ('sb_code', 'Code'),
         ('think_c8_agg', 'Think c8'), ('think_c24_agg', 'Think c24'),
         ('pf_8k', 'Prefill 8K'), ('pf_128k', 'Prefill 128K'), ('ttft_cached_32k', 'Cached 32K TTFT')]
QUALITY = [('arith', 'Arith'), ('coding', 'Coding'), ('mmlu', 'MMLU-Pro'), ('needle', 'Needles'), ('agentbench', 'Agent mini')]
VERDICT = '''| Best for what | Model / recipe | Measured reason |
|---|---|---|
| All-round use on one Spark | **Inkling-2-Mini / SGLang** | Fastest row: 73.33 all-73 tok/s; strong coding, 23/32 at 32K; best agentic score, tied at 9/12. |
| Hard arithmetic | **Qwen3.8 models** | Flash-Next Mia FP8 leads at 38/48 (79.2%); pico and Qwen-27B Mia reach 36/48 (75.0%), all at 32K. Slower than Inkling. |
| MMLU-Pro knowledge | **GLM-5.3-Flash / EXLR8** | 87/98 (88.8%), highest here, but 33.91 all-73 tok/s is too slow for the preferred interactive/agent-loop choice. |'''


def maximum(key, family):
    values = [r[family].get(key) for r in ROWS]
    values = [v['pct'] if family == 'quality' else v for v in values if v is not None]
    return (min(values) if key == 'ttft_cached_32k' else max(values)) if values else None


def cell(row, key, family, mode='md'):
    value = row[family].get(key)
    if value is None:
        if family == 'quality':
            return 'pending' if row['id'] == 'qwen-27-rexl3' and key != 'agentbench' else '—'
        return '—'
    if family == 'speed':
        label = f'{value:,.0f}' if key.startswith('pf_') else f'{value:.2f}' if key in ['sb_ALL', 'sb_prose', 'sb_code', 'ttft_cached_32k'] else f'{value:.1f}'
        if key == 'think_c24_agg' and row['id'] == 'qwen-27-rexl3':
            label += '*'
        numeric = value
    else:
        label = f"{value['solved']}/{value['n']}"
        if key in ['arith', 'coding', 'mmlu']:
            label = f"{value['pct']:.1f}% ({label})" if mode == 'md' else f"{value['pct']:.1f}%"
        if key == 'needle' and row['id'] == 'qwen-fn-mia-exact':
            label += '†'
        numeric = value['pct']
    best = numeric == maximum(key, family)
    if mode == 'html':
        return f'<b>{html.escape(label)}</b>' if best else html.escape(label)
    return f'**{label}**' if best else label


def title(row, mode='md'):
    label = f"{row['model']} · {row['recipe']}"
    return f"[{label}](docs/recipes.md#{row['recipe_anchor']})" if mode == 'md' else html.escape(label)


def budget(row):
    if row['budget_k'] is None:
        return 'speed only'
    if row['id'] == 'qwen-27-rexl3' and row['quality_seeds'] == 0:
        return '32K pending'
    return f"{row['budget_k']}K / {row['quality_seeds']} seed{'s' if row['quality_seeds'] != 1 else ''}"


def markdown_table():
    cols = ['Model / recipe', 'Numerics', 'A/C budget / seeds'] + [x[1] for x in SPEED] + [x[1] for x in QUALITY]
    lines = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for row in ROWS:
        values = [title(row), row['numerics'], budget(row)] + [cell(row, k, 'speed') for k, _ in SPEED] + [cell(row, k, 'quality') for k, _ in QUALITY]
        lines.append('| ' + ' | '.join(values) + ' |')
    return '\n'.join(lines)


def quality_document():
    text = '''# Quality

The headline table uses completed 32K arithmetic/coding follow-ups where available. MMLU-Pro and needles remain at 8K output; agentbench is a separate 32K-output run. **Scores are not interchangeable across recipes or budgets.** A cut-off reply counts as a failure even if it contains a potentially useful partial answer.

## Frozen suite

- Arithmetic: 24 distinct evaluation tasks from `arithmetic-hard-v26`, single agent, single call; verified plan reaches the target. Last moves object used; strict JSON is a separate diagnostic.
- Coding: 16 distinct tasks (core half of `coding-hard-v1`, drawn from development and evaluation splits). pass@1 requires all 16 hidden holdout tests. Sandbox: no network, read-only filesystem, 256 MB, one CPU. The public [Swarm Lab](https://github.com/knapcio/spark-swarm-lab/tree/860550c) snapshot is `860550c`.
- MMLU-Pro: core half of the frozen 98-item selection, **49 distinct questions**, stratified across 14 categories (full selection seven per category, seed 20261126). [TIGER-Lab/MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/tree/b189ec76) revision `b189ec76`. Zero-shot chain-of-thought; parse the last answer-is-(X). No GPQA result.
- Needles: three codes at 10/50/90% depth in three synthetic documents per seed. Score is codes recovered, hence 9 per seed, not three documents. Target lengths 32K/128K/240K; actual lengths depend on tokenizer.
- Agentbench mini: **12 tasks, one run** per tested recipe; Harbor 0.24.0 and Terminus-2, four parallel sessions, twice default time limits, context 131,072, output cap 32,768, model-specific high effort. Only aggregate solved/total is released. Its task texts, prompts, code, logs, task identifiers and private repository links are excluded.

Two seeds sample the same tasks twice, not a larger independent test set. The core lists were frozen before scoring. Arithmetic/coding sizes above are per seed; two seeds produce 48/32 attempts. MMLU-Pro produces 98 attempts. Small differences are not statistically decisive.

## Sampling

| model | quality effort | temperature | top-p / top-k | other |
|---|---|---:|---|---|
| Inkling | high | 1.0 | engine defaults | card has no explicit sampling recommendation |
| Qwen3.8 | xhigh | 1.0 | 0.95 / 20 | min-p 0, presence penalty 0 |
| GLM | high | 1.0 | 0.95 / default | explicit high in both supported request fields |
| Ornith | default thinking | 1.0; coding 0.6 | 0.95 / 20 | min-p 0, presence penalty 1.5; coding 0 |

REXL3 Qwen-27B sends xhigh only inside `chat_template_kwargs`; its server rejects the top-level effort field. No intended sampling change.

## Headline scores and truncation

A/C = arithmetic/coding maximum reply budget. Cut A/C/M = share stopped at the output cap, not an additional error count. MMLU always 8K. A dash means unmeasured; pending REXL3 quality is excluded until both seeds finish. Inkling/pico MMLU and needles come from their 16K first-pass sessions, with the same 8K caps.

| model / recipe | A/C budget / seeds | arithmetic | cut A | coding | cut C | MMLU-Pro | cut M | needles | agent mini |
|---|---|---|---|---|---|---|---|---|---|
'''
    def trunc(row, part):
        p = row['quality'].get(part)
        return f"{100*p['truncated']/p['n']:.1f}%" if p else '—'
    for r in ROWS:
        text += '| ' + ' | '.join([f"{r['model']} · {r['recipe']}", budget(r), cell(r, 'arith', 'quality'), trunc(r, 'arith'), cell(r, 'coding', 'quality'), trunc(r, 'coding'), cell(r, 'mmlu', 'quality'), trunc(r, 'mmlu'), cell(r, 'needle', 'quality'), cell(r, 'agentbench', 'quality')]) + ' |\n'
    text += '''
† Mia exact Flash-Next: one seed, regraded coding, 6/9 needle codes recorded. The 240K request lost its connection; the valid 32K/128K documents scored 6/6. Missing seed 2 is not included. This cell is an incomplete measurement, not a recall verdict.

## Original 16K pass

Two seeds, pooled attempts. MMLU and needles use 8K output. These are retained for the budget comparison; Ornith EXL3 and GLM had no completed 32K follow-up. Ornith NVFP4 and REXL3 Flash-Next remain speed-only.

| model / recipe | arithmetic | cut A | coding | cut C | MMLU-Pro | cut M |
|---|---|---|---|---|---|---|
'''
    for id in ['inkling','qwen-fn-pico','qwen-27-vllm','ornith-exl3','glm']:
        r = next(x for x in ROWS if x['id'] == id)
        files = sorted((ROOT/'results'/id).glob('first-pass-seed-*/summary.json')) or sorted((ROOT/'results'/id).glob('quality-seed-*/summary.json'))
        vals = [json.loads(p.read_text()) for p in files]
        fields = []
        for part in ['arith','coding','mmlu']:
            parts = [v['parts'][part] for v in vals]
            n = sum(v['n'] for v in parts); k = sum(v['solved'] for v in parts); t = sum(v['truncated'] for v in parts)
            fields += [f'{100*k/n:.1f}% ({k}/{n})', f'{100*t/n:.1f}%']
        text += '| ' + ' | '.join([f"{r['model']} · {r['recipe']}"] + fields) + ' |\n'
    text += '''
## Frozen artifact hashes

SHA-256 of the original frozen full item lists (the core is their deterministic first half). These hashes document the selection without distributing task content.

| artifact | SHA-256 |
|---|---|
'''
    hashes = json.loads((ROOT/'results/frozen-hashes.json').read_text())
    for name, digest in hashes.items():
        text += f'| {name} | `{digest}` |\n'
    return text


def render_html():
    headers = ['Model / recipe', 'Numerics', 'All 73', 'Prose', 'Code', 'Think c8', 'Think c24', 'Prefill 8K', 'Prefill 128K', 'Cached TTFT', 'A/C budget', 'Arith', 'Coding', 'MMLU-Pro', 'Needles', 'Agent mini']
    result = []
    for r in ROWS:
        values = [f"<strong>{html.escape(r['model'])}</strong><small>{html.escape(r['recipe'])}</small>", html.escape(r['numerics'])]
        values += [cell(r, k, 'speed', 'html') for k, _ in SPEED]
        values += [html.escape(budget(r))] + [cell(r, k, 'quality', 'html') for k, _ in QUALITY]
        result.append('<tr>' + ''.join(f'<td>{v}</td>' for v in values) + '</tr>')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><title>Single Spark model ranking</title>
<style>
*{box-sizing:border-box}html{background:#0b1015;color:#e6edf3;font:17px -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}body{margin:0;width:2420px;padding:46px 48px 40px}.kicker{color:#96d137;font-size:18px;font-weight:750;letter-spacing:1.7px}h1{font-size:46px;margin:14px 0 10px;letter-spacing:-1.3px}.sub{color:#9eaebb;font-size:21px;margin:0 0 24px}.verdict{display:flex;gap:20px;margin-bottom:27px}.verdict div{flex:1;border:1px solid #283641;border-radius:10px;padding:15px 20px}.verdict strong{display:block;font-size:21px;margin-bottom:6px}.verdict span{color:#a4b2be;font-size:16px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;table-layout:fixed}th{color:#aab9c6;text-align:right;font-size:14px;line-height:1.4;padding:14px 8px;border-bottom:1px solid #354653}td{padding:18px 8px;text-align:right;border-bottom:1px solid #26333e;font-size:18px;line-height:1.32}th:first-child,td:first-child{text-align:left;width:290px}th:nth-child(2),td:nth-child(2){text-align:left;width:140px;font-size:15px;color:#96a7b5}th:nth-child(11),td:nth-child(11){width:142px;font-size:15px;color:#9eaebb}th:nth-child(14){width:115px}th:nth-child(10){width:128px}td strong{font-size:19px}small{display:block;color:#93a6b6;font-size:15px;margin-top:4px}b{color:#9edc39;font-weight:800}th:nth-child(8),td:nth-child(8),th:nth-child(11),td:nth-child(11){border-left:1px solid #2b3b48;padding-left:12px}.footer{color:#9eafbd;font-size:16px;line-height:1.55;margin-top:22px}.footer p{margin:7px 0}.link{color:#dde6ee;font-weight:650}
</style>
<div class="kicker">ONE DGX SPARK · GB10 · 26–28 NOVEMBER 2026</div>
<h1>Which model is best on one Spark?</h1>
<p class="sub">11 public recipe configurations. One speed harness, one frozen quality suite. Single-system measurements.</p>
<div class="verdict"><div><strong>All-rounder · Inkling-2-Mini</strong><span>Fastest measured row · strong coding · tied best agentic score</span></div><div><strong>Hard arithmetic · Qwen3.8</strong><span>Flash-Next Mia FP8: 38/48 at 32K · slower than Inkling</span></div><div><strong>MMLU-Pro · GLM-5.3-Flash</strong><span>87/98 · too slow for the preferred interactive choice</span></div></div>
<table><thead><tr>''' + ''.join(f'<th>{html.escape(h)}</th>' for h in headers) + '</tr></thead><tbody>' + ''.join(result) + '''</tbody></table>
<div class="footer"><p><b>Green = best per column</b> (TTFT: lower). Speed / thinking / prefill: tok/s. Cached TTFT: seconds. “—” = not measured. </p>
<p>Speedbench: c1, 73 prompts, T=0, 256 tokens, effort low. Thinking: aggregate at offered c8/c24, model-specific high effort; queues differ. Pico thinking uses 16 lanes; its other speed cells use 3.</p>
<p>Quality: A/C = arithmetic/coding reply budget (16K or 32K); MMLU-Pro/needles 8K. Percentages pool repeated tasks over the shown seeds. Agent mini: separate 32K-output run; scores only.</p>
<p>* REXL3 Qwen-27B c24: 4 failed requests. † Mia exact: 6/9 codes recorded; 240K connection lost, 6/6 valid codes, one seed only. REXL3 Qwen-27B quality pending both seeds.</p>
<p>Small samples; mixed budgets and recipe defaults. Bold/green values are descriptive point estimates. Full settings, counts, caveats and summaries: <span class="link">github.com/knapcio/single-spark-model-ranking</span></p></div></html>'''


README = '''# ⚡ Which model is best on one DGX Spark?

One Spark, one harness: measured speed, reasoning, coding, knowledge and agentic results across eleven public recipe configurations.

## Best for what

''' + VERDICT + '''

Inkling-2-Mini is the best all-rounder in this snapshot: fastest, tied best agentic score, and strong coding. Qwen3.8 models lead hard arithmetic but are slower. GLM leads MMLU-Pro but is too slow for the preferred interactive choice. These are measured recipe results on a small suite; [budgets and caveats matter](docs/caveats.md).

## Main ranking

Measured **26–28 November 2026**, one NVIDIA DGX Spark per run (GB10, 128 GB unified memory). Sorted below in model/recipe groups. Speed, thinking and prefill in **tok/s**; cached TTFT in **seconds** (lower is better). Best measured value in each metric column is **bold**, ties included. No composite score.

A/C budget applies to arithmetic/coding; MMLU-Pro and needles always use 8K output. Seed count describes direct quality, not speed or agentbench. Agent mini has its own 32K output cap. Exact/lossy is relative to the released checkpoint; [precision details](docs/recipes.md). Dashes are unmeasured.

''' + markdown_table() + '''

- **Pico profile:** c8/c24 use 16 lanes; speedbench/prefill/TTFT use default three lanes. Other slot limits and queues differ across recipes.
- **\\*** REXL3 Qwen-27B c24 has **4 failed requests**; the value is retained with this qualification. Its 32K quality is **pending** until both seed summaries complete.
- **†** Mia exact Flash-Next: one seed, regraded coding; the 240K needle connection was lost. **6/9 recorded, 6/6 valid codes**; missing results are not model failures.
- Inkling/pico use completed **32K arithmetic/coding** with their original **8K MMLU/needles**. NVIDIA Qwen-27B, Ornith EXL3 and GLM retain **16K arithmetic/coding**. Existing Ornith EXL3 quality is shown; Ornith NVFP4 and REXL3 Flash-Next are speed-only.
- Agentbench scores belong only to the tested recipe. Inkling and pico tie at 9/12; no score transfers to another engine. [All counts, 16K history and truncation rates](docs/quality.md).

![Single-Spark model ranking, speed and quality](docs/table-20261128.png)

## What was measured

Speedbench full: 73 prompts, one stream, temperature 0, 256 tokens, low effort. Thinking: aggregate throughput at offered concurrency 8/24 and model-specific high effort. Cold prefill at 8K/128K; observed cached-32K first-token latency. Quality: frozen core arithmetic, coding with hidden tests, MMLU-Pro, long-context needles, plus aggregate agentbench mini scores.

Different reply budgets, tokenizers, precision and slot counts make this a practical recipe comparison. Two quality seeds repeat the same small task set. A few percentage points do not establish a reliable quality winner. The publisher maintains the linked Inkling SGLang recipe. For alternative Inkling engines, see the [companion recipe comparison](https://github.com/knapcio/inkling-2-mini-spark-bench).

## Reproduce and inspect

[Method](docs/method.md) · [Recipes, pins, launch settings and credits](docs/recipes.md) · [Quality](docs/quality.md) · [Caveats](docs/caveats.md) · [Changelog](CHANGELOG.md)

Small result summaries are in [results/](results/); [ranking.json](results/ranking.json) drives both tables. Private agentbench content and server logs are excluded. Third-party recipes are linked, not copied. Repository-authored scripts/documentation: [MIT](LICENSE); linked engines, recipes, datasets and weights retain their own licenses.

```bash
python3 scripts/render.py
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \\
  --force-device-scale-factor=2 --hide-scrollbars --no-pdf-header-footer \\
  --window-size=2420,1560 --screenshot="$PWD/docs/table-20261128.png" \\
  "file://$PWD/docs/table.html"
```
'''

if __name__ == '__main__':
    (ROOT/'README.md').write_text(README)
    (ROOT/'docs/table.html').write_text(render_html())
    (ROOT/'docs/quality.md').write_text(quality_document())
    print(f'Rendered {len(ROWS)} recipe rows.')
