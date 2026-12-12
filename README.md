# English Football League Data

## Contents

- [Overview](#overview)
- [Getting the data](#getting-the-data)
- [Dataset index](#dataset-index)
- [Detailed schemas](#detailed-schemas)
- [Club naming conventions](#club-naming-conventions)
- [Sources and tools](#sources-and-tools)
- [Licence and attribution](#licence-and-attribution)
- [Contact](#contact)

## Overview

This is a comprehensive, verified, plain text database of all England football (soccer) league results from 1888 to 2026/12/11 (covering 213,063 matches).

The database is updated nightly for the top four tiers in English football: Premier League, EFL Championship, EFL League One and EFL League Two.

The eleven CSV files cover league and cup results, goalscorers, attendances, team-strength ratings, division names, points deductions and additions, club logos and colours, periods of league participation, historic name changes, club honours and managerial spells.

Whilst numerous databases of English football league results are available online, both as interactive websites and downloadable datasets, this database aims to be the most comprehensive, accurate and thoroughly verified record available. An extensive historical audit, combining human expertise with AI-assisted research, has identified and corrected hundreds of errors that have persisted across existing historical databases, including incorrect scorelines and fixture dates. Alongside this, a comprehensive record of league points deductions, additions and reinstatements, together with the reasons behind each adjustment, has been compiled and meticulously fact-checked against historical sources.
## Dataset index

| Dataset file | Contents | Detailed schema |
| --- | --- | --- |
| [`League_Results.csv`](League_Results.csv) | Match results from 1888 to 2026/12/11 (213,063 matches). | [View schema](#league-results) |
| [`League_Results_Additional.csv`](League_Results_Additional.csv) | League results with scorers, minutes and attendance where available. | [View schema](#additional-league-results) |
| [`Cup_Results.csv`](Cup_Results.csv) | Cup fixtures involving database clubs, including rounds and shootouts. | [View schema](#cup-results) |
| [`League_Results_Rankings.csv`](League_Results_Rankings.csv) | Match results with chronological team-strength ratings and pre-match probabilities. | [View schema](#league-results-with-team-strength-rankings) |
| [`League_Divisions.csv`](League_Divisions.csv) | Division names, their active seasons and their tiers. | [View schema](#league-names) |
| [`Club_Points_Adjustments.csv`](Club_Points_Adjustments.csv) | Points deductions and additions, effective dates and reasons. | [View schema](#team-point-deductions) |
| [`Club_Logos_Colours.csv`](Club_Logos_Colours.csv) | Club logos/crests and primary and secondary club colours. | [View schema](#team-logos) |
| [`Club_League_Participation.csv`](Club_League_Participation.csv) | Club participation periods in the top four tiers, with short team names. | [View schema](#team-active-years) |
| [`Club_Name_History.csv`](Club_Name_History.csv) | Historical club name changes with dates and notes. | [View schema](#english-team-names) |
| [`Club_Honours.csv`](Club_Honours.csv) | Club honours by season and award date. | [View schema](#club-honours) |
| [`Club_Managers.csv`](Club_Managers.csv) | Managerial spells by start date. | [View schema](#club-managers) |

## Detailed schemas

### League Results

**File:** [`League_Results.csv`](League_Results.csv)

A comma (",") delimited CSV file of English football league results, with the following columns:

| Column | Details |
| ------ | ------- |
| Date | the day of the match (string; format "YYYY-MM-DD") |
| Season | the season the match took place in (string; format "YYYY/YYYY") |
| HomeTeam | the home team name (string) |
| AwayTeam | the away team name (string) |
| Score | the final score (string; format "X-Z") |
| hGoal | number of goals scored by the home team (integer; "X" from the "Score" column) |
| aGoal | number of goals scored by the away team (integer; "Z" from the "Score" column) |
| Division | name of the division the match was played in (string) |
| Tier | numerical representation of the tier which the match was from: 1, 2, 3 or 4, where "1" is the top tier (currently the Premier League) (integer) |
| Result | the result "H" (home win), "A" (away win), "D" (draw) (string) |
| Expunged | 1 if the result was removed from the official league standings, otherwise 0 (integer) |

To reproduce official standings, use rows where `Expunged = 0`.

### Additional league results

**File:** [`League_Results_Additional.csv`](League_Results_Additional.csv)

A comma (",") delimited CSV file of English football league results, with the additional fields of goal scorers, goal minutes and attendance (all where known). When a side scores zero goals, its scorer and minute fields both contain `-`. If a side scores, a blank name or minute means that detail is unknown. The data is in the following columns:

| Column | Details |
| ------ | ------- |
| Date | the day of the match (string; format "YYYY-MM-DD") |
| Season | the season the match took place in (string; format "YYYY/YYYY") |
| HomeTeam | the home team name (string) |
| AwayTeam | the away team name (string) |
| Score | the final score (string; format "X-Z") |
| hGoal | number of goals scored by the home team (integer; "X" from the "Score" column) |
| hScorer | name of home team goal scorer(s) (if applicable) an "OG" suffix is added after the name if it was an own goal (string, with goals separated by semicolons) |
| hScorerMins | minute of home team goal(s) (if applicable) a "+M" is added after the minute if the goal was scored in additional time (e.g. 45+2) (string, with goals separated by semicolons) |
| aGoal | number of goals scored by the away team (integer; "Z" from the "Score" column) |
| aScorer | name of away team goal scorer(s) (if applicable) an "OG" suffix is added after the name if it was an own goal (string, with goals separated by semicolons) |
| aScorerMins | minute of away team goal(s) (if applicable) a "+M" is added after the minute if the goal was scored in additional time (e.g. 45+2) (string, with goals separated by semicolons) |
| Division | name of the division the match was played in (string) |
| Tier | numerical representation of the tier which the match was from: 1, 2, 3 or 4, where "1" is the top tier (currently the Premier League) (integer) |
| Result | the result "H" (home win), "A" (away win), "D" (draw) (string) |
| Attendance | the reported crowd size (many early fixtures report a rounded value) (integer) |
| Expunged | 1 if the result was removed from the official league standings, otherwise 0 (integer) |

### Cup results

**File:** [`Cup_Results.csv`](Cup_Results.csv)

A comma (",") delimited CSV file of cup results featuring teams from the English football league, with the following columns:

| Column | Details |
| ------ | ------- |
| Date | the day of the match (string; format "YYYY-MM-DD") |
| Season | the season the match took place in (string; format "YYYY/YYYY") |
| HomeTeam | the home team name (string) |
| AwayTeam | the away team name (string) |
| Score | the final score (string; format "X-Z") |
| hGoal | number of goals scored by the home team (integer; "X" from the "Score" column) |
| aGoal | number of goals scored by the away team (integer; "Z" from the "Score" column) |
| ExtraTime | score after extra-time (if applicable, if not, blank) (string; format "P-Q") |
| hPen | home team number of penalties scored (if applicable, if not, blank) (integer) |
| aPen | away team number of penalties scored (if applicable, if not, blank) (integer) |
| Competition | name of the competition that the match is part of (string) |
| Round | round of the competition that the match is part of (string)|
| Stage | stage of the compeititon that the match is part of (if applicable; string) |
| Leg | leg of the competition that the match is part of (if applicable; integer) |
| RepalyNum | if the match was a replay this is the number of that reply (if applicable; integer less than or equal to 4) |
| Result | the result "H" (home win), "A" (away win), "D" (draw) (string) |

### League Results with team strength rankings

**File:** [`League_Results_Rankings.csv`](League_Results_Rankings.csv)

This file contains the same data as `League_Results.csv`, with chronological team-strength ratings and probabilities issued before each result. The ratings use all matches played, including expunged results. The `*_before` ratings are the previous posterior ratings; the probability columns also include the elapsed-time forecast step.

The database is a comma (",") delimited csv file with the following columns:

| Column | Details |
| ------ | ------- |
| Date | the day of the match (string; format "YYYY-MM-DD") |
| Season | the season the match took place in (string; format "YYYY/YYYY") |
| HomeTeam | the home team name (string) |
| AwayTeam | the away team name (string) |
| Score | the final score (string; format "X-Z") |
| hGoal | number of goals scored by the home team (integer; "X" from the "Score" column) |
| aGoal | number of goals scored by the away team (integer; "Z" from the "Score" column) |
| Division | name of the division the match was played in (string) |
| Tier | numerical representation of the tier which the match was from: 1, 2, 3 or 4, where "1" is the top tier (currently the Premier League) (integer) |
| Result | the result "H" (home win), "A" (away win), "D" (draw) (string) |
| Expunged | 1 if the result was removed from the official league standings, otherwise 0 (integer) |
| HomeRank_before | the ranking of the home team before the fixture was played (integer) |
| AwayRank_before | the ranking of the away team before the fixture was played (integer) |
| HomeRank_after | the ranking of the home team after the fixture was played (integer) |
| AwayRank_after | the ranking of the away team after the fixture was played (integer) |
| HomeWinProbability | probability of a home win issued before the match |
| DrawProbability | probability of a draw issued before the match |
| AwayWinProbability | probability of an away win issued before the match |

### League Names

**File:** [`League_Divisions.csv`](League_Divisions.csv)

A comma (",") delimited csv file of the names of the English football divisions and the years they were active. It has the following columns:

| Column | Details |
| ------ | ------- |
| Name | the name of the division (string) |
| Years Active | the seasons [inclusive - exclusive) that the name was/is active (string) |
| Tier | numerical representation of the tier which the match was from: 1, 2, 3 or 4, where "1" is the top tier (integer) |

### Team Point Deductions

**File:** [`Club_Points_Adjustments.csv`](Club_Points_Adjustments.csv)

A comma (",") delimited csv file of all point deductions (and in two cases, additions), with reasoning, applied to English football league teams.

It has the following columns:

| Column | Details |
| ------ | ------- |
| Season | season string, for example 2024/2025 |
| Date | effective date of the adjustment (YYYY-MM-DD); historical forecasts must exclude later adjustments |
| Team | the team who the deduction was applied to (string) |
| Pts_deducted | the number of points deducted (a negative value means a point addition) (integer) |
| Notes | the reasoning for the points deduction (string) |

This information is nicely presented by Jon Sinclair on [wfc.net](https://wfc.net/AllLeagues/Points_Deductions.php).

### English Team Logos

**File:** [`Club_Logos_Colours.csv`](Club_Logos_Colours.csv)

A comma (",") delimited csv file of all (known) English football league team logos/crests. The primary and secondary club colours are also included, these are not necessarily the same colours as the logo/crest. Where this should be white, a slightly off white colour (#808080) is used.

It has the following columns:

| Column | Details |
| ------ | ------- |
| Team Name | the English football league team name (matching the names in League_Results.csv) |
| URL | the link to image (png or svg), usually on Wikipedia |
| PriColour | the primary club colour as a Hex colour code |
| SecColour | the secondary club colour as a Hex colour code |

### English Team Active Years

**File:** [`Club_League_Participation.csv`](Club_League_Participation.csv)

A comma (",") delimited csv file of the periods which each club, which appears at least once in the database, was active within the top four tiers of English football (Premier League and English Football League). Breaks in appearances in these divisions are separated by a semicolon (";").

It has the following columns:

| Column | Details |
| ------ | ------- |
| Team | the English football league team name (matching the names in League_Results.csv) |
| ShortName | the short form name of the team (if they have one). E.g. "West Ham United" becomes "West Ham", "Manchester City" becomes "Man City" |
| Years | semicolon delimited list of active years, e.g. of the form YYYY-YYYY; YYYY-YYYY; YYYY-present. YYYY represents the initial year of that season, e.g. a club appearing in the top 4 tiers in the 1991/1992 season, leaving in 1995/1996 and then coming back from 2004 to present day would be: 1991-1995; 2004-present |

### English Team Names

**File:** [`Club_Name_History.csv`](Club_Name_History.csv)

A comma (",") delimited csv file of the changing names of Football League clubs.

It has the following columns:

| Column | Details |
| ------ | ------- |
| Team | the English football league team name used throughout the database (e.g. matching the names in League_Results.csv) |
| Name | a historic version of the team name (if they have one), e.g. "Arsenal" have been "Dial Square", "Royal Arsneal", "Woolwich Arsneal" and "The Arsenal". |
| StartDate | the date that the `Name` was used from, if the exact month and year are unknown it is set to Jan 1st of the year, format is YYYY-MM-DD |
| EndDate | the date that the `Name` was no longer used, if the exact month and year are unknown it is set to Dec 31st of the year, format is YYYY-MM-DD, if this is blank then the name is still used |
| Notes | any additional information about the name change |

### Club honours

Columns in file order are `Club`, `CompetitionName`, `Season`, `Year`, `AwardDate`, `HonourType`, `GeographicalScope`, `Tier`, `SharedHonour` and `Notes`. Rows are sorted by `Season`, then `AwardDate`, with blank values last at each level.

### Club managers

Columns in file order are `ManagerName`, `Club`, `StartDate`, `EndDate`, `ManagerType`, `RoleTitle`, `DepartureReason`, `Status` and `Notes`. Rows are sorted by `StartDate`, with undated starts last.

## Club naming conventions

Club names can be a source of confusion when dealing with such an extensive historical record. A detailed history of club name changes is available [here](#english-team-names). For consistency, the most recent name of each club is used throughout the database, rather than the name under which it competed at the time of each fixture. Whilst this means that some fixtures are presented differently from contemporary records, it greatly simplifies statistical analysis across the full history of English league football.

To complement the [club name history dataset](#english-team-names), the following additional clarifications are provided:

* [Accrington F.C.](https://en.wikipedia.org/wiki/Accrington_F.C.) is a different team to [Accrington Stanley](https://en.wikipedia.org/wiki/Accrington_Stanley_F.C.). Accrington F.C. were one of the founder members of the Football League, but were dissolved in 1896.
* The original Aldershot folded on 25 March 1992. Aldershot Town was formed on 22 April 1992 and is recorded separately. [Aldershot Town club history](https://www.theshots.co.uk/club/history/)
* [Brighton & Hove Albion](https://en.wikipedia.org/wiki/Brighton_%26_Hove_Albion_F.C.), [New Brighton Tower](https://en.wikipedia.org/wiki/New_Brighton_Tower_F.C.) and [New Brighton](https://en.wikipedia.org/wiki/New_Brighton_A.F.C.) are all different clubs. New Brighton Tower were in existence from 1896-1901 and whilst Brighton & Hove Albion were formed in 1901, the "spiritual" successor to New Brighton Tower, was New Brighton (1921-1983 and 1993-2012; originally formed by the relocation of [South Liverpool](https://en.wikipedia.org/wiki/South_Liverpool_F.C._(1890s)))
* Burton [Swifts](https://en.wikipedia.org/wiki/Burton_Swifts_F.C.), [Wanderers](https://en.wikipedia.org/wiki/Burton_Wanderers_F.C.), [United](https://en.wikipedia.org/wiki/Burton_United_F.C.), [Town](https://en.wikipedia.org/wiki/Burton_Town_F.C.) and [Albion](https://en.wikipedia.org/wiki/Burton_Albion_F.C.) are all different teams. Burton Swifts joined with Wanderers to form Burton United in 1901, which in 1924 merged with Burton Town and in 1950 merged with the newly formed Burton Albion.
* The Gateshead in the database refers to [Gateshead A.F.C](https://en.wikipedia.org/wiki/Gateshead_A.F.C.) not [Gateshead F.C.](https://en.wikipedia.org/wiki/Gateshead_F.C.).
* Whilst [Leeds United](https://en.wikipedia.org/wiki/Leeds_United_F.C.) were formed following/replacing [Leeds City](https://en.wikipedia.org/wiki/Leeds_City_F.C.) (and played in the same ground). No players or management from Leeds City moved to Leeds United so we treat them as separate football clubs.
* [Middlesbrough Ironopolis](https://en.wikipedia.org/wiki/Middlesbrough_Ironopolis_F.C.) (1889-1894) is separate team from [Middlesbrough](https://en.wikipedia.org/wiki/Middlesbrough_F.C.) (1876-).
* [Wigan Athletic](https://en.wikipedia.org/wiki/Wigan_Athletic_F.C.) were formed (1932) a year after [Wigan Borough](https://en.wikipedia.org/wiki/Wigan_Borough_F.C.) were wound up (1931) and we treat them separately. Wigan Athletic was the sixth attempt to create a stable football club in Wigan following the dissolving of Wigan A.F.C., [County](https://en.wikipedia.org/wiki/Wigan_County_F.C.) (1897-1900), [United](https://en.wikipedia.org/wiki/Wigan_United_A.F.C.) (1896-1914), [Town](https://en.wikipedia.org/wiki/Wigan_Town_A.F.C.) (1905-1908) and [Borough](https://en.wikipedia.org/wiki/Wigan_Borough_F.C.) (1920-1931).

## Sources and tools

### Data sources

The results in the database are based on those from a wide variety of sources, these sources have been used to both build the database, keep it updated and cross-check for accuracy. For a full description see the appropriate section in the [LICENCE](LICENCE.md).
Many thanks to Jon Sinclair of [wfc.net](https://wfc.net/) for flagging a number of corrections/additions in the databases.

### Tools

A number of tools make use of the data, I have made a few demonstrations such as a [historic league table generator](https://seanelvidge.com/leaguetable), [head-to-head statistics](https://seanelvidge.com/h2h) and a [match outcome predictor](https://seanelvidge.com/matchProbs) which are all available at [seanelvidge.com/tools](https://seanelvidge.com/tools/).

Excellent "third-party" tools both commerical and non-commercial also use the data provided here. These include the incredibly nicely presented [historic league tables built by Jon Sinclair](https://wfc.net/AllLeagues/index.php) and the [FourFours game by Why We Bother](https://whywebother.com/play/four-fours/).

## Licence and attribution

Sean Elvidge licenses his rights in the database and its accompanying documentation under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). This permits copying, sharing and adapting the licensed material for any purpose, including commercial use, with attribution. See [LICENCE](LICENCE.md) for the full terms and scope.

Suggested attribution:

> English Football League Data, compiled and maintained by Sean Elvidge. Source: [https://github.com/seanelvidge/England-football-results](https://github.com/seanelvidge/England-football-results). Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

When sharing the licensed material, retain the attribution and licence notice, link to the source and licence, and indicate any changes you have made. Existing source credits must also be retained where required.

Third-party source data (e.g. the linked club logos) have separate rights and usage terms.

## Contact

If you have any corrections, comments or additional information, please feel free to open an [issue](https://github.com/seanelvidge/England-football-results/issues) or a [pull request](https://github.com/seanelvidge/England-football-results/pulls), or email me at `seanelvidge[at]gmail.com`.

Please also let me know if you use this data. I am interested in hearing how it is being used!
