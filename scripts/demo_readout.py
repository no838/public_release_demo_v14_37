#!/usr/bin/env python3

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def to_float(row: dict[str, str], key: str) -> float:
    return float(row[key]) if row.get(key, "") != "" else float("nan")


def pick_row(
    rows: list[dict[str, str]],
    sample_definition: str,
    group_mode: str,
    threshold: str,
    label: str,
) -> dict[str, str]:
    for row in rows:
        if (
            row.get("sample_definition") == sample_definition
            and row.get("group_mode") == group_mode
            and row.get("threshold") == threshold
            and row.get("label") == label
        ):
            return row
    raise RuntimeError(
        f"Row not found: sample_definition={sample_definition}, group_mode={group_mode}, threshold={threshold}, label={label}"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    summary_path = DATA / "v14_36_nonoverlap_warning_market_summary.csv"
    transfer_path = DATA / "v14_36_nonoverlap_warning_leave_one_market_transfer_summary.csv"
    source_path = DATA / "source_data_Extended_Data_Fig4_v14_36.csv"

    summary = read_csv(summary_path)
    transfer = read_csv(transfer_path)
    source = read_csv(source_path)

    sample = "strict_public_core"
    group_mode = "within_market"
    threshold = "0.2"

    pathway = pick_row(summary, sample, group_mode, threshold, "Pathway score")
    exposure = pick_row(summary, sample, group_mode, threshold, "Exposure-only")
    past = pick_row(summary, sample, group_mode, threshold, "Past persistence")
    markov = pick_row(summary, sample, group_mode, threshold, "Markov retention")

    transfer_slice = [
        r
        for r in transfer
        if r.get("sample_definition") == sample and r.get("threshold") == threshold
    ]

    payload = {
        "sample_definition": sample,
        "group_mode": group_mode,
        "threshold": threshold,
        "precision_at_20pct": {
            "pathway_score": to_float(pathway, "mean_precision_at_k"),
            "exposure_only": to_float(exposure, "mean_precision_at_k"),
            "past_persistence": to_float(past, "mean_precision_at_k"),
            "markov_retention": to_float(markov, "mean_precision_at_k"),
        },
        "false_discovery_rate": {
            "pathway_score": to_float(pathway, "mean_false_discovery_rate"),
            "exposure_only": to_float(exposure, "mean_false_discovery_rate"),
            "past_persistence": to_float(past, "mean_false_discovery_rate"),
            "markov_retention": to_float(markov, "mean_false_discovery_rate"),
        },
        "leave_one_market_rows": len(transfer_slice),
        "source_rows": len(source),
    }

    out_file = OUT / "demo_metrics.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")

    print("Demo metric readout")
    print(f"- sample_definition: {sample}")
    print(f"- group_mode: {group_mode}")
    print(f"- threshold: {threshold}")
    print(
        "- precision@20% (pathway/exposure/past/markov): "
        f"{payload['precision_at_20pct']['pathway_score']:.3f} / "
        f"{payload['precision_at_20pct']['exposure_only']:.3f} / "
        f"{payload['precision_at_20pct']['past_persistence']:.3f} / "
        f"{payload['precision_at_20pct']['markov_retention']:.3f}"
    )
    print(
        "- FDR (pathway/exposure/past/markov): "
        f"{payload['false_discovery_rate']['pathway_score']:.3f} / "
        f"{payload['false_discovery_rate']['exposure_only']:.3f} / "
        f"{payload['false_discovery_rate']['past_persistence']:.3f} / "
        f"{payload['false_discovery_rate']['markov_retention']:.3f}"
    )
    print(f"- output: {out_file}")


if __name__ == "__main__":
    main()
