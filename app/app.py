import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from data_loader import (load_match_json, get_events_df, load_physical_summary,
                         RENNES_NUMBERS, PSG_NUMBERS, PSG_ID, REN_ID)
# Config
st.set_page_config(
    page_title="Rapport de Match | LIGUE 1+",
    page_icon=":soccer:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Palette de couleurs 
BLUE = "#085FFF"
WHITE = "#FFFFFF"
BG_DARK = "#0B1120"
BG_CARD = "#111B2E"
TEXT_LIGHT = "#E8ECF1"
TEXT_MUTED = "#8B95A5"
RENNES_RED = "#D32F2F"

PLOTLY_DARK = dict(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color=TEXT_LIGHT, family='Inter, Arial, sans-serif'),
)

LOGO_REN = (
    "https://thumb.wikimedia.org/wikipedia/fr/thumb/e/e9/Logo_Stade_Rennais_FC.svg/"
    "langfr-250px-Logo_Stade_Rennais_FC.svg.png"
    "?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail"
)
LOGO_PSG = (
    "https://thumb.wikimedia.org/wikipedia/fr/thumb/f/ff/Logo_Paris_Saint-Germain_2024.svg/"
    "langfr-250px-Logo_Paris_Saint-Germain_2024.svg.png"
    "?utm_source=fr.wikipedia.org&utm_campaign=parser&utm_content=thumbnail"
)



def section_title(text):
    """Affiche un titre de section stylisé avec bordure bleue."""
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)

# Fonction de filtrage des données par rapport à la période selectionnée
def get_period_ids(periode):
    """Convertit le choix utilisateur en IDs Opta et Physical Summary."""
    mapping = {"Match complet": [1, 2], "1ère mi-temps": [1], "2ème mi-temps": [2]}
    periods = mapping.get(periode, [1, 2])
    phys_id = {(1,): 1, (2,): 2, (1, 2): 100}.get(tuple(periods), 100)
    return periods, phys_id


def pitch_shapes(full=True):
    """Retourne les formes du terrain (coordonnées Opta : x 0-100, y 0-100)."""
    shapes = [
        dict(type="rect", x0=0, y0=0, x1=100, y1=100,
             line=dict(color="white", width=2), fillcolor="#2d8a4e", opacity=0.2),
        dict(type="rect", x0=0, y0=21.1, x1=17, y1=78.9, line=dict(color="white", width=1.5)),
        dict(type="rect", x0=0, y0=36.8, x1=5.8, y1=63.2, line=dict(color="white", width=1.5)),
        dict(type="rect", x0=83, y0=21.1, x1=100, y1=78.9, line=dict(color="white", width=1.5)),
        dict(type="rect", x0=94.2, y0=36.8, x1=100, y1=63.2, line=dict(color="white", width=1.5)),
    ]
    if full:
        shapes += [
            dict(type="line", x0=50, y0=0, x1=50, y1=100, line=dict(color="white", width=2)),
            dict(type="circle", x0=11.5, y0=49, x1=12.5, y1=51,
                 fillcolor="white", line=dict(color="white")),
            dict(type="circle", x0=87.5, y0=49, x1=88.5, y1=51,
                 fillcolor="white", line=dict(color="white")),
        ]
    else:
        shapes.append(dict(type="line", x0=50, y0=0, x1=50, y1=100,
                           line=dict(color="white", width=1.5, dash="dot")))
    return shapes


# Chargement des données

@st.cache_data
def load_data():
    data = load_match_json()
    return get_events_df(data), load_physical_summary()

events_df, physical_df = load_data()


st.markdown(f"""
<style>
    .stApp {{ background-color: {BG_DARK}; }}

    .main-header {{
        background: linear-gradient(135deg, {BLUE}, #063FC0);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}
    .main-header h1 {{ color: {WHITE}; font-size: 1.8rem; margin: 0; }}
    .main-header .sub {{ color: {WHITE}; opacity: 0.85; font-size: 0.95rem; }}
    .main-header img {{ height: 3.5rem; }}

    .score-banner {{
        border: 2px solid {BLUE};
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
        margin-bottom: 1.5rem;
        background: {BG_CARD};
    }}
    .score-banner .score {{ font-size: 2.5rem; font-weight: 800; color: {BLUE}; }}
    .score-banner .team {{ font-size: 1.3rem; font-weight: 700; color: {TEXT_LIGHT}; }}
    .score-banner .details {{ color: {TEXT_MUTED}; font-size: 0.85rem; margin-top: 0.4rem; }}

    .section-title {{
        color: {BLUE}; font-weight: 700; font-size: 1.25rem;
        border-left: 4px solid {BLUE}; padding-left: 0.8rem;
        margin: 1.5rem 0 1rem 0;
    }}

    [data-testid="stSidebar"] {{ background-color: #091428; }}
    [data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * {{ color: #0A0A0A !important; }}

    [data-testid="stMetric"] {{
        background: {BG_CARD};
        border: 1px solid rgba(8, 95, 255, 0.35);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    }}
    [data-testid="stMetric"] label {{ color: {TEXT_MUTED} !important; font-weight: 600; }}
    [data-testid="stMetric"] [data-testid="stMetricValue"] {{ color: {WHITE} !important; font-weight: 800; }}
    [data-testid="stMetric"] [data-testid="stMetricDelta"] {{ color: {BLUE} !important; }}

    .stMarkdown, .stCaption, p, span, div {{ color: {TEXT_LIGHT}; }}
    h1, h2, h3, h4, h5, h6 {{ color: {WHITE} !important; }}
    hr {{ border-color: rgba(255,255,255,0.1) !important; }}

    .stSelectbox label, .stRadio label {{ color: {TEXT_LIGHT} !important; }}
    div[data-baseweb="select"] {{ background: {BG_CARD}; }}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="main-header">
    <div>
        <div class="sub">Rapport de Match — Journée 1 • Saison 2026/2027</div>
    </div>
    <img src="https://alloforfait.fr/wp-content/uploads/2026/09/ligue1-plus.png" alt="Ligue 1+">
</div>
""", unsafe_allow_html=True)

