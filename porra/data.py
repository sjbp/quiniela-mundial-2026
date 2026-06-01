"""Data loaders. Raw sources live in data/raw/ (immutable); see data/README.md.

Sources
-------
* international_results.csv : martj42/international_results (every men's international 1872-).
                              Used to FIT ratings on a large universe (escapes the tiny-data trap).
* worldcup_matches.csv      : jfjelstul/worldcup. Used to EVALUATE the PORRA strategy.
* FIFA_RANKINGS             : pre-tournament FIFA/Coca-Cola world ranking snapshots
                              (5 Jun 2014, 7 Jun 2018, 6 Oct 2022) — the favorite proxy.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

# Tournament start dates (no eval-time leakage: ratings use only matches strictly before).
WC_START = {"WC-2014": "2014-06-12", "WC-2018": "2018-06-14", "WC-2022": "2022-11-20"}

# Pre-tournament FIFA world-ranking position (1 = best). Provenance in data/README.md.
FIFA_RANKINGS = {
 "WC-2014": {"Spain":1,"Germany":2,"Brazil":3,"Portugal":4,"Argentina":5,"Switzerland":6,"Uruguay":7,"Colombia":8,"Italy":9,"England":10,"Belgium":11,"Greece":12,"United States":13,"Chile":14,"Netherlands":15,"France":17,"Croatia":18,"Russia":19,"Mexico":20,"Bosnia and Herzegovina":21,"Algeria":22,"Ivory Coast":23,"Ecuador":26,"Costa Rica":28,"Honduras":33,"Ghana":37,"Iran":43,"Nigeria":44,"Japan":46,"Cameroon":56,"South Korea":57,"Australia":62},
 "WC-2018": {"Argentina":5,"Australia":36,"Belgium":3,"Brazil":2,"Colombia":16,"Costa Rica":23,"Croatia":20,"Denmark":12,"Egypt":45,"England":12,"France":7,"Germany":1,"Iceland":22,"Iran":37,"Japan":61,"Mexico":15,"Morocco":41,"Nigeria":48,"Panama":55,"Peru":11,"Poland":8,"Portugal":4,"Russia":70,"Saudi Arabia":67,"Senegal":27,"Serbia":34,"South Korea":57,"Spain":10,"Sweden":24,"Switzerland":6,"Tunisia":21,"Uruguay":14},
 "WC-2022": {"Argentina":3,"Australia":38,"Belgium":2,"Brazil":1,"Cameroon":43,"Canada":41,"Costa Rica":31,"Croatia":12,"Denmark":10,"Ecuador":44,"England":5,"France":4,"Germany":11,"Ghana":61,"Iran":20,"Japan":24,"Mexico":13,"Morocco":22,"Netherlands":8,"Poland":26,"Portugal":9,"Qatar":50,"Saudi Arabia":51,"Senegal":18,"Serbia":21,"South Korea":28,"Spain":7,"Switzerland":15,"Tunisia":30,"United States":16,"Uruguay":14,"Wales":19},
}

# Map jfjelstul team names -> martj42 team names (for joining ratings).
NAME_FIX = {"United States": "USA", "South Korea": "South Korea", "Ivory Coast": "Ivory Coast",
            "Bosnia and Herzegovina": "Bosnia and Herzegovina"}


def load_intl_results(path: str | Path = None) -> pd.DataFrame:
    df = pd.read_csv(path or RAW / "international_results.csv", parse_dates=["date"])
    df = df.dropna(subset=["home_score", "away_score"]).copy()
    df["home_score"] = df["home_score"].astype(int)
    df["away_score"] = df["away_score"].astype(int)
    df["neutral"] = df["neutral"].astype(str).str.upper().eq("TRUE")
    return df.sort_values("date").reset_index(drop=True)


def load_wc_group_matches(path: str | Path = None) -> pd.DataFrame:
    """Group-stage matches of WC 2014/2018/2022 with rank-derived favorite orientation."""
    df = pd.read_csv(path or RAW / "worldcup_matches.csv")
    df = df[df.tournament_id.isin(FIFA_RANKINGS) & (df.group_stage == 1)].copy()
    df["h"] = df.home_team_score.astype(int)
    df["a"] = df.away_team_score.astype(int)
    df["tot"] = df.h + df.a
    df["margin"] = (df.h - df.a).abs()
    df["rh"] = df.apply(lambda r: FIFA_RANKINGS[r.tournament_id][r.home_team_name], axis=1)
    df["ra"] = df.apply(lambda r: FIFA_RANKINGS[r.tournament_id][r.away_team_name], axis=1)
    df["gap"] = (df.rh - df.ra).abs()
    df["fav_home"] = df.rh <= df.ra
    df["fg"] = df.apply(lambda r: r.h if r.fav_home else r.a, axis=1)  # favorite goals
    df["dg"] = df.apply(lambda r: r.a if r.fav_home else r.h, axis=1)  # underdog goals
    return df.reset_index(drop=True)
