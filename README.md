# IoT Carbon Footprint Plugin

[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
![Dependencies](https://img.shields.io/badge/deps-0-brightgreen)
![Tests](https://img.shields.io/badge/tests-unittest-6DAA2C)

Estimate CO₂ emissions from IoT device telemetry using a simple, dependency‑free Python plugin you can drop into any pipeline.

## Why

As IoT deployments scale, understanding the carbon impact of device operation matters. This plugin turns common telemetry (power in watts and runtime in hours) into actionable sustainability signals with a configurable carbon intensity factor.

## Features

- Plugin interface with a single `transform(data)` method
- Configurable carbon intensity (kg CO₂/kWh) and high‑emission threshold
- Pure Python, zero dependencies, type‑hinted
- Clear validation and helpful errors
- Optional optimization suggestions when emissions exceed the threshold
- Unit tests cover happy paths and edge cases

## Installation

No installation required. Copy `carbon_estimator.py` into your project, or import it directly if using this repo as a submodule.

## Quick start

```python
from carbon_estimator import CarbonFootprintEstimatorPlugin

plugin = CarbonFootprintEstimatorPlugin()  # carbon_factor=0.429 kg/kWh, emission_threshold=1.0 kg

record = {
	"device_type": "temperature_sensor",
	"energy_usage_watts": 12.0,

## CLI usage

Run the command-line interface for quick checks from the terminal. Output is JSON.

Flag-based examples:

```bash
python3 cli.py --watts 5 --hours 1 --device temperature_sensor
python3 cli.py --watts 10 --hours 500 --device smart_camera
```

Custom configuration (factor and threshold):

```bash
python3 cli.py --watts 10 --hours 500 --factor 0.5 --threshold 3.0
```

Interactive mode (prompts for values):

```bash
python3 cli.py
```

Tip: pretty-print or filter with jq:

```bash
python3 cli.py --watts 10 --hours 500 | jq
```
	"runtime_hours": 3.5,
}

print(plugin.transform(record))
# {
#   'device_type': 'temperature_sensor',
#   'energy_usage_watts': 12.0,
#   'runtime_hours': 3.5,
#   'carbon_emissions_kg': 0.0180,
#   'high_emission_flag': False
# }
```

## Configuration

```python
CarbonFootprintEstimatorPlugin(
	carbon_factor: float = 0.429,      # kg CO₂ per kWh (2025 global avg projection)
	emission_threshold: float = 1.0,   # kg CO₂ threshold for flagging
)
```

- `carbon_factor` must be positive.
- `emission_threshold` must be positive.

## How it works

- Formula: `energy_kwh = energy_usage_watts * runtime_hours / 1000`
- Emissions (kg CO₂): `energy_kwh * carbon_factor`
- Values are rounded to 4 decimals for reporting.
- Records exceeding the threshold are flagged and annotated with a suggestion.

## Data schema

Input (required):
- `energy_usage_watts`: number (≥ 0)
- `runtime_hours`: number (≥ 0)

Input (optional):
- `device_type`: string (used to personalize the suggestion message)

Output (added):
- `carbon_emissions_kg`: float (rounded to 4 decimals)
- `high_emission_flag`: bool
- `optimization_suggestion`: string (present only when flagged)

## Errors and validation

- Missing required keys → `ValueError("Missing required keys: {...}")`
- Non‑numeric values → `ValueError("... must be numbers")`
- Negative values → `ValueError("... must be non-negative")`
- Invalid configuration (≤ 0) → `ValueError`

## Architecture

- `IoTPlugin` is a small abstract base class that defines the plugin contract: `transform(data) -> dict`.
- `CarbonFootprintEstimatorPlugin` implements the contract and augments records in place, making it easy to compose within streaming or batch pipelines.

## Testing

Run the unit tests with Python’s built‑in test runner:

```bash
python3 test.py
```

The suite covers low/high emissions, missing keys, invalid types, negative values, custom configuration, and invalid constructor parameters.

## Extensibility ideas

- Region/grid‑specific carbon factors (static map or live API)
- Device profiles to override factors or tailor suggestions
- Batch helpers for lists/streams of records
- Optional logging for auditability
- Packaging (pyproject.toml) and CI (GitHub Actions) with badges for build and coverage

## License

MIT — see [LICENSE](./LICENSE).

## References

- International Energy Agency (IEA): Global CO₂ emissions intensity trends and projections. See https://www.iea.org/ for the latest reports.

