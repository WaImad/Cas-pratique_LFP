#!/usr/bin/env python3
"""
Génère le rapport PDF 2 pages recto-verso.
Rennes 2-2 PSG — J1 Ligue 1 McDonald's 2026/2027
"""
import sys, os, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fpdf import FPDF
from data_loader import (
    load_match_json, get_events_df, load_physical_summary,
    PSG_ID, REN_ID,
)

# ─── Couleurs ───────────────────────────────────────────────────────────────
BLUE = "#085FFF"
BLUE_DARK = "#063FC0"
RED = "#D32F2F"
WHITE = "#FFFFFF"
TEXT_DARK = "#1A1A2E"
MUTED = "#6B7280"

# ─── Données ────────────────────────────────────────────────────────────────
data = load_match_json()
events_df = get_events_df(data)
physical_df = load_physical_summary()
evts = events_df[events_df["periodId"].isin([1, 2])]
P_ID = 100  # match complet

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]


# ─── Helper : terrain ───────────────────────────────────────────────────────
def draw_pitch(ax, facecolor="#e8f5e9"):
    ax.set_xlim(-2, 102)
    ax.set_ylim(-2, 102)
    ax.set_aspect("equal")
    ax.set_facecolor(facecolor)
    ax.axis("off")
    ax.plot([0, 100, 100, 0, 0], [0, 0, 100, 100, 0], color="white", lw=1.5)
    ax.plot([50, 50], [0, 100], color="white", lw=1.5)
    ax.add_patch(plt.Circle((50, 50), 9.15, fill=False, color="white", lw=1.5))
    ax.plot(50, 50, "o", color="white", ms=3)
    ax.plot([0, 17, 17, 0], [21.1, 21.1, 78.9, 78.9], color="white", lw=1.5)
    ax.plot([0, 5.8, 5.8, 0], [36.8, 36.8, 63.2, 63.2], color="white", lw=1.5)
    ax.plot(12, 50, "o", color="white", ms=3)
    ax.plot([100, 83, 83, 100], [21.1, 21.1, 78.9, 78.9], color="white", lw=1.5)
    ax.plot([100, 94.2, 94.2, 100], [36.8, 36.8, 63.2, 63.2], color="white", lw=1.5)
    ax.plot(88, 50, "o", color="white", ms=3)


