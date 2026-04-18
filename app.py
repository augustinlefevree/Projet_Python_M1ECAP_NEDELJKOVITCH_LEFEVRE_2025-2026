import pandas as pd
import dash
from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import dash_bootstrap_components as dbc

# =========================
# Chargement des données
# =========================
df = pd.read_csv("supermarket_sales.csv")
df["Date"] = pd.to_datetime(df["Date"])
df["Week"] = df["Date"].dt.to_period("W").apply(lambda r: r.start_time)

df["Gender"] = df["Gender"].replace({
    "Male": "Homme",
    "Female": "Femme"
})

# =========================
# Initialisation de l'app
# =========================
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
server = app.server
app.title = "Analyse des ventes du supermarché"

# =========================
# Couleurs / styles
# =========================
BACKGROUND = "#0b0f19"
CARD = "#141a26"
TEXT = "#f5f7fa"
SUBTEXT = "#9aa4b2"
BORDER = "1px solid #283042"
BLUE = "#3aa6ff"
PINK = "#ff5c93"

colors_gender = {
    "Homme": BLUE,
    "Femme": PINK
}

card_style = {
    "backgroundColor": CARD,
    "border": BORDER,
    "borderRadius": "18px",
    "padding": "12px",
    "boxShadow": "0 6px 18px rgba(0,0,0,0.25)"
}

kpi_style = {
    "backgroundColor": CARD,
    "border": BORDER,
    "borderRadius": "18px",
    "padding": "10px 14px",
    "height": "95px",
    "display": "flex",
    "flexDirection": "column",
    "justifyContent": "center",
    "boxShadow": "0 6px 18px rgba(0,0,0,0.25)"
}

dropdown_style = {
    "color": "#000"
}

# =========================
# Fonctions
# =========================
def creer_indicateur_total(data):
    montant_total = data["Total"].sum()
    return f"{montant_total:,.2f}".replace(",", " ") + " $"

def creer_indicateur_achats(data):
    return str(data["Invoice ID"].count())

def creer_barres(data):
    achats = (
        data.groupby(["City", "Gender"])["Invoice ID"]
        .count()
        .reset_index(name="Nombre d'achats")
    )

    fig = px.bar(
        achats,
        x="City",
        y="Nombre d'achats",
        color="Gender",
        barmode="group",
        title="Nombre d'achats par ville et par sexe",
        color_discrete_map=colors_gender
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font_color=TEXT,
        title_font_size=15,
        margin=dict(l=20, r=20, t=40, b=20),
        legend_title_text="Sexe",
        xaxis=dict(
            title="Ville",
            gridcolor="#2a3344"
        ),
        yaxis=dict(
            title="Nombre d'achats",
            gridcolor="#2a3344"
        )
    )

    return fig

def creer_diagramme_circulaire(data):
    fig = px.pie(
        data,
        names="Product line",
        title="Répartition des catégories de produits",
        hole=0.5
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font_color=TEXT,
        title_font_size=15,
        margin=dict(l=20, r=20, t=40, b=20),
        legend_title_text="Catégorie"
    )

    return fig

def creer_graphique_evolution(data):
    evolution = (
        data.groupby(["Week", "City"])["Total"]
        .sum()
        .reset_index()
    )

    fig = px.line(
        evolution,
        x="Week",
        y="Total",
        color="City",
        markers=True,
        title="Évolution du montant total des achats par semaine et par ville"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font_color=TEXT,
        title_font_size=15,
        margin=dict(l=20, r=20, t=40, b=20),
        legend_title_text="Ville",
        xaxis=dict(
            title="Semaine",
            gridcolor="#2a3344",
            zerolinecolor="#2a3344"
        ),
        yaxis=dict(
            title="Montant total",
            gridcolor="#2a3344",
            zerolinecolor="#2a3344"
        )
    )

    return fig

