"""Import regressions for aliases and fixtures stored with Date as the index."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import pandas as pd

from test_rating_math import model


class ResultsImportTests(unittest.TestCase):
    def fixture(self, date="2026-08-15", home="York City", away="Bristol Rovers"):
        frame = pd.DataFrame([dict(
            Date=date, Season="2026/2027", HomeTeam=home, AwayTeam=away,
            Score="3-2", hGoal=3, aGoal=2, Division="EFL League Two", Tier=4,
            Result="H", Expunged=1,
        )])
        return frame.set_index(pd.to_datetime(frame.pop("Date")))

    def download(self, url, **kwargs):
        rows = "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\n"
        if url.endswith("E3.csv"):
            rows += "15/08/2026,York,Bristol Rvs,3,2,H\n"
            rows += "22/08/2026,Rotherham,York,1,1,D\n"
            # The same incoming fixture should not be added twice either.
            rows += "22/08/2026,Rotherham,York,1,1,D\n"
        return Mock(text=rows)

    def test_primary_normalizes_new_and_existing_fixtures_and_is_idempotent(self):
        for name in ["York", "York City"]:
            with self.subTest(stored_name=name), patch.object(model.requests, "get", side_effect=self.download):
                updated, count, failed = model.append_latest_matches(2026, self.fixture(home=name))
                self.assertEqual(count, 1)
                self.assertFalse(failed)
                self.assertEqual(len(updated), 2)
                self.assertEqual(updated.HomeTeam.tolist(), ["York City", "Rotherham United"])
                self.assertEqual(updated.AwayTeam.tolist(), ["Bristol Rovers", "York City"])
                self.assertEqual(updated.Expunged.tolist(), [1, 0])
                repeated, count, _ = model.append_latest_matches(2026, updated)
                self.assertEqual(count, 0)
                pd.testing.assert_frame_equal(updated, repeated)

    def test_same_result_on_different_dates_is_preserved(self):
        fixtures = pd.concat([self.fixture(), self.fixture(date="2026-08-16")])
        empty = Mock(text="Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR\n")
        with patch.object(model.requests, "get", return_value=empty):
            updated, _, _ = model.append_latest_matches(2026, fixtures)
        pd.testing.assert_frame_equal(updated, fixtures)

    def test_aldershot_names_follow_the_season(self):
        rows = pd.DataFrame([
            dict(Date="1992-03-20", Season="1991/1992", HomeTeam="Cardiff City", AwayTeam="Aldershot"),
            dict(Date="2008-08-09", Season="2008/2009", HomeTeam="Accrington Stanley", AwayTeam="Aldershot"),
        ])
        fixed = model.normalize_team_names(rows)
        self.assertEqual(fixed.AwayTeam.tolist(), ["Aldershot", "Aldershot Town"])

    def test_fallback_compares_canonical_names_on_both_sides(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".github").mkdir()
            (Path(tmp) / ".github/tmp_results.xlsx").touch()
            for stored in ["York", "York City"]:
                for incoming in ["York", "York City"]:
                    row = {"Date": str((pd.Timestamp("2026-08-15") - model.EXCEL_EPOCH).days),
                           "Home Team": incoming, "Away Team": "Bristol Rvs", "Tier": "4", "Score": "3-2"}
                    with self.subTest(stored=stored, incoming=incoming), \
                         patch.object(model, "read_scores_sheet_rows", return_value=[row]), \
                         patch.object(model, "load_division_lookup", return_value=[]):
                        added = model.load_tmp_results_matches(tmp, self.fixture(home=stored))
                        self.assertTrue(added.empty)

    def test_final_write_collapses_aliases_but_retains_different_results(self):
        # Exercise the final write independently of deduplication in either feed.
        fixtures = pd.concat([self.fixture(), self.fixture(home="York"),
                              self.fixture(date="2026-08-16")])
        conflicting = self.fixture()
        conflicting.loc[:, ["Score", "hGoal"]] = ["4-2", 4]
        fixtures = pd.concat([fixtures, conflicting])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "results.csv"
            self.fixture().to_csv(path)
            with patch.object(model, "append_latest_matches", return_value=(fixtures, 1, set())):
                model.add_current_season(tmp, "results.csv", 2026)
            actual = pd.read_csv(path)
            self.assertEqual(len(actual), 3)
            self.assertEqual(set(actual.HomeTeam), {"York City"})
            self.assertEqual(actual.Score.tolist(), ["3-2", "4-2", "3-2"])
            # Conflicting scores must still be rejected by the ranking validator.
            with self.assertRaisesRegex(ValueError, "Duplicate fixtures"):
                model.update_rankings(tmp, "results.csv", "ranked.csv", "state.csv")


class ResultsCommandTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        source = Path(__file__).resolve().parents[2] / "League_Results.csv"
        pd.read_csv(source, nrows=3).to_csv(self.root / source.name, index=False)

    def test_rankings_only_command_preserves_results(self):
        original_csv = (self.root / "League_Results.csv").read_bytes()
        with patch.object(sys, "argv", ["football_results.py", "--root-dir", str(self.root), "--rankings-only"]):
            model.main()
        self.assertEqual((self.root / "League_Results.csv").read_bytes(), original_csv)
        self.assertTrue((self.root / ".github/football_model.json").is_file())
        self.assertFalse(list(self.root.rglob("*.sqlite")))
        self.assertFalse(list(self.root.rglob("*.parquet")))

    def test_legacy_results_command_adds_matches_to_both_csvs(self):
        rows = pd.read_csv(self.root / "League_Results.csv")
        new_match = rows.iloc[:1].copy()
        new_match.loc[:, ["Date", "Season", "Division"]] = ["2026-10-31", "2026/2027", "Premier League"]
        updated = pd.concat([rows, new_match], ignore_index=True)
        updated = updated.set_index(pd.to_datetime(updated.pop("Date")))
        with patch.object(sys, "argv", ["football_results.py", "--root-dir", str(self.root)]), patch.object(model, "append_latest_matches", return_value=(updated, 1, set())):
            model.main()
        results = pd.read_csv(self.root / "League_Results.csv")
        ranked = pd.read_csv(self.root / "League_Results_Rankings.csv")
        self.assertEqual(len(results), 4)
        pd.testing.assert_frame_equal(results, ranked[results.columns])

    def test_custom_relative_csv_paths_are_supported(self):
        (self.root / "custom").mkdir()
        (self.root / "League_Results.csv").rename(self.root / "custom/results.csv")
        with patch.object(sys, "argv", ["football_results.py", "--root-dir", str(self.root), "--rankings-only",
                                        "--db-file", "custom/results.csv", "--ranked-file", "custom/ranked.csv",
                                        "--rankings-state", "custom/state.csv"]):
            model.main()
        self.assertTrue((self.root / "custom/ranked.csv").is_file())
        self.assertTrue((self.root / "custom/state.csv.meta.json").is_file())


if __name__ == "__main__":
    unittest.main()
