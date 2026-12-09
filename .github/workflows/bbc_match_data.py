"""BBC fixture details and domestic/international men's cup results."""
import json
import re
from urllib.parse import urlsplit

import pandas as pd

import football_results as model


ADDITIONAL_FILE = "League_Results_Additional.csv"
CUP_FILE = "Cup_Results.csv"
CLUB_FILE = "Club_League_Participation.csv"
HISTORY_FILE = "Club_Name_History.csv"
NO_GOALS = "-"
ADDITIONAL_COLUMNS = ("Date Season HomeTeam AwayTeam Score hGoal hScorer hScorerMins "
                      "aGoal aScorer aScorerMins Division Tier Result Attendance Expunged").split()
CUP_COLUMNS = ("Date Season HomeTeam AwayTeam Score hGoal aGoal ExtraTime hPen aPen "
               "Competition Round Stage Leg ReplayNum Result").split()
MATCH_KEY = ["Date", "HomeTeam", "AwayTeam"]
CUP_KEY = ["Date", "Competition", "HomeTeam", "AwayTeam"]
# BBC display labels mapped to competition names in the database.
CUPS = {name: name for name in (
    "FA Cup", "FA Trophy", "FA Vase", "National League Cup", "Welsh Cup", "Welsh League Cup",
    "Scottish Challenge Cup", "UEFA Champions League", "UEFA Europa League", "UEFA Conference League",
    "UEFA Super Cup", "FIFA Club World Cup", "FIFA Intercontinental Cup",
)}
CUPS.update({
    "English League Cup": "Football League Cup", "English Football League Trophy": "EFL Trophy",
    "English Community Shield": "FA Community Shield", "English FA Trophy": "FA Trophy",
    "English FA Vase": "FA Vase",
})


def bbc_blocks(html):
    marker = re.search(r"window\.__INITIAL_DATA__\s*=\s*", html)
    if not marker:
        raise ValueError("Missing window.__INITIAL_DATA__")
    state, _ = json.JSONDecoder().raw_decode(html[marker.end():])
    if isinstance(state, str):
        state = json.loads(state)
    return list(state["data"].values())


def fixture_url(event):
    link = event.get("onwardJourneyLink")
    if not link:
        return None
    url = urlsplit(link)
    if ((url.scheme and url.scheme != "https") or url.netloc not in ("", "www.bbc.co.uk", "www.bbc.com")
            or not url.path.startswith("/sport/football/")):
        raise ValueError(f"Unexpected BBC fixture link: {link}")
    return "https://www.bbc.co.uk" + url.path


def goal_count(value):
    if not re.fullmatch(r"[0-9]+", str(value)):
        raise ValueError(f"Invalid goal count: {value!r}")
    return int(value)


def scorer_fields(team, names):
    goals = []
    for player in team.get("actions", []):
        if player["actionType"] != "goal":
            continue
        for action in player["actions"]:
            minute = action["timeLabel"]["value"].replace("'", "").replace("’", "").strip()
            match = re.fullmatch(r"(\d+)(?:\+(\d+))?", minute)
            if not match:
                raise ValueError(f"Invalid BBC goal minute: {minute!r}")
            name = names.get(player.get("playerUrn")) or player["playerName"]
            if action["type"] == "Own Goal":
                name += " OG"
            goals.append(((int(match[1]), int(match[2] or 0)), name, minute))
    # The BBC groups goals by player. Sort before splitting into aligned columns.
    goals.sort(key=lambda goal: goal[0])
    score = goal_count(team["score"])
    if len(goals) > score:
        raise ValueError("BBC credited more goals than the final score")
    if score == 0:
        return NO_GOALS, NO_GOALS
    return ";".join(g[1] for g in goals), ";".join(g[2] for g in goals)


def fixture_details(html, event):
    blocks = bbc_blocks(html)
    headers = [b["data"]["sportDataEvent"] for b in blocks if b.get("name") == "live-header"]
    if len(headers) != 1:
        raise ValueError("Expected one BBC fixture header")
    header = headers[0]
    if (header["urn"] != event["urn"] or header["status"] != "PostEvent"
            or header["periodLabel"]["value"] != "FT"
            or any(header[side]["fullName"] != event[side]["fullName"]
                   or goal_count(header[side]["score"]) != goal_count(event[side]["score"])
                   for side in ("home", "away"))):
        raise ValueError(f"BBC fixture header disagrees with listing: {event['urn']}")
    names = {}
    for block in blocks:
        if block.get("name") == "match-lineups":
            for side in ("homeTeam", "awayTeam"):
                for players in block["data"][side].get("players", {}).values():
                    for player in players:
                        name = player["name"]
                        full = " ".join(filter(None, (name.get("first"), name.get("last"))))
                        if full:
                            names[player["urn"]] = full
    attendance = (header.get("attendance") or {}).get("value")
    details = {"Attendance": "" if attendance is None else str(goal_count(str(attendance).replace(",", "")))}
    for side, prefix in (("home", "h"), ("away", "a")):
        details[prefix + "Scorer"], details[prefix + "ScorerMins"] = scorer_fields(header[side], names)
    return details


