import json
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

class MissingMeasurementChecks(unittest.TestCase):
    def test_notebooks_preserve_unknown_measurements(self):
        # Below cutoff + missing counterpart can still establish IFR.
        # Above cutoff + missing counterpart cannot establish normal conditions.
        samples = pd.DataFrame({
            "visibility_m": [np.nan, 1000, 10000, 10000],
            "ceiling_m": [np.nan, np.nan, np.nan, 1000],
            "wind_speed_mps": [np.nan, 0, 15, 1],
            "precipitation_1hr_mm": [np.nan, 0, 10, np.nan],
            "precipitation_trace": [np.nan, 0, 0, 1],
        })
        flags = ["thunderstorm_reported", "snow_reported", "freezing_precip_reported",
                 "ice_pellets_reported", "fog_reported", "rain_reported",
                 "drizzle_reported", "mist_reported"]
        for flag in flags:
            samples[flag] = np.nan
        for name in ["Monthly_Rates_and_Regression.ipynb", "Medians_and_Data_Checks.ipynb"]:
            with self.subTest(notebook=name):
                notebook = json.loads((ROOT / name).read_text())
                source = "".join(notebook["cells"][1]["source"])
                source = source[source.index("# Code-based"):source.index("print(f")]
                namespace = {"df": samples.copy(), "np": np}
                exec(compile(source, name, "exec"), namespace)
                result = namespace["df"]
                self.assertTrue(result.loc[0, ["heavy_rain", "ifr", "strong_wind"]].isna().all())
                self.assertEqual(result.loc[1, "ifr"], 1)
                self.assertTrue(pd.isna(result.loc[2, "ifr"]))
                self.assertEqual(result.loc[3, "ifr"], 0)
                if "low_visibility" in result:
                    self.assertTrue(pd.isna(result.loc[0, "low_visibility"]))
                    self.assertEqual(result.loc[1, "low_visibility"], 1)
                    self.assertTrue(pd.isna(result.loc[1, "low_ceiling"]))
                    self.assertEqual(result.loc[3, "low_ceiling"], 0)
                self.assertEqual(result.loc[1, "heavy_rain"], 0)
                self.assertEqual(result.loc[2, "heavy_rain"], 1)
                self.assertEqual(result.loc[3, "heavy_rain"], 0)
                self.assertTrue(pd.isna(result.loc[3, "precipitation_1hr_mm"]))
                pd.testing.assert_frame_equal(result[flags], samples[flags])
                # Reporting indicators have a separate, explicit interpretation.
                self.assertTrue(result["rain"].eq(0).all())

    def test_source_comparisons_catch_small_mismatches(self):
        notebook = json.loads((ROOT / "Medians_and_Data_Checks.ipynb").read_text())
        source = "".join(notebook["cells"][-1]["source"])
        helper = source[source.index("def same_value("):source.index("\nchecks = []")]
        namespace = {"pd": pd, "np": np}
        exec(helper, namespace)
        same = namespace["same_value"]
        self.assertFalse(same("72327013897", "72327013898"))
        self.assertFalse(same("10000", "10000.01"))
        self.assertTrue(same("10.0", 10))
        self.assertTrue(same("", np.nan))
        self.assertFalse(same("", 0))
