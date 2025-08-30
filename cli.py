#!/usr/bin/env python3
"""
Simple CLI for the IoT Carbon Footprint Plugin.

Usage examples:
  - With arguments:
      python3 cli.py --watts 10 --hours 500 --device smart_camera
      python3 cli.py --watts 5 --hours 1

  - Interactive prompts (no args):
      python3 cli.py

Optional configuration:
  --factor 0.5 --threshold 3.0
"""
from __future__ import annotations
import argparse
import json
from typing import Any, Dict

from carbon_estimator import CarbonFootprintEstimatorPlugin


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Estimate CO2 emissions from IoT device telemetry.")
    p.add_argument("--watts", type=float, help="Energy usage in watts (>= 0)")
    p.add_argument("--hours", type=float, help="Runtime in hours (>= 0)")
    p.add_argument("--device", type=str, default=None, help="Optional device type")
    p.add_argument("--factor", type=float, default=0.429, help="Carbon intensity in kg/kWh (default: 0.429)")
    p.add_argument(
        "--threshold",
        type=float,
        default=1.0,
        help="High-emission threshold in kg CO2 (default: 1.0)",
    )
    return p.parse_args()


def prompt_float(name: str) -> float:
    while True:
        raw = input(f"Enter {name}: ").strip()
        try:
            val = float(raw)
            if val < 0:
                print("Value must be non-negative. Try again.")
                continue
            return val
        except ValueError:
            print("Invalid number. Try again.")


def prompt_optional_str(name: str) -> str | None:
    raw = input(f"Enter {name} (optional): ").strip()
    return raw or None


def main() -> None:
    args = parse_args()

    if args.watts is None or args.hours is None:
        print("Interactive mode (missing --watts and/or --hours). Press Ctrl+C to exit.")
        watts = prompt_float("energy_usage_watts (W)")
        hours = prompt_float("runtime_hours (h)")
        device = prompt_optional_str("device_type")
        factor = args.factor
        threshold = args.threshold
    else:
        watts = args.watts
        hours = args.hours
        device = args.device
        factor = args.factor
        threshold = args.threshold

    plugin = CarbonFootprintEstimatorPlugin(carbon_factor=factor, emission_threshold=threshold)
    data: Dict[str, Any] = {
        "energy_usage_watts": watts,
        "runtime_hours": hours,
    }
    if device is not None:
        data["device_type"] = device

    try:
        out = plugin.transform(data)
    except ValueError as e:
        # Report validation errors in a stable JSON shape
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return

    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
