"""Reduced BBC fixture headers and cup listings from the dates in the examples."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workflows"))
import bbc_match_data as data
import bbc_results as updater


EXAMPLES = json.loads((Path(__file__).parent / "fixtures/bbc_match_examples.json").read_text())
READING, VILLA = EXAMPLES["fixtures"]


def html(blocks):
    return "<script>window.__INITIAL_DATA__=" + json.dumps({"data": dict(enumerate(blocks))}) + ";</script>"


def detail_page(fixture):
    return html([{"name": "live-header", "data": {"sportDataEvent": fixture["header"]}},
                 {"name": "match-lineups", "data": fixture["lineups"]}])


def cups_for(clubs, *fixtures):
    day = fixtures[0]["day"]
    groups = [{"displayLabel": f["group"], "secondaryGroups": [
        {"displayLabel": f["subgroup"], "events": [f["event"]]}]} for f in fixtures]
    page = html([{"name": "sport-data-scores-fixtures", "data": {
        "selectedStartDate": day, "selectedEndDate": day, "eventGroups": groups}}])
    return updater.parse_bbc_day(page, date.fromisoformat(day), clubs)[1]


class FixtureDetailTests(unittest.TestCase):
    def test_scoreless_sides_and_unknown_details(self):
        for goals, expected in [(0, ("-", "-")), (1, ("", ""))]:
            with self.subTest(goals=goals):
                self.assertEqual(data.scorer_fields({"score": goals}, {}), expected)

        for home, away in [(0, 0), (1, 0), (0, 1)]:
            with self.subTest(home=home, away=away):
                row = dict.fromkeys(data.ADDITIONAL_COLUMNS, "") | {"hGoal": home, "aGoal": away}
                # The final score suffices even when there is no fixture detail link.
                row.update(data.detail_updates(row, {}, self.fail))
                for prefix, goals in (("h", home), ("a", away)):
                    value = "" if goals else "-"
                    self.assertEqual((row[prefix + "Scorer"], row[prefix + "ScorerMins"]), (value, value))
                if home == away == 0:
                    row["Attendance"] = "1000"
                    self.assertEqual(data.detail_updates(row, READING["event"], self.fail), {})

    def test_archived_scorer_markers_match_goals(self):
        path = Path(__file__).resolve().parents[2] / data.ADDITIONAL_FILE
        columns = ["hGoal", "aGoal", "hScorer", "aScorer", "hScorerMins", "aScorerMins"]
        archive = pd.read_csv(path, usecols=columns, keep_default_na=False)
        for prefix in ("h", "a"):
            scoreless = archive[prefix + "Goal"].eq(0)
            for field in ("Scorer", "ScorerMins"):
                with self.subTest(column=prefix + field):
                    pd.testing.assert_series_equal(archive[prefix + field].eq("-"), scoreless, check_names=False)

    def test_goal_order_full_names_and_repeat_scorer(self):
        result = data.fixture_details(detail_page(VILLA), VILLA["event"])
        self.assertEqual(result["aScorer"], "Jean-Philippe Mateta;Yéremy Jesús Pino Santos;Jean-Philippe Mateta")
        self.assertEqual(result["aScorerMins"], "13;35;42")
        self.assertEqual(result["Attendance"], "36212")

    def test_stoppage_time_and_own_goal_on_benefiting_side(self):
        result = data.fixture_details(detail_page(READING), READING["event"])
        self.assertEqual(result["aScorer"], "Brandon Alex Graham Hanlan;James Tyrrell Reid OG")
        self.assertEqual(result["aScorerMins"], "81;90+4")

    def test_fixture_identity_score_and_absent_attendance(self):
        fixture = deepcopy(READING)
        fixture["header"]["attendance"] = {}
        self.assertEqual(data.fixture_details(detail_page(fixture), READING["event"])["Attendance"], "")
        for field in ("score", "fullName"):
            wrong = deepcopy(fixture)
            wrong["header"]["home"][field] = "99"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "disagrees"):
                data.fixture_details(detail_page(wrong), READING["event"])
        fixture["header"]["urn"] = "different-game"
        with self.assertRaisesRegex(ValueError, "disagrees"):
            data.fixture_details(detail_page(fixture), READING["event"])

    def test_retry_missing_attendance_without_replacing_existing_names(self):
        event = READING["event"]
        day = date.fromisoformat(event["date"]["isoDate"])
        base = updater.result_row(day, 2026, 3, "Reading", "Doncaster Rovers", event["home"]["score"], event["away"]["score"])
        canonical = pd.DataFrame([base])
        fixtures = canonical.assign(event=[event])
        old = dict.fromkeys(data.ADDITIONAL_COLUMNS, "") | {k: str(v) for k, v in base.items()}
        old.update(hScorer="Existing name", hScorerMins="20", Expunged="1")
        canonical["Expunged"] = 1
        existing = pd.DataFrame([old], columns=data.ADDITIONAL_COLUMNS)
        result, added, refreshed = data.update_additional(existing, canonical, fixtures, lambda url: detail_page(READING))
        self.assertEqual((added, refreshed), (0, 1))
        row = result.iloc[0]
        self.assertEqual((row.hScorer, row.Attendance, row.Expunged), ("Existing name", "8012", "1"))
        again, added, refreshed = data.update_additional(result, canonical, fixtures, lambda url: self.fail("Unnecessary download"))
        pd.testing.assert_frame_equal(result, again)
        self.assertEqual((added, refreshed), (0, 0))


class CupTests(unittest.TestCase):
    def test_former_league_members_and_dissolved_clubs_with_modern_namesakes(self):
        clubs = {"Gateshead", "Southport", "Aldershot Town"}
        history = pd.DataFrame([("Gateshead", "1930-06-19", "1973"), ("Southport", "1881-01-01", ""),
                                ("Aldershot Town", "1992-04-22", "")], columns=["Team", "StartDate", "EndDate"])
        self.assertEqual(data.eligible_clubs(clubs, history, date(2026, 12, 1)), {"Southport", "Aldershot Town"})
        self.assertEqual(data.eligible_clubs(clubs, history, date(1973, 12, 1)), {"Southport", "Gateshead"})


    def test_domestic_round_extra_time_and_shootouts(self):
        pens, extra, _, _, group = EXAMPLES["cups"][:5]
        home = lambda f: cups_for({f["event"]["home"]["fullName"]}, f).iloc[0]
        p, e, g = map(home, (pens, extra, group))
        self.assertEqual((p.Round, p.Score, p.Result, p.hPen, p.aPen, p.ExtraTime), ("2nd Round", "2-2", "D", "3", "5", "yes"))
        self.assertEqual((e.Score, e.Result, e.ExtraTime, e.hPen), ("3-2", "H", "yes", ""))
        self.assertEqual((g.Competition, g.Round, g.Stage, g.ExtraTime, g.hPen), ("EFL Trophy", "Group Stage", "Northern Group E", "", "4"))

    def test_european_away_club_and_unrelated_match(self):
        foreign, eligible = EXAMPLES["cups"][2:4]
        rows = cups_for({"Manchester City"}, foreign, eligible)
        self.assertEqual(list(rows.HomeTeam), ["Barcelona"])
        self.assertEqual(rows.iloc[0].Round, "League Stage")
        unfinished = deepcopy(eligible)
        unfinished["event"]["status"] = "MidEvent"
        self.assertTrue(cups_for({"Manchester City"}, unfinished).empty)

    def test_leg_aggregate_and_replay(self):
        leg, replay = EXAMPLES["cups"][-2:]
        row = cups_for({"Arsenal"}, leg).iloc[0]
        self.assertEqual((row.Leg, row.Score, row.Round), ("2", "1-0", "Semi-finals"))
        row = cups_for({"Hull City"}, replay).iloc[0]
        self.assertEqual((row.Round, row.ReplayNum), ("3rd Round", "1"))

    def test_overlap_is_idempotent_and_conflicting_score_rejected(self):
        fixture = EXAMPLES["cups"][0]
        rows = cups_for({"Port Vale"}, fixture)
        empty = rows.iloc[:0]
        added, n = data.reconcile_cups(empty, pd.concat([rows, rows]))
        self.assertEqual(n, 1)
        same, n = data.reconcile_cups(added, rows)
        self.assertEqual(n, 0)
        pd.testing.assert_frame_equal(added, same)
        with self.assertRaisesRegex(ValueError, "disagrees"):
            data.reconcile_cups(added, rows.assign(hPen="4"))


class NightlyBackfillTests(unittest.TestCase):
    def test_existing_result_gets_detail_and_cup_is_imported_once(self):
        day = date(2026, 12, 5)
        cup = EXAMPLES["cups"][0]
        page = html([{"name": "sport-data-scores-fixtures", "data": {
            "selectedStartDate": day.isoformat(), "selectedEndDate": day.isoformat(),
            "eventGroups": [{"displayLabel": "Premier League", "secondaryGroups": [
                {"displayLabel": "", "events": [VILLA["event"]]}]},
                {"displayLabel": cup["group"], "secondaryGroups": [
                    {"displayLabel": cup["subgroup"], "events": [cup["event"]]}]}]}}])
        def download(session, url):
            if url.endswith(day.isoformat()):
                return page
            self.assertEqual(url, data.fixture_url(VILLA["event"]))
            return detail_page(VILLA)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            results = updater.parse_bbc_results(page, day)
            results.to_csv(root / updater.RESULTS_FILE, index=False)
            pd.DataFrame(columns=data.ADDITIONAL_COLUMNS).to_csv(root / data.ADDITIONAL_FILE, index=False)
            pd.DataFrame(columns=data.CUP_COLUMNS).to_csv(root / data.CUP_FILE, index=False)
            pd.DataFrame({"Team": ["Port Vale"]}).to_csv(root / data.CLUB_FILE, index=False)
            pd.DataFrame(columns=["Team", "StartDate", "EndDate"]).to_csv(root / data.HISTORY_FILE, index=False)
            def snapshot():
                return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            before = snapshot()
            with patch.object(updater, "download_text", side_effect=[page, detail_page(READING)]):
                with self.assertRaisesRegex(ValueError, "disagrees"):
                    updater.update_bbc_results(root, day, day)
            self.assertEqual(before, snapshot())
            with patch.object(updater, "download_text", side_effect=download):
                _, added = updater.update_bbc_results(root, day, day)
            self.assertEqual(added, 0)
            self.assertEqual((root / updater.RESULTS_FILE).read_bytes(), before[Path(updater.RESULTS_FILE)])
            stored = data.read_dataset(root / data.ADDITIONAL_FILE, data.ADDITIONAL_COLUMNS).iloc[0]
            self.assertEqual((stored.Attendance, stored.aScorerMins), ("36212", "13;35;42"))
            self.assertEqual(data.read_dataset(root / data.CUP_FILE, data.CUP_COLUMNS).iloc[0].Round, "2nd Round")
            once = snapshot()
            with patch.object(updater, "download_text", return_value=page) as get:
                updater.update_bbc_results(root, day, day)
            self.assertEqual(get.call_count, 1)
            self.assertEqual(once, snapshot())
