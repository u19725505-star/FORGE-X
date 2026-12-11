# Copyright 2026 FORGE-X contributors.
# Licensed under the Apache License, Version 2.0.
# See the repository LICENSE file for the full license text.
import unittest
import forge_x_engine as engine
import forge_x_runtime as runtime

class EngineTests(unittest.TestCase):
    def test_unit_conversion_and_dimensions(self):
        r=engine.calculate("structural","axial_stress",{
            "force":{"value":100,"unit":"kN"},
            "area":{"value":500,"unit":"cm2"}})
        self.assertAlmostEqual(r["result"],2_000_000.0)
        self.assertEqual(r["unit"],"Pa")
        self.assertEqual(r["verification_status"],"NUMERICALLY_CONSISTENT")
        self.assertFalse(r["engineering_signoff"])

    def test_all_four_disciplines(self):
        cases=[
            ("structural","axial_strain",{"change_length":{"value":2,"unit":"mm"},"original_length":{"value":2,"unit":"m"}},0.001),
            ("structural","hookes_law_stress",{"elastic_modulus":{"value":200,"unit":"GPa"},"strain":0.001},200_000_000),
            ("civil","rectangular_area",{"length":{"value":10,"unit":"ft"},"width":3},9.144),
            ("civil","prismatic_volume",{"area":2,"depth":3},6),
            ("civil","discharge",{"volume":{"value":100,"unit":"L"},"time":{"value":2,"unit":"min"}},0.0008333333333333334),
            ("electrical","ohms_law_current",{"voltage":12,"resistance":4},3),
            ("electrical","electrical_power",{"voltage":12,"current":2},24),
            ("electrical","series_resistance",{"resistances":[2,{"value":3,"unit":"ohm"}]},5),
            ("mechanical","newtons_second_law",{"mass":5,"acceleration":3},15),
            ("mechanical","kinetic_energy",{"mass":2,"velocity":3},9),
            ("mechanical","mechanical_work",{"force":{"value":1,"unit":"kN"},"distance":2},2000),
        ]
        for discipline,method,inputs,expected in cases:
            with self.subTest(method=method):
                result=engine.calculate(discipline,method,inputs)
                self.assertAlmostEqual(result["result"],expected,places=8)
                self.assertEqual(result["verification_status"],"NUMERICALLY_CONSISTENT")

    def test_dimension_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            engine.calculate("structural","axial_stress",{
                "force":{"value":5,"unit":"kg"},"area":1})

    def test_invalid_physical_inputs_rejected(self):
        bad=[
            ("structural","axial_stress",{"force":1,"area":0}),
            ("civil","discharge",{"volume":1,"time":0}),
            ("electrical","ohms_law_current",{"voltage":12,"resistance":0}),
            ("mechanical","kinetic_energy",{"mass":True,"velocity":2}),
        ]
        for args in bad:
            with self.subTest(args=args):
                with self.assertRaises((ValueError,TypeError,KeyError)):
                    engine.calculate(*args)

    def test_evidence_requires_observed_exact_excerpt(self):
        engine.begin_task("test evidence","/tmp")
        engine.observe_tool_result(({"name":"read_file","arguments":{"path":"design.txt"}},),{},"Fy = 345 MPa")
        record=engine.record_evidence("E-1","design.txt","Fy = 345 MPa",345,"MPa","structural","SPECIFIED")
        self.assertFalse(record["source_authenticated"])
        self.assertEqual(record["status"],"OBSERVED_NOT_AUTHENTICATED")
        with self.assertRaises(ValueError):
            engine.record_evidence("E-2","other.txt","Fy = 345 MPa",345)
        with self.assertRaises(ValueError):
            engine.record_evidence("E-3","design.txt","Fy = 250 MPa",250)
        engine.end_task("done")

    def test_task_scope_does_not_leak_evidence(self):
        engine.begin_task("first","/tmp")
        engine.observe_tool_result(({"name":"read_file","arguments":{"path":"a.txt"}},),{},"value=1")
        engine.end_task("first done")
        engine.begin_task("second","/tmp")
        with self.assertRaises(ValueError):
            engine.record_evidence("E-4","a.txt","value=1",1)
        engine.end_task("second done")

    def test_tools_are_registered(self):
        tools=runtime.merge_tools([])
        names={x["function"]["name"] for x in tools}
        self.assertIn("forge_x_calculate",names)
        self.assertIn("forge_x_record_evidence",names)


    def test_quantity_algebra_and_imperial_units(self):
        one_m=engine.Quantity.parse({"value":1,"unit":"m"},"m")
        one_hundred_cm=engine.Quantity.parse({"value":100,"unit":"cm"},"m")
        self.assertAlmostEqual((one_m+one_hundred_cm).to("m"),2.0)
        self.assertAlmostEqual((one_m*one_hundred_cm).to("m2"),1.0)
        with self.assertRaises(ValueError):
            _=one_m+engine.Quantity.parse({"value":1,"unit":"kg"},"kg")
        imperial=engine.calculate("structural","axial_stress",{
            "force":{"value":10,"unit":"kip"},"area":{"value":10,"unit":"in2"}})
        stress=engine.Quantity.parse({"value":imperial["result"],"unit":"Pa"},"Pa")
        self.assertAlmostEqual(stress.to("psi"),1000.0,places=6)

    def test_evidence_dependency_invalidation_blocks_reuse(self):
        engine.begin_task("dependency test","/tmp")
        engine.observe_tool_result(({"name":"read_file","arguments":{"path":"basis.txt"}},),{},"Fy = 50 ksi")
        engine.record_evidence("E-FY","basis.txt","Fy = 50 ksi",50,"ksi","structural","SPECIFIED")
        result=engine.calculate("structural","axial_stress",{
            "force":{"value":10,"unit":"kip"},"area":{"value":10,"unit":"in2"}},["E-FY"])
        self.assertEqual(result["evidence_ids"],["E-FY"])
        invalidated=engine.invalidate_evidence("E-FY","source superseded")
        self.assertIn(result["calculation_id"],invalidated["invalidated"])
        with self.assertRaises(ValueError):
            engine.calculate("structural","axial_stress",{
                "force":{"value":10,"unit":"kip"},"area":{"value":10,"unit":"in2"}},["E-FY"])
        engine.end_task("done")

if __name__=="__main__":
    unittest.main()
