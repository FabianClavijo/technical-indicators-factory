# technical-indicators-factory

Standalone multi-agent + MCP pipeline that consumes read-only outputs from `historical-prices-returns-factory` and creates a new feature-store dataset:

- `dataset_type=technical_indicators`
- `data.parquet`
- `metadata.json`
- `reports/run_<run_id>/{qa_report.json, qa_report.md, run_summary.json}`

## What it does

1. Loads upstream prices + returns feature-store refs.
2. Validates contracts and chooses `price_field_used` (`adj_close` if populated, else `close`).
3. Computes technical indicators (trend, momentum, volatility, volume, return-derived).
4. Runs QA checks (missingness, duplicates, monotonicity, inf, coverage, leakage heuristics).
5. Writes technical-indicators dataset + metadata + reports.

## Install

```bash
cd technical-indicators-factory
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e .[dev]
```

## Run using your provided refs

```bash
python -m ti_factory.cli run \
  --prices-ref "/home/broly/code/agentic-earendel/historical-prices-returns-factory/data/feature_store/dataset_type=prices/frequency=1d/run_id=run_5c647a01fdea/universe_hash=7514bbc27429f211" \
  --returns-ref "/home/broly/code/agentic-earendel/historical-prices-returns-factory/data/feature_store/dataset_type=returns/frequency=1d/run_id=run_5c647a01fdea/universe_hash=7514bbc27429f211" \
  --run-id "run_5c647a01fdea" \
  --out-root "./data/feature_store" \
  --reports-root "./reports" \
  --catalog "./configs/indicators_catalog.yaml"
```

Or via config file:

```bash
python -m ti_factory.cli run --config ./configs/runs/run_local.yaml
```

## Output structure

```text
data/feature_store/
  dataset_type=technical_indicators/
    frequency=1d/
      run_id=<run_id>/
        universe_hash=<hash>/
          data.parquet
          metadata.json

reports/
  run_<run_id>/
    qa_report.json
    qa_report.md
    run_summary.json
```

## Indicator catalog

Configured in `configs/indicators_catalog.yaml`.

Current baseline set:
- Trend: SMA, EMA, MACD
- Momentum: RSI, Stochastic, Williams %R, ROC
- Volatility: ATR, Bollinger Bands
- Volume: OBV, MFI
- Return-derived: upstream `ret_k` merge and rolling volatility

To extend, add entries in the catalog and implement corresponding logic in `src/ti_factory/features/compute.py`.

## Leakage safeguards

- Strict sort by `(ticker, timestamp)` before rolling windows.
- Grouped transforms per ticker only.
- Warmup NaNs are preserved and reported as warmup missingness.
- No forward shifts are used in feature formulas.

## Tests

```bash
pytest -q
```

Includes:
- schema/lineage stability
- indicator smoke test
- no-lookahead structural behavior
