# Jina Oracle Benchmarking

## Goal

Compare Jina GGUF build and runtime variants on Oracle for three constraints:

- fit into memory
- keep latency acceptable
- preserve multilingual retrieval quality

## What to benchmark

Treat the embedding model as a retrieval component, not as a generator. The test
is simple:

1. Prepare a fixed set of multilingual user queries.
2. Prepare a fixed set of indexed passages.
3. Embed queries with `Query: `.
4. Embed passages with `Document: `.
5. Rank passages by cosine similarity.
6. Check whether the correct passage or topic appears in Top-1 or Top-3.

This is the right benchmark because the real job of the model here is:

- map messy user wording to the right procedural/legal topic
- survive cross-language matching
- survive mixed-language chat input

## Benchmark fixture

Use [embedding_benchmark_cases.json](/home/admin2/chat_bot/tests/fixtures/embedding_benchmark_cases.json).

It contains:

- German, Russian, Ukrainian, and mixed-language queries
- passage targets in different languages
- expected passage ids per query

The fixture is intentionally small. It is a sanity benchmark, not a final eval
set.

## Benchmark command

```bash
/usr/bin/time -v env PYTHONPATH=src python -m evaluation.run_embedding_benchmark \
  --fixture tests/fixtures/embedding_benchmark_cases.json \
  --top-k 3 \
  --output-json /tmp/jina-benchmark.json
```

Use `/usr/bin/time -v` to capture peak RSS for each run.

## What to record per run

Use one row per experiment:

| build_id | compile flags | runtime flags | quantization | RAM limit | top1 | top3 | xlang_top3 | avg query ms | peak RSS MB | notes |
|----------|---------------|---------------|--------------|-----------|------|------|------------|--------------|-------------|-------|
| ex-001 | `...` | `...` | `8-bit` | `1 GB` | `...` | `...` | `...` | `...` | `...` | `...` |

## Minimum acceptance rule

For early Oracle experiments, reject a setup if any of these happen:

- the process is OOM-killed
- average query latency is materially worse than the next heavier config
- cross-language Top-3 drops noticeably
- mixed-language queries stop matching the expected topic reliably

## Recommended experiment order

1. Fix one fixture and one command shape.
2. Vary compile flags only.
3. Keep the best compile result and vary runtime flags.
4. Compare `1 GB` against `2 GB`.
5. Only then compare quantization variants.

## Interpretation

- If `1 GB` fits but `xlang_top3` degrades, it is not a win.
- If `2 GB` keeps multilingual retrieval stable, that is the better production
  baseline.
- Do not trust a memory-only win if mixed Russian/German or Ukrainian/German
  cases start missing the correct topic.
