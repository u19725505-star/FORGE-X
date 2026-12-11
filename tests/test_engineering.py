import math
import unittest
from forge_x.engineering import calculate

class TestEngineering(unittest.TestCase):
    def test_structural(self):
        r=calculate("structural","axial_stress",{"force_n":120000,"area_m2":.0006})
        self.assertAlmostEqual(r["results_si"]["stress_mpa"],200)
        self.assertEqual(r["arithmetic_check"]["status"],"CONSISTENT")
        self.assertEqual(r["engineering_review"],"REQUIRED")
    def test_civil(self):
        self.assertAlmostEqual(calculate("civil","flow_rate",{"volume_m3":12,"time_s":60})["results_si"]["flow_rate_m3_s"],.2)
    def test_electrical(self):
        r=calculate("electrical","ohms_law",{"voltage_v":12,"resistance_ohm":6})
        self.assertAlmostEqual(r["results_si"]["current_a"],2)
        self.assertAlmostEqual(r["results_si"]["power_w"],24)
    def test_mechanical(self):
        self.assertAlmostEqual(calculate("mechanical","kinetic_energy",{"mass_kg":10,"velocity_m_s":3})["results_si"]["kinetic_energy_j"],45)
    def test_invalid(self):
        for args in [("structural","axial_stress",{"force_n":1,"area_m2":0}),("mechanical","kinetic_energy",{"mass_kg":math.nan,"velocity_m_s":1}),("civil","unknown",{}),("structural","axial_stress",{"force_n":10**1000,"area_m2":1}),("mechanical","kinetic_energy",{"mass_kg":1e308,"velocity_m_s":1e308})]:
            with self.assertRaises(ValueError): calculate(*args)

if __name__=="__main__": unittest.main()
