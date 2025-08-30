from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class IoTPlugin(ABC):
    """Abstract base class for IoT plugins."""
    @abstractmethod
    def transform(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass

class CarbonFootprintEstimatorPlugin(IoTPlugin):
    """
    Plugin for estimating carbon emissions in IoT data pipelines.

    This class calculates CO₂ emissions based on energy usage and runtime,
    using a configurable carbon intensity factor. It adds keys to the data dict:
    - 'carbon_emissions_kg': Estimated emissions in kg CO₂ (rounded to 4 decimals).
    - 'high_emission_flag': Boolean flag for high emissions.
    - 'optimization_suggestion': String suggestion if flagged (optional).

    Formula: emissions = (watts * hours / 1000) * carbon_factor

    Attributes:
        carbon_factor (float): CO₂ intensity in kg/kWh (default: 0.429, 2025 IEA global avg projection).
        emission_threshold (float): Threshold for high-emission flagging in kg CO₂ (default: 1.0).

    Raises:
        ValueError: If required keys are missing or values are invalid (non-positive).
    """

    def __init__(
        self,
        carbon_factor: float = 0.429,  # 2025 projection: ~429 g/kWh from IEA (decline from 445 g/kWh in 2024)
        emission_threshold: float = 1.0,
    ) -> None:
        """
        Initialize the plugin with optional custom factors.

        Args:
            carbon_factor: Global CO₂ intensity (kg/kWh). Must be positive.
            emission_threshold: Emission flag threshold (kg CO₂). Must be positive.

        Raises:
            ValueError: If factors are non-positive.
        """
        if carbon_factor <= 0:
            raise ValueError("carbon_factor must be positive")
        if emission_threshold <= 0:
            raise ValueError("emission_threshold must be positive")
        self.carbon_factor = carbon_factor
        self.emission_threshold = emission_threshold

    def transform(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform the input data by adding carbon emission estimates.

        Args:
            data: Input dictionary with at least 'energy_usage_watts' (float) and 'runtime_hours' (float).
                  'device_type' (str) is optional for suggestions.

        Returns:
            Augmented data dict with emission keys.

        Raises:
            ValueError: If required keys missing or invalid values.
        """
        required_keys = {'energy_usage_watts', 'runtime_hours'}
        if not required_keys.issubset(data):
            raise ValueError(f"Missing required keys: {required_keys - set(data)}")

        watts = data['energy_usage_watts']
        hours = data['runtime_hours']

        if not (isinstance(watts, (int, float)) and isinstance(hours, (int, float))):
            raise ValueError("energy_usage_watts and runtime_hours must be numbers")
        if watts < 0 or hours < 0:
            raise ValueError("energy_usage_watts and runtime_hours must be non-negative")

        energy_kwh = watts * hours / 1000.0
        emissions = energy_kwh * self.carbon_factor
        data['carbon_emissions_kg'] = round(emissions, 4)

        data['high_emission_flag'] = emissions > self.emission_threshold
        if data['high_emission_flag']:
            device_type = data.get('device_type', 'device')
            data['optimization_suggestion'] = (
                f"High emissions ({data['carbon_emissions_kg']} kg CO₂) detected for {device_type}. "
                "Recommendations: Reduce runtime, optimize energy efficiency, or integrate renewable sources."
            )

        return data