#  Bandeau de score
st.markdown(f"""
<div class="score-banner">
    <img src="{LOGO_REN}" alt="Stade Rennais FC" style="height:3rem; vertical-align:middle;">
    <span class="team">Stade Rennais FC</span>
    <span class="score">&ensp;2 — 2&ensp;</span>
    <span class="team">Paris Saint-Germain</span>
    <img src="{LOGO_PSG}" alt="Paris Saint-Germain" style="height:3rem; vertical-align:middle;">
    <div class="details">23 août 2026 • 20h45 • Roazhon Park • Ligue 1 McDonald's</div>
    <div class="details" style="margin-top:0.6rem; font-size:0.9rem; color:#C0C8D4;">
        8' S. Szymański &nbsp;•&nbsp; 37' E. Lepaul &nbsp;|&nbsp; 70' Ferran Torres &nbsp;•&nbsp; 81' Ferran Torres
    </div>
    <div class="details" style="font-style:italic; color:{TEXT_MUTED};">Mi-temps : 2 — 0</div>
</div>
""", unsafe_allow_html=True)

# BARRE de navigation

with st.sidebar:
    st.markdown(
        '<div style="text-align:center; margin-bottom:1.5rem;">'
        '<img src="https://thumb.wikimedia.org/wikipedia/fr/thumb/f/fa/Logo_Ligue_1%2B_%28Ic%C3%B4ne%29.svg/960px-Logo_Ligue_1%2B_%28Ic%C3%B4ne%29.svg.png?utm_source=fr.wikipedia.org&utm_campaign=index&utm_content=thumbnail" '
        'style="height:4rem;">'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Navigation")
    section = st.radio(
        "Section",
        ["Résumé du match", "La patte Luis Enrique", "Focus sur Valentin Rongier"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    periode = st.selectbox("Période", ["Match complet", "1ère mi-temps", "2ème mi-temps"])

# FILTRE PERIODE

selected_periods, p_id = get_period_ids(periode)
evts = events_df[events_df['periodId'].isin(selected_periods)]

#  ONGLET 1 : Résumé du match

if section == "Résumé du match":
    section_title("Résumé du match")

    # --- Stats comparatives ---
    def team_stat(type_id, team, outcome=None):
        mask = (evts['typeId'] == type_id) & (evts['team'] == team)
        if outcome is not None:
            mask = mask & (evts['outcome'] == outcome)
        return int(mask.sum())

    passes_ren = team_stat(1, 'Rennes')
    passes_ren_ok = team_stat(1, 'Rennes', 1)
    passes_psg = team_stat(1, 'PSG')
    passes_psg_ok = team_stat(1, 'PSG', 1)

    shots_ren = len(evts[(evts['team'] == 'Rennes') & (evts['typeId'].isin([13, 14, 15, 16]))])
    shots_psg = len(evts[(evts['team'] == 'PSG') & (evts['typeId'].isin([13, 14, 15, 16]))])
    shots_on_ren = len(evts[(evts['team'] == 'Rennes') & (evts['typeId'].isin([15, 16]))])
    shots_on_psg = len(evts[(evts['team'] == 'PSG') & (evts['typeId'].isin([15, 16]))])

    corners_ren = team_stat(6, 'Rennes', outcome=1)
    corners_psg = team_stat(6, 'PSG', outcome=1)
    fouls_ren = team_stat(4, 'Rennes', outcome=0)
    fouls_psg = team_stat(4, 'PSG', outcome=0)

    poss_ren = round(100 * passes_ren / (passes_ren + passes_psg)) if (passes_ren + passes_psg) > 0 else 50
    poss_psg = 100 - poss_ren

    # Distance parcourue (physical summary)
    ren_team = physical_df[
        (physical_df['team'] == 'Rennes') & (physical_df['level'] == 'team') & (physical_df['period'] == p_id)
    ]
    psg_team_phys = physical_df[
        (physical_df['team'] == 'PSG') & (physical_df['level'] == 'team') & (physical_df['period'] == p_id)
    ]
    dist_ren = ren_team.iloc[0]['totalDistance'] / 1000 if not ren_team.empty else 0
    dist_psg = psg_team_phys.iloc[0]['totalDistance'] / 1000 if not psg_team_phys.empty else 0

    stats = [
        ("Possession", f"{poss_ren}%", f"{poss_psg}%"),
        ("Passes (réussies)", f"{passes_ren_ok}/{passes_ren}", f"{passes_psg_ok}/{passes_psg}"),
        ("Tirs (cadrés)", f"{shots_ren} ({shots_on_ren})", f"{shots_psg} ({shots_on_psg})"),
        ("Corners", str(corners_ren), str(corners_psg)),
        ("Fautes", str(fouls_ren), str(fouls_psg)),
        ("Distance (km)", f"{dist_ren:.1f}", f"{dist_psg:.1f}"),
    ]

    fig = go.Figure()
    for i, (label, val_ren, val_psg) in enumerate(stats):
        num_ren = float(val_ren.split('/')[0].split('(')[0].replace('%', '').strip())
        num_psg = float(val_psg.split('/')[0].split('(')[0].replace('%', '').strip())
        total = num_ren + num_psg if num_ren + num_psg > 0 else 1
        pct_ren = num_ren / total
        pct_psg = num_psg / total

        fig.add_trace(go.Bar(
            y=[label], x=[-pct_ren], orientation='h',
            marker=dict(color=RENNES_RED, line=dict(color='#B71C1C', width=1.5)),
            text=val_ren, textposition='inside',
            textfont=dict(color='white', size=13), name='Rennes',
            showlegend=(i == 0),
        ))
        fig.add_trace(go.Bar(
            y=[label], x=[pct_psg], orientation='h',
            marker=dict(color=BLUE, line=dict(color='#0040A0', width=1.5)),
            text=val_psg, textposition='inside',
            textfont=dict(color='white', size=13), name='PSG',
            showlegend=(i == 0),
        ))

    fig.update_layout(
        **PLOTLY_DARK,
        barmode='overlay',
        height=280,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(visible=False, range=[-1.1, 1.1]),
        yaxis=dict(autorange='reversed', tickfont=dict(color=TEXT_LIGHT, size=12)),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5,
                    font=dict(color=TEXT_LIGHT)),
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- Compositions d'équipe ---
    st.markdown("---")
    section_title("Compositions")

    lineups = events_df[events_df['typeId'] == 34]
    pos_labels = {'1': 'G', '2': 'DEF', '3': 'MIL', '4': 'ATT', '5': 'RMP'}

    col_ren, col_psg = st.columns(2)
    for col, team_name, team_id, num_map, logo in [
        (col_ren, 'Stade Rennais', REN_ID, RENNES_NUMBERS, LOGO_REN),
        (col_psg, 'Paris Saint-Germain', PSG_ID, PSG_NUMBERS, LOGO_PSG),
    ]:
        lineup_evt = lineups[lineups['contestantId'] == team_id]
        with col:
            color = RENNES_RED if team_name == 'Stade Rennais' else BLUE
            st.markdown(
                f'<div style="text-align:center; font-weight:700; color:{color}; font-size:1.1rem; margin-bottom:0.5rem;">'
                f'<img src="{logo}" style="height:1.8rem; vertical-align:middle; margin-right:0.4rem;">'
                f'{team_name}</div>',
                unsafe_allow_html=True,
            )

            if not lineup_evt.empty:
                evt = lineup_evt.iloc[0]
                numbers = [int(x.strip()) for x in str(evt.get('q_59', '')).split(',') if x.strip().isdigit()]
                positions = [x.strip() for x in str(evt.get('q_44', '')).split(',')]
                orders = [x.strip() for x in str(evt.get('q_131', '')).split(',')]

                starters_html = ""
                subs_html = ""
                for j, num in enumerate(numbers):
                    name = num_map.get(num, f"#{num}")
                    pos = pos_labels.get(positions[j], '') if j < len(positions) else ''
                    order = orders[j] if j < len(orders) else '0'
                    line = (
                        f'<span style="color:{TEXT_MUTED}; font-size:0.85rem;">{pos}</span> '
                        f'<b style="color:{TEXT_LIGHT};">{num}</b> '
                        f'<span style="color:{TEXT_LIGHT};">{name}</span>'
                    )
                    if order != '0':
                        starters_html += f'<div style="padding:0.15rem 0;">{line}</div>'
                    else:
                        subs_html += f'<div style="padding:0.15rem 0;">{line}</div>'

                st.markdown(
                    f'<div style="margin-bottom:0.3rem; font-weight:600; color:{TEXT_LIGHT};">Titulaires</div>'
                    f'{starters_html}',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div style="margin-top:0.6rem; margin-bottom:0.3rem; font-weight:600; color:{TEXT_MUTED};">Remplaçants</div>'
                    f'{subs_html}',
                    unsafe_allow_html=True,
                )
            else:
                starters = {k: v for k, v in list(num_map.items())[:11]}
                subs = {k: v for k, v in list(num_map.items())[11:]}
                st.markdown("**Titulaires**")
                for num, name in starters.items():
                    st.markdown(f"**{num}** {name}")
                st.markdown("**Remplaçants**", help="Joueurs entrés en jeu")
                for num, name in subs.items():
                    st.markdown(f"**{num}** {name}")


#  ONGLET 2 : La patte Luis Enrique

elif section == "La patte Luis Enrique":
    section_title("La patte Luis Enrique — Phase offensive")

    # --- Positions moyennes PSG en possession ---
    psg_off = events_df[
        (events_df['team'] == 'PSG') &
        (events_df['playerName'].notna()) &
        (events_df['x'].notna()) &
        (events_df['typeId'].isin([1, 2, 3, 13, 14, 15, 16])) &
        (events_df['periodId'].isin(selected_periods))
    ]
    avg_pos = psg_off.groupby('playerName').agg(
        x_mean=('x', 'mean'),
        y_mean=('y', 'mean'),
        nb_actions=('x', 'count')
    ).reset_index()
    avg_pos = avg_pos[avg_pos['nb_actions'] >= 3]

    # Stats physiques individuelles PSG
    psg_players_phys = physical_df[
        (physical_df['team'] == 'PSG') &
        (physical_df['level'] == 'player') &
        (physical_df['period'] == p_id)
    ][['playerName', 'totalDistance', 'distanceSprinting', 'distanceHighSpeedRunning',
       'topSpeed', 'totalDistanceInPossession', 'totalDistanceOutPossession']].copy()
    avg_pos = avg_pos.merge(psg_players_phys, on='playerName', how='left')

    # Terrain complet
    fig = go.Figure()

    # Rond central
    theta = np.linspace(0, 2 * np.pi, 80)
    fig.add_trace(go.Scatter(
        x=50 + 9.15 * np.cos(theta), y=50 + 9.15 * np.sin(theta),
        mode='lines', line=dict(color='white', width=1.5), showlegend=False,
    ))

    # Hover data (distances converties en km, vitesse en km/h)
    hover_cols = avg_pos[['playerName', 'nb_actions',
                          'totalDistance', 'distanceSprinting',
                          'distanceHighSpeedRunning', 'topSpeed',
                          'totalDistanceInPossession', 'totalDistanceOutPossession']].copy()
    hover_cols['totalDistance'] = (hover_cols['totalDistance'].fillna(0) / 1000).round(2)
    hover_cols['distanceSprinting'] = (hover_cols['distanceSprinting'].fillna(0) / 1000).round(2)
    hover_cols['distanceHighSpeedRunning'] = (hover_cols['distanceHighSpeedRunning'].fillna(0) / 1000).round(2)
    hover_cols['topSpeed'] = (hover_cols['topSpeed'].fillna(0) * 3.6).round(1)
    hover_cols['totalDistanceInPossession'] = (hover_cols['totalDistanceInPossession'].fillna(0) / 1000).round(2)
    hover_cols['totalDistanceOutPossession'] = (hover_cols['totalDistanceOutPossession'].fillna(0) / 1000).round(2)

    fig.add_trace(go.Scatter(
        x=avg_pos['x_mean'],
        y=avg_pos['y_mean'],
        mode='markers+text',
        marker=dict(
            size=avg_pos['nb_actions'].clip(upper=100) * 0.4 + 14,
            color=BLUE,
            line=dict(color='white', width=2),
            opacity=0.9,
        ),
        text=avg_pos['playerName'].str.split('.').str[-1].str.strip(),
        textposition='top center',
        textfont=dict(size=11, color='white', family='Arial Black'),
        customdata=np.stack([
            hover_cols['playerName'],
            hover_cols['nb_actions'],
            hover_cols['totalDistance'],
            hover_cols['distanceSprinting'],
            hover_cols['distanceHighSpeedRunning'],
            hover_cols['topSpeed'],
            hover_cols['totalDistanceInPossession'],
            hover_cols['totalDistanceOutPossession'],
        ], axis=-1),
        hovertemplate=(
            '<b>%{customdata[0]}</b><br>'
            '───────────────<br>'
            'Actions en possession: %{customdata[1]}<br>'
            '───────────────<br>'
            '<b>Stats physiques</b><br>'
            'Distance totale: %{customdata[2]} km<br>'
            '  ↳ En poss.: %{customdata[6]} km<br>'
            '  ↳ Hors poss.: %{customdata[7]} km<br>'
            'Sprints: %{customdata[3]} km<br>'
            'Haute intensité: %{customdata[4]} km<br>'
            '<extra></extra>'
        ),
        showlegend=False,
    ))

    fig.update_layout(
        height=480,
        margin=dict(l=5, r=5, t=20, b=5),
        xaxis=dict(range=[-2, 102], visible=False, scaleanchor='y'),
        yaxis=dict(range=[-2, 102], visible=False),
        shapes=pitch_shapes(full=True),
        plot_bgcolor='#1a6b35',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=TEXT_LIGHT),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Position moyenne des joueurs du PSG en possession (phase offensive) — "
        "On remarque la volonté de surcharger les côtés, et l'absence réel de vrai attaquant de pointe, "
        "Ousmane Dembelé puis Ferran Torres se positionnent souvent dans le demi-espace droit. "
        "Notons l'abscence de Nuno Mendes, qui est notable sur la position de Lucas Hernandez "
        "qui a un profil beaucoup plus défensif et moins porté vers l'avant que le latéral gauche portugais."
    )

    st.markdown("---")

    # --- Pressing & Possession PSG ---
    section_title("Pressing & Possession")

    psg_team = physical_df[
        (physical_df['team'] == 'PSG') &
        (physical_df['level'] == 'team') &
        (physical_df['period'] == p_id)
    ]

    if not psg_team.empty:
        t = psg_team.iloc[0]
        passes_psg_le = len(evts[(evts['team'] == 'PSG') & (evts['typeId'] == 1)])
        passes_ren_le = len(evts[(evts['team'] == 'Rennes') & (evts['typeId'] == 1)])
        poss_psg_le = round(100 * passes_psg_le / (passes_psg_le + passes_ren_le)) if (passes_psg_le + passes_ren_le) > 0 else 50

        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Possession", f"{poss_psg_le}%")
        with col2:
            st.metric("Distance totale", f"{t['totalDistance']/1000:.1f} km")
        with col3:
            st.metric("En possession", f"{t['totalDistanceInPossession']/1000:.1f} km")
        with col4:
            st.metric("Hors possession", f"{t['totalDistanceOutPossession']/1000:.1f} km")
        with col5:
            st.metric("Sprints", f"{t['distanceSprinting']/1000:.2f} km")

        # Barres comparatives possession vs hors possession
        chart_data = [
            ("Distance totale", t['totalDistanceInPossession'] / 1000, t['totalDistanceOutPossession'] / 1000),
            ("Sprints", t['distanceSprintingInPossession'] / 1000, t['distanceSprintingOutPossession'] / 1000),
            ("Haute intensité", t['distanceHighSpeedRunningInPossession'] / 1000, t['distanceHighSpeedRunningOutPossession'] / 1000),
        ]

        col_a, col_b, col_c = st.columns(3)
        for col, (title, val_in, val_out) in zip([col_a, col_b, col_c], chart_data):
            fig_c = go.Figure()
            fig_c.add_trace(go.Bar(
                x=['En poss.'], y=[val_in], name='En possession',
                marker=dict(color=BLUE, line=dict(color='#0040A0', width=1.5)),
                showlegend=False,
            ))
            fig_c.add_trace(go.Bar(
                x=['Hors poss.'], y=[val_out], name='Hors possession',
                marker=dict(color=RENNES_RED, line=dict(color='#B71C1C', width=1.5)),
                showlegend=False,
            ))
            for x_val, y_val, clr in [('En poss.', val_in, '#0040A0'), ('Hors poss.', val_out, '#B71C1C')]:
                fig_c.add_annotation(
                    x=x_val, y=y_val, text=f"<b>{y_val:.2f}</b>",
                    showarrow=False, yshift=14,
                    font=dict(size=11, color=TEXT_LIGHT),
                    bgcolor=BG_CARD, bordercolor=clr, borderwidth=1.5, borderpad=3,
                )
            fig_c.update_layout(
                **PLOTLY_DARK,
                title=dict(text=title, font=dict(size=14, color=TEXT_LIGHT), x=0.5),
                height=300,
                margin=dict(l=10, r=10, t=40, b=10),
                yaxis_title="km",
            )
            col.plotly_chart(fig_c, use_container_width=True)

        st.caption(
            "Distances parcourues par le PSG en possession (bleu) vs hors possession (rouge) - "
            "On remarque une intensité et une distance parcourues plus élévées sans ballon, "
            "notamment pas le travail de pressing des joueurs à la perte du ballon."
        )


#  ONGLET 3 : Focus sur Valentin Rongier

elif section == "Focus sur Valentin Rongier":
    section_title("Focus sur Valentin Rongier")

    # --- Fiche joueur ---
    col_img, col_info = st.columns([1, 2])
    with col_img:
        st.markdown(
            '<div style="text-align:center;">'
            '<img src="https://s3.eu-west-3.amazonaws.com/ligue1.image/players/2026/all/player_official_2026_150_193539-400x300.png" '
            f'style="width:100%; max-width:280px; border-radius:12px; border:3px solid {RENNES_RED};">'
            '</div>',
            unsafe_allow_html=True,
        )
    with col_info:
        st.markdown(f"""
        <div style="padding:1rem 0;">
            <div style="font-size:1.8rem; font-weight:800; color:{RENNES_RED};">Valentin Rongier</div>
            <div style="font-size:1rem; color:{TEXT_MUTED}; margin-top:0.3rem;">
                <b style="color:{TEXT_LIGHT};">#21</b> &nbsp;•&nbsp; Milieu de terrain &nbsp;•&nbsp; Stade Rennais FC
            </div>
            <div style="margin-top:0.6rem;">
                <span style="background:{BG_CARD}; border:1px solid rgba(255,255,255,0.15); border-radius:6px; padding:0.25rem 0.6rem; margin-right:0.5rem; font-size:0.9rem; color:{TEXT_LIGHT};">31 ans</span>
                <span style="background:{BG_CARD}; border:1px solid rgba(255,255,255,0.15); border-radius:6px; padding:0.25rem 0.6rem; margin-right:0.5rem; font-size:0.9rem; color:{TEXT_LIGHT};">France</span>
                <span style="background:{BG_CARD}; border:1px solid rgba(255,255,255,0.15); border-radius:6px; padding:0.25rem 0.6rem; font-size:0.9rem; color:{TEXT_LIGHT};">Droitier</span>
            </div>
            <div style="margin-top:0.8rem; font-size:0.95rem; color:{TEXT_MUTED}; line-height:1.6;">
                Vendu par l'OM au Stade Rennais pour 5.5 millions d'euros en juillet 2025, Valentin Rongier occupe un rôle de milieu défensif.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # --- Podium : catégories quand Rongier est dans le top 3 ---
    section_title("Classement du match")

    all_players = evts[evts['playerName'].notna()]['playerName'].unique()
    rongier_name = 'V. Rongier'

    # Calcul des stats pour tous les joueurs
    player_rankings = {}
    for pname in all_players:
        pev = evts[evts['playerName'] == pname]
        p_passes = pev[pev['typeId'] == 1]
        p_passes_ok = len(p_passes[p_passes['outcome'] == 1])
        p_phys = physical_df[
            (physical_df['playerName'] == pname) &
            (physical_df['level'] == 'player') &
            (physical_df['period'] == p_id)
        ]
        player_rankings[pname] = {
            'Passes réussies': p_passes_ok,
            'Passes clés': len(p_passes[p_passes['q_210'].notna()]) if 'q_210' in p_passes.columns else 0,
            'Passes progressives': len(p_passes[p_passes['q_155'].notna()]) if 'q_155' in p_passes.columns else 0,
            'Tacles réussis': len(pev[(pev['typeId'] == 7) & (pev['outcome'] == 1)]),
            'Interceptions': len(pev[pev['typeId'] == 8]),
            'Tacles + Interceptions': len(pev[(pev['typeId'] == 7) & (pev['outcome'] == 1)]) + len(pev[pev['typeId'] == 8]),
            'Dégagements': len(pev[pev['typeId'] == 12]),
            'Duels aériens gagnés': len(pev[(pev['typeId'] == 44) & (pev['outcome'] == 1)]),
            'Actions défensives': len(pev[pev['typeId'].isin([49, 10])]),
            'Dribbles réussis': len(pev[(pev['typeId'] == 3) & (pev['outcome'] == 1)]),
            'Distance (km)': round(p_phys.iloc[0]['totalDistance'] / 1000, 2) if not p_phys.empty else 0,
            'Sprints (km)': round(p_phys.iloc[0]['distanceSprinting'] / 1000, 3) if not p_phys.empty else 0,
            'Haute intensité (km)': round(p_phys.iloc[0]['distanceHighSpeedRunning'] / 1000, 3) if not p_phys.empty else 0,
        }

    # Trouver les catégories où Rongier est dans le top 3
    podium_cats = []
    for cat in player_rankings.get(rongier_name, {}).keys():
        rongier_val = player_rankings[rongier_name][cat]
        if rongier_val == 0:
            continue
        sorted_players = sorted(player_rankings.keys(), key=lambda p: player_rankings[p][cat], reverse=True)
        rank = next(i for i, p in enumerate(sorted_players) if p == rongier_name) + 1
        if rank <= 3:
            top3 = [(p, player_rankings[p][cat]) for p in sorted_players[:3]]
            podium_cats.append((cat, rank, rongier_val, top3))

    if podium_cats:
        podium_cats.sort(key=lambda x: x[1])
        medal_colors = {1: '#FFD700', 2: '#C0C0C0', 3: '#CD7F32'}
        cols_pod = st.columns(min(len(podium_cats), 4))

        for idx, (cat, rank, val, top3) in enumerate(podium_cats):
            with cols_pod[idx % min(len(podium_cats), 4)]:
                rank_label = f"{rank}{'er' if rank == 1 else 'e'}"
                medal_color = medal_colors.get(rank, BLUE)

                podium_html = ''
                for pos, (pname, pval) in enumerate(top3):
                    is_rongier = pname == rongier_name
                    weight = '800' if is_rongier else '400'
                    name_color = WHITE if is_rongier else TEXT_MUTED
                    bg = 'rgba(8, 95, 255, 0.15)' if is_rongier else 'transparent'
                    podium_html += (
                        f'<div style="display:flex; justify-content:space-between; align-items:center; '
                        f'padding:0.2rem 0.4rem; border-radius:4px; background:{bg}; font-size:0.8rem;">'
                        f'<span style="color:{TEXT_MUTED};">{pos+1}.</span>'
                        f'<span style="color:{name_color}; font-weight:{weight}; flex:1; margin-left:0.3rem;">{pname}</span>'
                        f'<span style="color:{TEXT_LIGHT}; font-weight:600;">{pval}</span>'
                        f'</div>'
                    )

                st.markdown(
                    f'<div style="background:{BG_CARD}; border:2px solid {BLUE}; border-radius:10px; padding:0.8rem; text-align:center; margin-bottom:0.8rem;">'
                    f'<div style="display:inline-block; background:{medal_color}; color:#0B1120; font-weight:800; font-size:0.75rem; padding:0.15rem 0.5rem; border-radius:12px;">{rank_label}</div>'
                    f'<div style="font-size:0.95rem; font-weight:700; color:{TEXT_LIGHT}; margin-top:0.4rem;">{cat}</div>'
                    f'<div style="font-size:1.6rem; font-weight:800; color:{BLUE}; margin:0.2rem 0;">{val}</div>'
                    f'<div style="text-align:left; margin-top:0.3rem;">{podium_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        st.caption(f"Classement de V. Rongier parmi les {len(all_players)} joueurs du match ({periode.lower()})")

    st.markdown("---")

    # --- Événements et physique de Rongier ---
    rongier_evts = events_df[
        (events_df['playerName'] == 'V. Rongier') &
        (events_df['periodId'].isin(selected_periods))
    ]
    rongier_phys = physical_df[
        (physical_df['playerName'] == 'V. Rongier') &
        (physical_df['level'] == 'player') &
        (physical_df['period'] == p_id)
    ]

    # --- Radar Chart : Rongier vs un milieu sélectionné ---
    all_mids = {
        'A. Thomasson': 'Rennes', 'S. Szymański': 'Rennes',
        'Vitinha': 'PSG', 'João Neves': 'PSG', 'W. Zaïre-Emery': 'PSG', 'Fabián Ruiz': 'PSG',
    }
    compare_player = st.selectbox(
        "Comparer avec",
        list(all_mids.keys()),
        format_func=lambda x: f"{x} ({all_mids[x]})",
    )

    def player_radar_stats(df, player_name):
        """Calcule les stats radar pour un joueur donné."""
        p = df[df['typeId'] == 1]
        kp = len(p[p['q_210'].notna()]) if 'q_210' in p.columns else 0
        player_phys = physical_df[
            (physical_df['playerName'] == player_name) &
            (physical_df['level'] == 'player') &
            (physical_df['period'] == p_id)
        ]
        dist = round(player_phys.iloc[0]['totalDistance'] / 1000, 1) if not player_phys.empty else 0
        return {
            'Passes réussies': len(p[p['outcome'] == 1]),
            'Précision (%)': round(100 * len(p[p['outcome'] == 1]) / len(p)) if len(p) > 0 else 0,
            'Passes clés': kp,
            'Tacles + Interc.': len(df[(df['typeId'] == 7) & (df['outcome'] == 1)]) + len(df[df['typeId'] == 8]),
            'Dégagements': len(df[df['typeId'] == 12]),
            'Duels aériens': len(df[(df['typeId'] == 44) & (df['outcome'] == 1)]),
            'Actions déf.': len(df[df['typeId'].isin([49, 10])]),
            'Dribbles': len(df[(df['typeId'] == 3) & (df['outcome'] == 1)]),
            'Distance (km)': dist,
        }

    rongier_stats = player_radar_stats(rongier_evts, 'V. Rongier')
    compare_evts = events_df[
        (events_df['playerName'] == compare_player) &
        (events_df['periodId'].isin(selected_periods))
    ]
    compare_stats = player_radar_stats(compare_evts, compare_player)

    # Normalisation pour le radar
    categories = list(rongier_stats.keys())
    max_vals = [max(rongier_stats[c], compare_stats[c], 1) for c in categories]
    rongier_norm = [rongier_stats[c] / m * 100 for c, m in zip(categories, max_vals)]
    compare_norm = [compare_stats[c] / m * 100 for c, m in zip(categories, max_vals)]

    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=rongier_norm + [rongier_norm[0]],
        theta=categories + [categories[0]],
        fill='toself',
        fillcolor='rgba(211, 47, 47, 0.15)',
        line=dict(color=RENNES_RED, width=2.5),
        name='V. Rongier',
        customdata=[f"{rongier_stats[c]}" for c in categories] + [f"{rongier_stats[categories[0]]}"],
        hovertemplate='<b>%{theta}</b>: %{customdata}<extra>Rongier</extra>',
    ))
    fig_radar.add_trace(go.Scatterpolar(
        r=compare_norm + [compare_norm[0]],
        theta=categories + [categories[0]],
        fill='toself',
        fillcolor=f'rgba({",".join(str(int(BLUE[i:i+2], 16)) for i in (1,3,5))}, 0.08)',
        line=dict(color=BLUE, width=2, dash='dash'),
        name=compare_player,
        customdata=[f"{compare_stats[c]}" for c in categories] + [f"{compare_stats[categories[0]]}"],
        hovertemplate='<b>%{theta}</b>: %{customdata}<extra>' + compare_player + '</extra>',
    ))

    fig_radar.update_layout(
        **PLOTLY_DARK,
        polar=dict(
            radialaxis=dict(visible=False, range=[0, 115]),
            angularaxis=dict(tickfont=dict(size=11, color=TEXT_LIGHT)),
            bgcolor='rgba(0,0,0,0)',
        ),
        height=480,
        margin=dict(l=80, r=80, t=40, b=40),
        legend=dict(orientation='h', yanchor='bottom', y=-0.18, xanchor='center', x=0.5,
                    font=dict(size=12, color=TEXT_LIGHT)),
    )

    col_radar, col_detail = st.columns([3, 2])
    with col_radar:
        st.plotly_chart(fig_radar, use_container_width=True)
    with col_detail:
        st.markdown(f"**Rongier vs {compare_player}**")
        for cat in categories:
            val_r = rongier_stats[cat]
            val_c = compare_stats[cat]
            delta = val_r - val_c
            sign = "+" if delta > 0 else ""
            clr = "#4CAF50" if delta > 0 else ("#EF5350" if delta < 0 else TEXT_MUTED)
            st.markdown(
                f'<div style="display:flex; justify-content:space-between; padding:0.3rem 0; border-bottom:1px solid rgba(255,255,255,0.08); font-size:0.9rem;">'
                f'<span style="flex:2; color:{TEXT_LIGHT};">{cat}</span>'
                f'<span style="flex:1; text-align:center; color:{TEXT_LIGHT};"><b>{val_r}</b> vs {val_c}</span>'
                f'<span style="flex:1; text-align:right; color:{clr}; font-size:0.85rem;">({sign}{delta:.0f})</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.caption(f"Comparaison Rongier vs {compare_player} ({all_mids[compare_player]})")

    st.markdown("---")

    # --- Cartes des passes + actions défensives ---
    section_title("Cartographie des actions")
    half_pitch = pitch_shapes(full=False)

    col_pass, col_def = st.columns(2)

    with col_pass:
        st.markdown("**Carte des passes**")
        fig_pass = go.Figure()

        passes_df = rongier_evts[rongier_evts['typeId'] == 1].copy()
        passes_ok_df = passes_df[passes_df['outcome'] == 1]
        passes_ko_df = passes_df[passes_df['outcome'] == 0]

        # Passes réussies (trait vert, jaune si progressive)
        for _, p in passes_ok_df.iterrows():
            end_x = float(p.get('q_140', p['x'])) if pd.notna(p.get('q_140')) else p['x']
            end_y = float(p.get('q_141', p['y'])) if pd.notna(p.get('q_141')) else p['y']
            is_prog = pd.notna(p.get('q_155')) if 'q_155' in p.index else False
            fig_pass.add_trace(go.Scatter(
                x=[p['x'], end_x], y=[p['y'], end_y], mode='lines',
                line=dict(color='#FFD600' if is_prog else '#4CAF50', width=2.5 if is_prog else 1.5),
                showlegend=False, hoverinfo='skip',
            ))

        # Passes ratées (trait rouge pointillé)
        for _, p in passes_ko_df.iterrows():
            end_x = float(p.get('q_140', p['x'])) if pd.notna(p.get('q_140')) else p['x']
            end_y = float(p.get('q_141', p['y'])) if pd.notna(p.get('q_141')) else p['y']
            fig_pass.add_trace(go.Scatter(
                x=[p['x'], end_x], y=[p['y'], end_y], mode='lines',
                line=dict(color='#EF5350', width=1.5, dash='dot'),
                showlegend=False, hoverinfo='skip',
            ))

        # Points de départ
        fig_pass.add_trace(go.Scatter(
            x=passes_ok_df['x'], y=passes_ok_df['y'], mode='markers',
            marker=dict(size=5, color='#4CAF50', line=dict(color='white', width=0.5)),
            name='Réussie', hovertemplate='%{x:.0f}, %{y:.0f}<extra>Passe réussie</extra>',
        ))
        fig_pass.add_trace(go.Scatter(
            x=passes_ko_df['x'], y=passes_ko_df['y'], mode='markers',
            marker=dict(size=5, color='#EF5350', symbol='x', line=dict(color='white', width=0.5)),
            name='Ratée', hovertemplate='%{x:.0f}, %{y:.0f}<extra>Passe ratée</extra>',
        ))

        # Légende passe progressive
        prog_passes = passes_df[passes_df.get('q_155', pd.Series(dtype='object')).notna()] if 'q_155' in passes_df.columns else pd.DataFrame()
        if not prog_passes.empty:
            fig_pass.add_trace(go.Scatter(
                x=[None], y=[None], mode='lines',
                line=dict(color='#FFD600', width=2.5), name='Progressive',
            ))

        fig_pass.update_layout(
            height=380, margin=dict(l=5, r=5, t=5, b=5),
            xaxis=dict(range=[-2, 102], visible=False, scaleanchor='y'),
            yaxis=dict(range=[-2, 102], visible=False),
            shapes=half_pitch, plot_bgcolor='#1a6b35', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=TEXT_LIGHT),
            legend=dict(orientation='h', yanchor='bottom', y=-0.12, xanchor='center', x=0.5,
                        font=dict(size=10, color=TEXT_LIGHT)),
        )
        st.plotly_chart(fig_pass, use_container_width=True)
        st.caption(f"{len(passes_ok_df)} réussies / {len(passes_ko_df)} ratées • {len(prog_passes)} passes progressives")

    # --- Carte des actions défensives ---
    with col_def:
        st.markdown("**Carte des actions défensives**")
        fig_def = go.Figure()

        def_actions = {
            7: ('Tacle', 'circle', '#2196F3'),
            8: ('Interception', 'diamond', '#FF9800'),
            10: ('Block', 'square', '#9C27B0'),
            12: ('Dégagement', 'triangle-up', '#00BCD4'),
            49: ('Récupération', 'star', '#4CAF50'),
            44: ('Duel aérien', 'hexagon', '#795548'),
        }

        for tid, (label, symbol, color) in def_actions.items():
            subset = rongier_evts[(rongier_evts['typeId'] == tid) & (rongier_evts['x'].notna())]
            if subset.empty:
                continue
            won = subset[subset['outcome'] == 1]
            lost = subset[subset['outcome'] == 0]

            if not won.empty:
                fig_def.add_trace(go.Scatter(
                    x=won['x'], y=won['y'], mode='markers',
                    marker=dict(size=11, color=color, symbol=symbol, line=dict(color='white', width=1.5)),
                    name=f'{label} ({len(won)})',
                    hovertemplate=f'<b>{label}</b><br>Min: ' + '%{customdata}<extra>Réussi</extra>',
                    customdata=won['minute'].astype(str) + "'",
                ))
            if not lost.empty:
                fig_def.add_trace(go.Scatter(
                    x=lost['x'], y=lost['y'], mode='markers',
                    marker=dict(size=9, color=color, symbol=symbol, opacity=0.4,
                                line=dict(color='white', width=1)),
                    name=f'{label} raté',
                    hovertemplate=f'<b>{label} raté</b><br>Min: ' + '%{customdata}<extra></extra>',
                    customdata=lost['minute'].astype(str) + "'",
                ))

        fig_def.update_layout(
            height=380, margin=dict(l=5, r=5, t=5, b=5),
            xaxis=dict(range=[-2, 102], visible=False, scaleanchor='y'),
            yaxis=dict(range=[-2, 102], visible=False),
            shapes=half_pitch, plot_bgcolor='#1a6b35', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=TEXT_LIGHT),
            legend=dict(orientation='h', yanchor='bottom', y=-0.18, xanchor='center', x=0.5,
                        font=dict(size=9, color=TEXT_LIGHT)),
        )
        st.plotly_chart(fig_def, use_container_width=True)
        total_def = sum(len(rongier_evts[rongier_evts['typeId'] == t]) for t in def_actions)
        st.caption(f"{total_def} actions défensives au total — Concentration dans sa propre moitié de terrain")

    st.markdown("---")

    # --- Profil physique : possession vs hors possession ---
    section_title("Profil physique — En possession vs Hors possession")

    if not rongier_phys.empty:
        rp = rongier_phys.iloc[0]

        cat_phys = ['Marche', 'Jogging', 'Course', 'Haute int.', 'Sprint']
        in_poss = [
            rp['distanceWalkingInPossession'] / 1000,
            rp['distanceJoggingInPossession'] / 1000,
            rp['distanceLowSpeedRunningInPossession'] / 1000,
            rp['distanceHighSpeedRunningInPossession'] / 1000,
            rp['distanceSprintingInPossession'] / 1000,
        ]
        out_poss = [
            rp['distanceWalkingOutPossession'] / 1000,
            rp['distanceJoggingOutPossession'] / 1000,
            rp['distanceLowSpeedRunningOutPossession'] / 1000,
            rp['distanceHighSpeedRunningOutPossession'] / 1000,
            rp['distanceSprintingOutPossession'] / 1000,
        ]

        fig_bars = go.Figure()
        fig_bars.add_trace(go.Bar(
            x=cat_phys, y=in_poss, name='En possession',
            marker=dict(color=BLUE, line=dict(color='#0040A0', width=1)),
        ))
        fig_bars.add_trace(go.Bar(
            x=cat_phys, y=out_poss, name='Hors possession',
            marker=dict(color=RENNES_RED, line=dict(color='#B71C1C', width=1)),
        ))
        for i, cat in enumerate(cat_phys):
            for val, clr_border in [(in_poss[i], '#0040A0'), (out_poss[i], '#B71C1C')]:
                fig_bars.add_annotation(
                    x=cat, y=val, text=f"<b>{val:.2f}</b>",
                    showarrow=False, yshift=14,
                    font=dict(size=10, color=TEXT_LIGHT),
                    bgcolor=BG_CARD, bordercolor=clr_border, borderwidth=1.5, borderpad=3,
                )
        fig_bars.update_layout(
            **PLOTLY_DARK,
            barmode='group', height=380,
            margin=dict(l=10, r=10, t=30, b=10),
            yaxis_title='km',
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5,
                        font=dict(size=11, color=TEXT_LIGHT)),
        )
        st.plotly_chart(fig_bars, use_container_width=True)
        ratio = rp['totalDistanceOutPossession'] / rp['totalDistanceInPossession'] if rp['totalDistanceInPossession'] > 0 else 0
        st.caption(
            f"Distance totale : {rp['totalDistance']/1000:.1f} km • "
            f"En possession : {rp['totalDistanceInPossession']/1000:.1f} km • "
            f"Hors possession : {rp['totalDistanceOutPossession']/1000:.1f} km (×{ratio:.1f})"
        )


st.markdown("---")
st.caption("Données Opta & Genius Sports — LIGUE 1+ © 2026 LFP - IMAD FARSI")
