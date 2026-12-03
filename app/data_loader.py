import json
import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..")

PSG_ID = "2b3mar72yy8d6uvat1ka6tn3r"
REN_ID = "z1wbqtd0fz5t5eezjvrbld3h"

# Genius Sports team IDs (différents des IDs Opta)
GENIUS_HOME_ID = "4f895e1a-8cb0-4333-82a4-e0595b6ee3d6"  # Rennes
GENIUS_AWAY_ID = "99366878-8adf-476c-9613-5ce4c254a60f"  # PSG

# Mapping numéro de maillot -> nom (pour lier Genius Sports aux noms Opta)
RENNES_NUMBERS = {
    # Titulaires
    30: "B. Samba", 95: "P. Frankowski", 18: "A. Nagida",
    4: "C. Cresswell", 48: "A. Aït Boudlal", 21: "V. Rongier",
    11: "Mousa Al Tamari", 17: "S. Szymański", 9: "E. Lepaul",
    28: "A. Thomasson", 90: "I. Soumaré",
    # Remplaçants
    10: "L. Blas", 65: "H. Do Marcolino", 26: "Q. Merlin",
    14: "B. Reynolds", 70: "A. Nordin",12 :"E. Mayenda",35: "E. Legendre",60 : "K. Belazzoug", 24 : "A. Rouault"
}

PSG_NUMBERS = {
    # Titulaires
    39: "M. Safonov", 2: "A. Hakimi", 5: "Marquinhos",
    51: "W. Pacho", 21: "L. Hernández", 33: "W. Zaïre-Emery",
    87: "João Neves", 17: "Vitinha", 10: "O. Dembélé",
    14: "D. Doué", 7: "K. Kvaratskhelia",
    # Remplaçants
    9: "Ferran Torres", 22: "M. Godts", 11: "M. Akliouche",
    8: "Fabián Ruiz", 4: "Lucas Beraldo",6 : "I. Zabarnyi",12 : "L. Digne", 27 : "D. Fernandez", 30 : "L. Chevalier"
}


def load_match_json():
    """Charge le JSON Opta et retourne le dict complet."""
    path = os.path.join(DATA_DIR, "2026-08-23_Ligue1_Rennes_ParisSG.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_events_df(data):
    """Transforme les événements Opta JSON en DataFrame.
    Les noms de joueurs viennent directement du champ playerName du JSON."""
    events = data["liveData"]["event"]
    rows = []
    for e in events:
        row = {
            "id": e["id"],
            "typeId": e["typeId"],
            "periodId": e["periodId"],
            "minute": e["timeMin"],
            "second": e["timeSec"],
            "contestantId": e.get("contestantId"),
            "playerId": e.get("playerId"),
            "playerName": e.get("playerName"),
            "outcome": e.get("outcome"),
            "x": e.get("x"),
            "y": e.get("y"),
        }
        for q in e.get("qualifier", []):
            row[f"q_{q['qualifierId']}"] = q.get("value", True)
        rows.append(row)

    df = pd.DataFrame(rows)
    df["team"] = df["contestantId"].map({PSG_ID: "PSG", REN_ID: "Rennes"})
    return df


def _genius_id_to_number():
    """Construit le mapping Genius playerId -> numéro de maillot
    à partir du tracking (échantillonne les frames pour inclure les remplaçants)."""
    path = os.path.join(DATA_DIR, "tracking-produced.jsonl")
    mapping = {}
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            # Échantillonner 1 frame / 500 (~1 toutes les 20s) pour couvrir les remplacements
            if i % 500 != 0:
                continue
            frame = json.loads(line)
            for p in frame["homePlayers"]:
                if p["playerId"] not in mapping:
                    mapping[p["playerId"]] = ("Rennes", p["number"])
            for p in frame["awayPlayers"]:
                if p["playerId"] not in mapping:
                    mapping[p["playerId"]] = ("PSG", p["number"])
    return mapping


def load_physical_summary():
    """Charge le physical-summary.jsonl en DataFrame
    avec les noms de joueurs et d'équipes."""
    path = os.path.join(DATA_DIR, "physical-summary.jsonl")
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    df = pd.DataFrame(rows)

    # Mapping équipe
    df["team"] = df["teamId"].map({
        GENIUS_HOME_ID: "Rennes",
        GENIUS_AWAY_ID: "PSG",
    })

    # Pour les lignes joueur, on mappe le nom via le tracking
    genius_map = _genius_id_to_number()
    def resolve_name(row):
        if row["level"] == "team":
            return None
        team_name, number = genius_map.get(row["playerId"], (None, None))
        if team_name == "Rennes":
            return RENNES_NUMBERS.get(number, f"#{number}")
        elif team_name == "PSG":
            return PSG_NUMBERS.get(number, f"#{number}")
        return None

    df["playerName"] = df.apply(resolve_name, axis=1)
    return df


def load_tracking(sample_rate=25):
    """Charge le tracking en échantillonnant (1 frame sur sample_rate).
    Par défaut sample_rate=25 => 1 frame/sec au lieu de 25 fps.
    Retourne un DataFrame avec une ligne par joueur par frame retenue."""
    path = os.path.join(DATA_DIR, "tracking-produced.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i % sample_rate != 0:
                continue
            frame = json.loads(line)
            period = frame["period"]
            clock = frame["gameClock"]
            live = frame.get("live", False)

            for p in frame["homePlayers"]:
                rows.append({
                    "period": period,
                    "gameClock": clock,
                    "live": live,
                    "team": "Rennes",
                    "number": p["number"],
                    "x": p["xyz"][0],
                    "y": p["xyz"][1],
                    "speed": p["speed"],
                })
            for p in frame["awayPlayers"]:
                rows.append({
                    "period": period,
                    "gameClock": clock,
                    "live": live,
                    "team": "PSG",
                    "number": p["number"],
                    "x": p["xyz"][0],
                    "y": p["xyz"][1],
                    "speed": p["speed"],
                })
            # Ballon (peut être null sur certaines frames) remise en jeu ? hors du terrain?
            ball = frame.get("ball")
            if ball and ball.get("xyz"):
                rows.append({
                    "period": period,
                    "gameClock": clock,
                    "live": live,
                    "team": "ball",
                    "number": 0,
                    "x": ball["xyz"][0],
                    "y": ball["xyz"][1],
                    "speed": ball.get("speed", 0),
                })

    df = pd.DataFrame(rows)
    # Ajouter les noms de joueurs via le numéro de maillot
    def to_name(row):
        if row["team"] == "Rennes":
            return RENNES_NUMBERS.get(row["number"])
        elif row["team"] == "PSG":
            return PSG_NUMBERS.get(row["number"])
        return None
    df["playerName"] = df.apply(to_name, axis=1)
    return df