def cup_row(event, day, season, competition, subgroup):
    period = event["periodLabel"]["value"]
    if event["status"] != "PostEvent" or period not in {"FT", "AET", "PENS"}:
        return None
    if event["statusComment"]["value"] != period:
        return None
    if event["date"]["isoDate"] != day.isoformat():
        raise ValueError("Cup fixture date disagrees with listing")
    home, away = event["home"], event["away"]
    h, a = goal_count(home["score"]), goal_count(away["score"])
    hs, aws = home.get("runningScores", {}), away.get("runningScores", {})
    extra = period == "AET" or "extratime" in hs or "extratime" in aws
    if extra and (goal_count(hs["extratime"]), goal_count(aws["extratime"])) != (h, a):
        raise ValueError("Cup extra-time scores disagree with final score")
    hp = ap = ""
    if period == "PENS":
        hp, ap = (str(goal_count(s["penaltyShootout"])) for s in (hs, aws))
    stage = (event.get("stage") or {}).get("name", "")
    round_name = stage or subgroup
    if not round_name and competition in {"FA Community Shield", "UEFA Super Cup"}:
        round_name = "Final"
    if not round_name:
        raise ValueError(f"Missing BBC round for {competition}: {home['fullName']} v {away['fullName']}")
    replay = bool(re.search(r"\breplays?$", round_name, re.I))
    if replay:
        round_name = re.sub(r"\s+replays?$", "", round_name, flags=re.I)
    # The expanded summer Club World Cup is filed with the season just ended.
    if competition == "FIFA Club World Cup" and day.month == 7:
        season = day.year - 1
    return dict(zip(CUP_COLUMNS, [
        day.isoformat(), f"{season}/{season + 1}", home["fullName"], away["fullName"],
        f"{h}-{a}", str(h), str(a), "yes" if extra else "", hp, ap, competition,
        round_name, subgroup if stage and subgroup != stage else "",
        str(event.get("multiLeg", {}).get("leg", "")), "1" if replay else "", model.determine_match_result(h, a),
    ]))


def read_dataset(path, columns):
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(frame.columns) != columns:
        raise ValueError(f"Unexpected columns in {path.name}: {list(frame.columns)}")
    return frame


def eligible_clubs(clubs, history, day):
    # A modern namesake can share a BBC label with a dissolved league club.
    # Former league clubs still competing outside the top four tiers qualify.
    stamp = day.isoformat()
    end = history.EndDate.where(history.EndDate.str.len() != 4, history.EndDate + "-12-31")
    active = history[history.StartDate.le(stamp) & (end.eq("") | end.ge(stamp))]
    return clubs.intersection(active.Team) | clubs.difference(history.Team)


def reconcile_cups(existing, incoming):
    if incoming.empty:
        return existing, 0
    known = model.normalize_team_names(existing[existing.Date.isin(incoming.Date)])
    fixtures = {tuple(r[c] for c in CUP_KEY): r for r in known.to_dict("records")}
    additions = []
    for row in incoming.to_dict("records"):
        key = tuple(row[c] for c in CUP_KEY)
        previous = fixtures.get(key)
        if previous is None:
            # One team cannot play two opponents in the same cup on the same day.
            if any(k[:2] == key[:2] and set(k[2:]).intersection(key[2:]) for k in fixtures):
                raise ValueError(f"Cup fixture conflicts with an existing opponent: {key}")
            additions.append(row)
            fixtures[key] = row
        elif any(previous[c] != row[c] for c in ("Score", "hPen", "aPen")):
            raise ValueError(f"Cup result disagrees with existing fixture: {key}")
    if not additions:
        return existing, 0
    return pd.concat([existing, pd.DataFrame(additions, columns=CUP_COLUMNS)], ignore_index=True), len(additions)


def side_complete(row, prefix):
    goals = int(row[prefix + "Goal"])
    fields = (row[prefix + "Scorer"], row[prefix + "ScorerMins"])
    if goals == 0:
        return fields == (NO_GOALS, NO_GOALS)
    return all(len([s for s in field.split(";") if s not in ("", NO_GOALS)]) == goals
               for field in fields)


def detail_updates(row, event, download):
    changes = {}
    missing = []
    for prefix in ("h", "a"):
        if side_complete(row, prefix):
            continue
        if int(row[prefix + "Goal"]) == 0:
            changes[prefix + "Scorer"] = changes[prefix + "ScorerMins"] = NO_GOALS
        else:
            missing.append(prefix)
    if not missing and row["Attendance"]:
        return changes
    url = fixture_url(event)
    if not url:
        return changes
    details = fixture_details(download(url), event)
    if not row["Attendance"] and details["Attendance"]:
        changes["Attendance"] = details["Attendance"]
    for prefix in missing:
        fields = [prefix + "Scorer", prefix + "ScorerMins"]
        # Replace names and minutes together to preserve their alignment.
        if side_complete(row | details, prefix) or not any(row[c] for c in fields):
            changes.update({c: details[c] for c in fields if row[c] != details[c]})
    return changes


def update_additional(existing, results, fixtures, download):
    existing = existing.set_index(MATCH_KEY, drop=False)
    if not existing.index.is_unique:
        raise ValueError("Duplicate fixture in the additional results CSV")
    canonical = results.set_index(MATCH_KEY, drop=False)
    additions, refreshed = [], 0
    for fixture in fixtures.drop_duplicates(MATCH_KEY).to_dict("records"):
        key = tuple(fixture[c] for c in MATCH_KEY)
        base = {c: str(v) for c, v in canonical.loc[key].items()}
        new = key not in existing.index
        row = (dict.fromkeys(ADDITIONAL_COLUMNS, "") | base) if new else existing.loc[key].to_dict()
        if any(row[c] != base[c] for c in base):
            raise ValueError(f"Additional result disagrees with league fixture: {key}")
        changes = detail_updates(row, fixture["event"], download)
        if new:
            additions.append(row | changes)
        elif changes:
            for column, value in changes.items():
                existing.at[key, column] = value
            refreshed += 1
    combined = existing.reset_index(drop=True)
    if additions:
        combined = pd.concat([combined, pd.DataFrame(additions, columns=ADDITIONAL_COLUMNS)], ignore_index=True)
        combined = combined.sort_values("Date", kind="stable")
    return combined, len(additions), refreshed
