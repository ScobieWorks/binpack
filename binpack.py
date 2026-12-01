#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any

@dataclass
class Container:
    id: int
    items: List[str] = field(default_factory=list)
    total_weight: float = 0.0
    total_volume: float = 0.0
    max_length_used: float = 0.0
    max_width_used: float = 0.0
    max_height_used: float = 0.0

    def can_fit(self, item: Dict[str, Any], limits: Dict[str, float]) -> bool:
        if self.total_weight + item["weight_kg"] > limits["max_weight_kg"]:
            return False
        if self.total_volume + item["volume_l"] > limits["max_volume_l"]:
            return False
        if item["length_cm"] > limits["max_length_cm"]:
            return False
        if item["width_cm"] > limits["max_width_cm"]:
            return False
        if item["height_cm"] > limits["max_height_cm"]:
            return False
        return True

    def add_item(self, item: Dict[str, Any]) -> None:
        self.items.append(item["item_id"])
        self.total_weight += item["weight_kg"]
        self.total_volume += item["volume_l"]
        self.max_length_used = max(self.max_length_used, item["length_cm"])
        self.max_width_used = max(self.max_width_used, item["width_cm"])
        self.max_height_used = max(self.max_height_used, item["height_cm"])

    def tightest_dimension(self) -> float:
        return max(self.max_length_used, self.max_width_used, self.max_height_used)

def parse_items(path: Path) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                item = {
                    "item_id": row["item_id"],
                    "weight_kg": float(row["weight_kg"]),
                    "volume_l": float(row["volume_l"]),
                    "length_cm": float(row["length_cm"]),
                    "width_cm": float(row["width_cm"]),
                    "height_cm": float(row["height_cm"]),
                }
                items.append(item)
            except (KeyError, ValueError):
                continue
    return items

def parse_container_limits(path: Path) -> Dict[str, float]:
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    required = [
        "max_weight_kg",
        "max_volume_l",
        "max_length_cm",
        "max_width_cm",
        "max_height_cm",
    ]
    for key in required:
        if key not in data:
            raise ValueError(f"Missing container limit key: {key}")
    return {key: float(data[key]) for key in required}

def first_fit_decreasing(items: List[Dict[str, Any]], limits: Dict[str, float]) -> List[Container]:
    sorted_items = sorted(items, key=lambda x: x["volume_l"], reverse=True)
    containers: List[Container] = []
    for item in sorted_items:
        placed = False
        for container in containers:
            if container.can_fit(item, limits):
                container.add_item(item)
                placed = True
                break
        if not placed:
            new_container = Container(id=len(containers) + 1)
            new_container.add_item(item)
            containers.append(new_container)
    return containers

def format_table(containers: List[Container]) -> str:
    lines = [
        "Container ID | Items | Total Weight (kg) | Total Volume (l) | Tightest Dimension (cm)",
    ]
    for c in containers:
        items_str = ",".join(c.items)
        line = f"{c.id} | {items_str} | {c.total_weight:.2f} | {c.total_volume:.2f} | {c.tightest_dimension():.2f}"
        lines.append(line)
    return "\n".join(lines)

def write_report(result_path: str, report: Dict[str, Any]) -> None:
    with open(result_path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)

def main(argv: List[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="First‑Fit Decreasing bin packing estimator.")
    parser.add_argument("items_csv", help="CSV file of items")
    parser.add_argument("container_json", help="JSON file of container limits")
    parser.add_argument("--report", help="Optional JSON report file path")
    args = parser.parse_args(argv)

    items = parse_items(Path(args.items_csv))
    limits = parse_container_limits(Path(args.container_json))

    for item in items:
        if (
            item["weight_kg"] > limits["max_weight_kg"]
            or item["volume_l"] > limits["max_volume_l"]
            or item["length_cm"] > limits["max_length_cm"]
            or item["width_cm"] > limits["max_width_cm"]
            or item["height_cm"] > limits["max_height_cm"]
        ):
            sys.stderr.write(f"Error: item {item['item_id']} exceeds container limits.\n")
            sys.exit(1)

    containers = first_fit_decreasing(items, limits)

    table = format_table(containers)
    print(table)

    if args.report:
        total_weight = sum(c.total_weight for c in containers)
        total_volume = sum(c.total_volume for c in containers)
        utilization_weight = (total_weight / (len(containers) * limits["max_weight_kg"])) * 100
        utilization_volume = (total_volume / (len(containers) * limits["max_volume_l"])) * 100
        report = {
            "containers": [
                {
                    "id": c.id,
                    "items": c.items,
                    "total_weight_kg": c.total_weight,
                    "total_volume_l": c.total_volume,
                    "tightest_dimension_cm": c.tightest_dimension(),
                }
                for c in containers
            ],
            "summary": {
                "total_containers": len(containers),
                "weight_utilization_percent": round(utilization_weight, 2),
                "volume_utilization_percent": round(utilization_volume, 2),
            },
        }
        write_report(args.report, report)

    sys.exit(0)

if __name__ == "__main__":
    main()