# =========================
# Layout
# =========================
app.layout = html.Div(
    style={
        "fontFamily": "Segoe UI, Arial, sans-serif",
        "backgroundColor": BACKGROUND,
        "minHeight": "100vh",
        "padding": "12px",
        "color": TEXT,
        "overflow": "hidden"
    },
    children=[
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1.2fr 1fr 1fr",
                "gap": "12px",
                "alignItems": "center",
                "marginBottom": "12px",
                **card_style
            },
            children=[
                html.Div([
                    html.H1(
                        "Tableau de bord du supermarché",
                        style={
                            "margin": "0",
                            "fontSize": "24px",
                            "fontWeight": "700",
                            "color": TEXT
                        }
                    ),
                    html.P(
                        "Analyse interactive des ventes par sexe et par ville",
                        style={
                            "margin": "4px 0 0 0",
                            "fontSize": "13px",
                            "color": SUBTEXT
                        }
                    )
                ]),

                html.Div([
                    html.Label(
                        "Filtrer par sexe",
                        style={"fontSize": "13px", "color": SUBTEXT, "marginBottom": "5px", "display": "block"}
                    ),
                    dcc.Dropdown(
                        id="filtre-sexe",
                        options=[{"label": "Tous", "value": "Tous"}] +
                                [{"label": sexe, "value": sexe} for sexe in sorted(df["Gender"].dropna().unique())],
                        value="Tous",
                        clearable=False,
                        style=dropdown_style
                    )
                ]),

                html.Div([
                    html.Label(
                        "Filtrer par ville",
                        style={"fontSize": "13px", "color": SUBTEXT, "marginBottom": "5px", "display": "block"}
                    ),
                    dcc.Dropdown(
                        id="filtre-ville",
                        options=[{"label": "Toutes", "value": "Toutes"}] +
                                [{"label": ville, "value": ville} for ville in sorted(df["City"].dropna().unique())],
                        value="Toutes",
                        clearable=False,
                        style=dropdown_style
                    )
                ])
            ]
        ),

        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",
                "gap": "12px",
                "marginBottom": "12px"
            },
            children=[
                html.Div([
                    html.Div("Montant total des achats", style={"fontSize": "13px", "color": SUBTEXT}),
                    html.H2(
                        id="indicateur-total",
                        style={"margin": "6px 0 0 0", "fontSize": "24px", "color": "#ffffff"}
                    )
                ], style=kpi_style),

                html.Div([
                    html.Div("Nombre total d'achats", style={"fontSize": "13px", "color": SUBTEXT}),
                    html.H2(
                        id="indicateur-achats",
                        style={"margin": "6px 0 0 0", "fontSize": "24px", "color": "#ffffff"}
                    )
                ], style=kpi_style)
            ]
        ),

        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "2fr 1fr",
                "gap": "12px",
                "marginBottom": "12px"
            },
            children=[
                html.Div([
                    dcc.Graph(
                        id="graph-barplot",
                        style={"height": "250px"},
                        config={"displayModeBar": False}
                    )
                ], style=card_style),

                html.Div([
                    dcc.Graph(
                        id="graph-circulaire",
                        style={"height": "250px"},
                        config={"displayModeBar": False}
                    )
                ], style=card_style)
            ]
        ),

        html.Div(
            style=card_style,
            children=[
                dcc.Graph(
                    id="graph-evolution",
                    style={"height": "240px"},
                    config={"displayModeBar": False}
                )
            ]
        )
    ]
)

# =========================
# Callback
# =========================
@app.callback(
    Output("indicateur-total", "children"),
    Output("indicateur-achats", "children"),
    Output("graph-barplot", "figure"),
    Output("graph-circulaire", "figure"),
    Output("graph-evolution", "figure"),
    Input("filtre-sexe", "value"),
    Input("filtre-ville", "value")
)
def mettre_a_jour_dashboard(sexe, ville):
    df_filtre = df.copy()

    if sexe != "Tous":
        df_filtre = df_filtre[df_filtre["Gender"] == sexe]

    if ville != "Toutes":
        df_filtre = df_filtre[df_filtre["City"] == ville]

    montant_total_affiche = creer_indicateur_total(df_filtre)
    nombre_achats_affiche = creer_indicateur_achats(df_filtre)
    fig_barres = creer_barres(df_filtre)
    fig_circulaire = creer_diagramme_circulaire(df_filtre)
    fig_evolution = creer_graphique_evolution(df_filtre)

    return (
        montant_total_affiche,
        nombre_achats_affiche,
        fig_barres,
        fig_circulaire,
        fig_evolution
    )

# =========================
# Lancement
# =========================
if __name__ == '__main__':
    app.run(debug=False, port=8063, jupyter_mode="external")