# ─── Graphique 1 : Stats comparatives ───────────────────────────────────────
def chart_stats(path):
    def ts(tid, team, out=None):
        m = (evts["typeId"] == tid) & (evts["team"] == team)
        if out is not None:
            m = m & (evts["outcome"] == out)
        return int(m.sum())

    pr, pro = ts(1, "Rennes"), ts(1, "Rennes", 1)
    pp, ppo = ts(1, "PSG"), ts(1, "PSG", 1)
    sr = len(evts[(evts["team"] == "Rennes") & (evts["typeId"].isin([13, 14, 15, 16]))])
    sp = len(evts[(evts["team"] == "PSG") & (evts["typeId"].isin([13, 14, 15, 16]))])
    sor = len(evts[(evts["team"] == "Rennes") & (evts["typeId"].isin([15, 16]))])
    sop = len(evts[(evts["team"] == "PSG") & (evts["typeId"].isin([15, 16]))])
    cr, cp = ts(6, "Rennes", 1), ts(6, "PSG", 1)
    fr, fp = ts(4, "Rennes", 0), ts(4, "PSG", 0)
    posr = round(100 * pr / (pr + pp))
    posp = 100 - posr

    rph = physical_df[(physical_df["team"] == "Rennes") & (physical_df["level"] == "team") & (physical_df["period"] == P_ID)]
    pph = physical_df[(physical_df["team"] == "PSG") & (physical_df["level"] == "team") & (physical_df["period"] == P_ID)]
    dr = rph.iloc[0]["totalDistance"] / 1000 if not rph.empty else 0
    dp = pph.iloc[0]["totalDistance"] / 1000 if not pph.empty else 0

    labels = ["Possession", "Passes réussies", "Tirs (cadrés)", "Corners", "Fautes", "Distance (km)"]
    vr = [posr, pro, sr, cr, fr, dr]
    vp = [posp, ppo, sp, cp, fp, dp]
    tr = [f"{posr}%", f"{pro}/{pr}", f"{sr} ({sor})", str(cr), str(fr), f"{dr:.1f}"]
    tp = [f"{posp}%", f"{ppo}/{pp}", f"{sp} ({sop})", str(cp), str(fp), f"{dp:.1f}"]

    fig, ax = plt.subplots(figsize=(4.5, 3))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    y = np.arange(len(labels))
    mx = [max(a, b, 1) for a, b in zip(vr, vp)]
    nr = [-v / m for v, m in zip(vr, mx)]
    np_ = [v / m for v, m in zip(vp, mx)]

    ax.barh(y, nr, color=RED, height=0.55, edgecolor="#B71C1C", linewidth=0.5)
    ax.barh(y, np_, color=BLUE, height=0.55, edgecolor="#0040A0", linewidth=0.5)

    for i in range(len(labels)):
        ax.text(nr[i] - 0.04, i, tr[i], ha="right", va="center", fontsize=7.5, fontweight="bold", color=WHITE)
        ax.text(np_[i] + 0.04, i, tp[i], ha="left", va="center", fontsize=7.5, fontweight="bold", color=WHITE)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8, color=TEXT_DARK)
    ax.invert_yaxis()
    ax.axvline(0, color=MUTED, linewidth=0.3)
    ax.set_xlim(-1.35, 1.35)
    ax.set_xticks([])
    ax.text(-0.67, -0.7, "RENNES", ha="center", fontsize=9, fontweight="bold", color=RED)
    ax.text(0.67, -0.7, "PSG", ha="center", fontsize=9, fontweight="bold", color=BLUE)
    for s in ax.spines.values():
        s.set_visible(False)

    plt.tight_layout(pad=0.5)
    fig.savefig(path, dpi=250, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ─── Graphique 2 : Positions moyennes PSG en possession ─────────────────────
def chart_psg_positions(path):
    psg = events_df[
        (events_df["team"] == "PSG")
        & events_df["playerName"].notna()
        & events_df["x"].notna()
        & events_df["typeId"].isin([1, 2, 3, 13, 14, 15, 16])
        & events_df["periodId"].isin([1, 2])
    ]
    avg = psg.groupby("playerName").agg(x=("x", "mean"), y=("y", "mean"), n=("x", "count")).reset_index()
    avg = avg[avg["n"] >= 3]

    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    draw_pitch(ax)

    sizes = avg["n"].clip(upper=80) * 1.8 + 60
    ax.scatter(avg["x"], avg["y"], s=sizes, c=BLUE, edgecolors="white", linewidths=1.2, zorder=5, alpha=0.9)

    for _, r in avg.iterrows():
        name = r["playerName"].split(".")[-1].strip()
        ax.annotate(
            name, (r["x"], r["y"]),
            textcoords="offset points", xytext=(0, 9),
            ha="center", fontsize=5.5, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.12", facecolor=BLUE, alpha=0.75, edgecolor="none"),
        )

    plt.tight_layout(pad=0.3)
    fig.savefig(path, dpi=250, bbox_inches="tight")
    plt.close(fig)


# ─── Graphique 3 : Radar Rongier vs Vitinha ─────────────────────────────────
def chart_radar(path):
    def pstats(name):
        pe = evts[evts["playerName"] == name]
        pa = pe[pe["typeId"] == 1]
        pok = len(pa[pa["outcome"] == 1])
        ph = physical_df[
            (physical_df["playerName"] == name)
            & (physical_df["level"] == "player")
            & (physical_df["period"] == P_ID)
        ]
        d = round(ph.iloc[0]["totalDistance"] / 1000, 1) if not ph.empty else 0
        return {
            "Passes réussies": pok,
            "Précision (%)": round(100 * pok / len(pa)) if len(pa) > 0 else 0,
            "Passes clés": len(pa[pa["q_210"].notna()]) if "q_210" in pa.columns else 0,
            "Tacles + Interc.": len(pe[(pe["typeId"] == 7) & (pe["outcome"] == 1)]) + len(pe[pe["typeId"] == 8]),
            "Dégagements": len(pe[pe["typeId"] == 12]),
            "Duels aériens": len(pe[(pe["typeId"] == 44) & (pe["outcome"] == 1)]),
            "Actions déf.": len(pe[pe["typeId"].isin([49, 10])]),
            "Dribbles": len(pe[(pe["typeId"] == 3) & (pe["outcome"] == 1)]),
            "Distance (km)": d,
        }

    rs = pstats("V. Rongier")
    vs = pstats("Vitinha")

    cats = list(rs.keys())
    n = len(cats)
    mx = [max(rs[c], vs[c], 1) for c in cats]
    rn = [rs[c] / m for c, m in zip(cats, mx)]
    vn = [vs[c] / m for c, m in zip(cats, mx)]

    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    rn += rn[:1]
    vn += vn[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(4.2, 4.0), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor("#F5F7FA")

    ax.fill(angles, rn, alpha=0.15, color=RED)
    ax.plot(angles, rn, color=RED, lw=2, label="V. Rongier (Rennes)")
    ax.fill(angles, vn, alpha=0.08, color=BLUE)
    ax.plot(angles, vn, color=BLUE, lw=1.5, ls="--", label="Vitinha (PSG)")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(cats, fontsize=6.5, color=TEXT_DARK)
    ax.set_yticks([])
    ax.set_ylim(0, 1.15)
    ax.spines["polar"].set_visible(False)
    ax.grid(color="#D0D5DD", lw=0.4)

    ax.legend(
        loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=7.5,
        frameon=True, facecolor=WHITE, edgecolor="#D0D5DD",
    )

    plt.tight_layout(pad=0.5)
    fig.savefig(path, dpi=250, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ─── Graphique 4 : Profil physique Rongier ──────────────────────────────────
def chart_physical(path):
    rp = physical_df[
        (physical_df["playerName"] == "V. Rongier")
        & (physical_df["level"] == "player")
        & (physical_df["period"] == P_ID)
    ]
    if rp.empty:
        return
    r = rp.iloc[0]

    cats = ["Marche", "Jogging", "Course", "Haute int.", "Sprint"]
    keys = ["Walking", "Jogging", "LowSpeedRunning", "HighSpeedRunning", "Sprinting"]
    inp = [r[f"distance{k}InPossession"] / 1000 for k in keys]
    outp = [r[f"distance{k}OutPossession"] / 1000 for k in keys]

    x = np.arange(len(cats))
    w = 0.32

    fig, ax = plt.subplots(figsize=(4.8, 3))
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    b1 = ax.bar(x - w / 2, inp, w, color=BLUE, edgecolor="#0040A0", lw=0.5, label="En possession")
    b2 = ax.bar(x + w / 2, outp, w, color=RED, edgecolor="#B71C1C", lw=0.5, label="Hors possession")

    for b in b1:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.015,
                f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=6, color=BLUE_DARK, fontweight="bold")
    for b in b2:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.015,
                f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=6, color="#B71C1C", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=7.5, color=TEXT_DARK)
    ax.set_ylabel("km", fontsize=8, color=TEXT_DARK)
    ax.legend(fontsize=7, loc="upper right", frameon=True, facecolor=WHITE, edgecolor="#D0D5DD")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#D0D5DD")
    ax.spines["bottom"].set_color("#D0D5DD")
    ax.tick_params(colors=MUTED, labelsize=7)

    plt.tight_layout(pad=0.5)
    fig.savefig(path, dpi=250, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════════════════
#  Assemblage du PDF
# ═══════════════════════════════════════════════════════════════════════════
FONT = "dejavu"  # alias pour le PDF

class MatchReport(FPDF):
    def __init__(self):
        super().__init__()
        # Police Unicode pour supporter les caractères polonais etc.
        self.add_font("dejavu", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", )
        self.add_font("dejavu", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", )
        self.add_font("dejavu", "I", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", )

    def footer(self):
        self.set_y(-10)
        self.set_font(FONT, "I", 6.5)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, "Données Opta & Genius Sports — LIGUE 1+ © 2026 LFP — Imad FARSI", align="C")

    def blue_header(self):
        self.set_fill_color(6, 63, 192)
        self.rect(0, 0, 210, 3, "F")
        self.set_fill_color(8, 95, 255)
        self.rect(0, 3, 210, 25, "F")

        self.set_font(FONT, "B", 16)
        self.set_text_color(255, 255, 255)
        self.set_xy(15, 5)
        self.cell(130, 8, "RAPPORT DE MATCH")

        self.set_font(FONT, "", 9.5)
        self.set_xy(15, 14)
        self.cell(130, 7, "Stade Rennais FC  2 - 2  Paris Saint-Germain")

        self.set_font(FONT, "", 7)
        self.set_text_color(200, 210, 230)
        self.set_xy(15, 21)
        self.cell(0, 5, "23 août 2026 · Roazhon Park · J1 · Ligue 1 McDonald's 2026/2027")

        self.set_font(FONT, "B", 11)
        self.set_text_color(255, 255, 255)
        self.set_xy(155, 9)
        self.cell(40, 10, "LIGUE 1+", align="R")

    def section_bar(self, y, text):
        self.set_fill_color(8, 95, 255)
        self.rect(15, y, 3, 7, "F")
        self.set_xy(20, y)
        self.set_font(FONT, "B", 11)
        self.set_text_color(8, 95, 255)
        self.cell(0, 7, text)

    def fig_caption(self, x, y, w, text):
        self.set_xy(x, y)
        self.set_font(FONT, "I", 6.5)
        self.set_text_color(130, 130, 130)
        self.cell(w, 4, text, align="C")


def compute_analysis_data():
    """Calcule les stats utilisées dans les paragraphes d'analyse."""
    # PSG physical
    psg_phys = physical_df[
        (physical_df["team"] == "PSG") & (physical_df["level"] == "team") & (physical_df["period"] == P_ID)
    ]
    t = psg_phys.iloc[0] if not psg_phys.empty else None

    # Rongier physical
    rong_phys = physical_df[
        (physical_df["playerName"] == "V. Rongier")
        & (physical_df["level"] == "player")
        & (physical_df["period"] == P_ID)
    ]
    rp = rong_phys.iloc[0] if not rong_phys.empty else None

    # Rongier event stats
    re = evts[evts["playerName"] == "V. Rongier"]
    passes = re[re["typeId"] == 1]
    passes_ok = len(passes[passes["outcome"] == 1])
    passes_total = len(passes)
    passes_pct = round(100 * passes_ok / passes_total) if passes_total > 0 else 0
    tackles = len(re[(re["typeId"] == 7) & (re["outcome"] == 1)])
    interceptions = len(re[re["typeId"] == 8])
    clearances = len(re[re["typeId"] == 12])
    recoveries = len(re[re["typeId"].isin([49, 10])])

    return {
        "psg_dist_in": t["totalDistanceInPossession"] / 1000 if t is not None else 0,
        "psg_dist_out": t["totalDistanceOutPossession"] / 1000 if t is not None else 0,
        "psg_sprints": t["distanceSprinting"] / 1000 if t is not None else 0,
        "rong_dist": rp["totalDistance"] / 1000 if rp is not None else 0,
        "rong_dist_in": rp["totalDistanceInPossession"] / 1000 if rp is not None else 0,
        "rong_dist_out": rp["totalDistanceOutPossession"] / 1000 if rp is not None else 0,
        "rong_ratio": (rp["totalDistanceOutPossession"] / rp["totalDistanceInPossession"]
                       if rp is not None and rp["totalDistanceInPossession"] > 0 else 0),
        "passes_ok": passes_ok,
        "passes_total": passes_total,
        "passes_pct": passes_pct,
        "tackles_interc": tackles + interceptions,
        "recoveries": recoveries,
        "clearances": clearances,
    }


def generate():
    tmp = tempfile.mkdtemp()

    print("Génération des graphiques...")
    chart_stats(os.path.join(tmp, "stats.png"))
    chart_psg_positions(os.path.join(tmp, "psg.png"))
    chart_radar(os.path.join(tmp, "radar.png"))
    chart_physical(os.path.join(tmp, "phys.png"))

    d = compute_analysis_data()

    pdf = MatchReport()
    pdf.set_auto_page_break(auto=False)

    # ═══ PAGE 1 ═══════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.blue_header()

    # Buteurs
    pdf.set_xy(15, 30)
    pdf.set_font(FONT, "", 7.5)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(180, 5,
             "Buts : 8' Szymański · 37' Lepaul  |  70' F. Torres · 81' F. Torres — Mi-temps : 2-0",
             align="C")

    # Titre section
    pdf.section_bar(38, "Statistiques du match")

    # Graphiques côte à côte
    pdf.image(os.path.join(tmp, "stats.png"), x=8, y=48, w=95)
    pdf.image(os.path.join(tmp, "psg.png"), x=108, y=48, w=94)

    # Légendes figures
    pdf.fig_caption(8, 113, 95, "Fig. 1 — Statistiques comparatives du match")
    pdf.fig_caption(108, 113, 94, "Fig. 2 — Positions moyennes PSG en possession")

    # Titre analyse
    pdf.section_bar(120, "Analyse tactique — La patte Luis Enrique")

    # Texte d'analyse page 1
    text_p1 = (
        f"Le PSG de Luis Enrique s'est présenté au Roazhon Park avec un 4-3-3 fluide "
        f"caractéristique de sa philosophie. L'analyse des positions moyennes en possession "
        f"(Fig. 2) révèle plusieurs éléments tactiques déterminants.\n\n"
        f"Absence d'avant-centre traditionnel — Le positionnement des attaquants confirme "
        f"l'approche sans numéro 9 fixe. Dembélé et Kvaratskhelia se projettent depuis les ailes "
        f"tandis que Doué occupe un rôle hybride entre milieu offensif et faux 9. Cette "
        f"configuration favorise la mobilité et l'occupation des demi-espaces, au détriment "
        f"d'une présence fixe dans la surface adverse.\n\n"
        f"Asymétrie latérale — Hakimi pousse très haut sur le flanc droit, "
        f"formant un axe privilégié avec Dembélé. À gauche, Hernández adopte un "
        f"positionnement nettement plus conservateur que Nuno Mendes (absent), créant "
        f"une asymétrie notable dans l'animation offensive parisienne.\n\n"
        f"Pressing et intensité — Les données physiques révèlent que le PSG a parcouru "
        f"{d['psg_dist_out']:.1f} km hors possession contre {d['psg_dist_in']:.1f} km en "
        f"possession, signe d'un pressing agressif à la perte du ballon. Les "
        f"{d['psg_sprints']:.2f} km de sprints confirment cette intensité.\n\n"
        f"Le tournant — Mené 2-0 à la mi-temps après les buts de Szymański (8') et "
        f"Lepaul (37'), l'entrée de Ferran Torres s'avère décisive. L'attaquant espagnol "
        f"égalise d'un doublé (70', 81'), illustrant la profondeur de banc du PSG et "
        f"la capacité d'adaptation tactique de Luis Enrique."
    )

    pdf.set_xy(15, 129)
    pdf.set_font(FONT, "", 8)
    pdf.set_text_color(50, 50, 50)
    pdf.multi_cell(180, 4.2, text_p1)

    # ═══ PAGE 2 ═══════════════════════════════════════════════════════════
    pdf.add_page()

    # En-tête page 2 (bande bleue fine)
    pdf.set_fill_color(8, 95, 255)
    pdf.rect(0, 0, 210, 3, "F")

    pdf.section_bar(8, "Focus — Valentin Rongier")

    # Info joueur
    pdf.set_xy(15, 17)
    pdf.set_font(FONT, "", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(180, 4, "#21 · Milieu de terrain · Stade Rennais FC · 31 ans · France")

    # Graphiques
    pdf.image(os.path.join(tmp, "radar.png"), x=5, y=24, w=100)
    pdf.image(os.path.join(tmp, "phys.png"), x=108, y=30, w=94)

    # Légendes
    pdf.fig_caption(5, 114, 100, "Fig. 3 — Radar Rongier vs Vitinha (PSG)")
    pdf.fig_caption(108, 92, 94, "Fig. 4 — Profil physique : possession vs hors possession")

    # Titre analyse
    pdf.section_bar(100, "Analyse de la performance")

    # Texte d'analyse page 2
    text_p2 = (
        f"Valentin Rongier a livré une prestation de très haut niveau dans l'entrejeu rennais "
        f"face au milieu parisien composé de Vitinha, João Neves et Zaïre-Emery.\n\n"
        f"Profil polyvalent — Le radar comparatif avec Vitinha (Fig. 3) illustre la "
        f"complémentarité des deux profils. Si le Portugais conserve un avantage dans la "
        f"création et la précision technique, Rongier domine nettement dans le registre "
        f"défensif avec {d['tackles_interc']} tacles et interceptions combinés, "
        f"{d['recoveries']} récupérations de balle et {d['clearances']} dégagements.\n\n"
        f"Excellence défensive — Rongier se classe dans le top 3 du match sur plusieurs "
        f"catégories défensives. Avec {d['passes_ok']} passes réussies sur "
        f"{d['passes_total']} tentées ({d['passes_pct']}%), il assure également une "
        f"distribution fiable depuis l'entrejeu, ancrant la construction rennaise.\n\n"
        f"Volume physique — Avec {d['rong_dist']:.1f} km parcourus au total, Rongier "
        f"affiche un volume de course conséquent. Le profil par intensité (Fig. 4) montre "
        f"un ratio hors possession / en possession de ×{d['rong_ratio']:.1f}, révélateur "
        f"de son implication dans le pressing collectif. La répartition confirme un milieu "
        f"récupérateur actif dans la couverture des espaces, avec une prédominance de la "
        f"course et du jogging hors possession.\n\n"
        f"Arrivé de l'OM pour 5.5M€ à l'été 2025, Rongier confirme par cette performance "
        f"face au PSG son statut de cadre de l'entrejeu rennais. Son profil de milieu complet, "
        f"alliant récupération, distribution et endurance, en fait un élément clé du dispositif."
    )

    pdf.set_xy(15, 109)
    pdf.set_font(FONT, "", 8)
    pdf.set_text_color(50, 50, 50)
    pdf.multi_cell(180, 4.2, text_p2)

    # Sauvegarde
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Rapport_Rennes_PSG.pdf")
    pdf.output(out)
    print(f"PDF généré : {out}")
    return out


if __name__ == "__main__":
    generate()
