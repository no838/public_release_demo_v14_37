# Persistent Lower-Tail Housing: Public Demo (v14.37)

This repository is a minimal demonstration package for pathway-based non-overlap early-warning results.

It contains:

- `data/source_data_Extended_Data_Fig4_v14_36.csv`
- `data/v14_36_nonoverlap_warning_market_summary.csv`
- `data/v14_36_nonoverlap_warning_leave_one_market_transfer_summary.csv`
- `scripts/demo_readout.py`

The package is intentionally lightweight and does not include raw transaction archives, internal manuscript files, or private workflow artifacts.

## Quick Start

Run:

```bash
python3 scripts/demo_readout.py
```

Outputs:

- terminal summary of key metrics
- `outputs/demo_metrics.json`

## Notes

- This is a demonstration package for reproducible metric readout.
- It is not intended for individual purchase decisions or financial recommendations.
