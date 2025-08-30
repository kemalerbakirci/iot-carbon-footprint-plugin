import unittest
from carbon_estimator import CarbonFootprintEstimatorPlugin

class TestCarbonFootprintEstimatorPlugin(unittest.TestCase):
    """Unit tests for CarbonFootprintEstimatorPlugin."""

    def setUp(self):
        """Set up a default plugin instance for tests."""
        self.plugin = CarbonFootprintEstimatorPlugin()

    def test_low_emissions(self):
        """Test low emissions case."""
        data = {'device_type': 'temperature_sensor', 'energy_usage_watts': 5.0, 'runtime_hours': 1.0}
        transformed = self.plugin.transform(data)
        self.assertEqual(transformed['carbon_emissions_kg'], 0.0021)  # 5*1/1000*0.429 ≈ 0.002145 → 0.0021
        self.assertFalse(transformed['high_emission_flag'])
        self.assertNotIn('optimization_suggestion', transformed)

    def test_high_emissions(self):
        """Test high emissions with flag and suggestion."""
        data = {'device_type': 'smart_camera', 'energy_usage_watts': 10.0, 'runtime_hours': 500.0}
        transformed = self.plugin.transform(data)
        self.assertEqual(transformed['carbon_emissions_kg'], 2.145)  # 10*500/1000*0.429 = 2.145
        self.assertTrue(transformed['high_emission_flag'])
        self.assertIn('optimization_suggestion', transformed)
        self.assertIn('High emissions (2.145 kg CO₂)', transformed['optimization_suggestion'])

    def test_missing_keys(self):
        """Test error on missing required keys."""
        data = {'device_type': 'unknown'}
        with self.assertRaises(ValueError) as cm:
            self.plugin.transform(data)
        self.assertIn("Missing required keys", str(cm.exception))

    def test_invalid_types(self):
        """Test error on invalid value types."""
        data = {'energy_usage_watts': 'five', 'runtime_hours': 1.0}
        with self.assertRaises(ValueError) as cm:
            self.plugin.transform(data)
        self.assertIn("must be numbers", str(cm.exception))

    def test_negative_values(self):
        """Test error on negative values."""
        data = {'energy_usage_watts': -5.0, 'runtime_hours': 1.0}
        with self.assertRaises(ValueError) as cm:
            self.plugin.transform(data)
        self.assertIn("must be non-negative", str(cm.exception))

    def test_custom_configuration(self):
        """Test with custom carbon factor and threshold."""
        custom_plugin = CarbonFootprintEstimatorPlugin(carbon_factor=0.5, emission_threshold=3.0)
        data = {'energy_usage_watts': 10.0, 'runtime_hours': 500.0}
        transformed = custom_plugin.transform(data)
        self.assertEqual(transformed['carbon_emissions_kg'], 2.5)  # 10*500/1000*0.5 = 2.5
        self.assertFalse(transformed['high_emission_flag'])  # 2.5 < 3.0

    def test_init_invalid_factors(self):
        """Test errors on invalid init parameters."""
        with self.assertRaises(ValueError):
            CarbonFootprintEstimatorPlugin(carbon_factor=0)
        with self.assertRaises(ValueError):
            CarbonFootprintEstimatorPlugin(emission_threshold=-1.0)

if __name__ == '__main__':
    unittest.main()