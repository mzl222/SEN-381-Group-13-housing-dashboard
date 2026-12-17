import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc, Input, Output

# ---------------------------------------------------------------------------
# 1. LOAD DATA & PRECOMPUTE CONSTANTS
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "abuja_lagos_houses_cleaned.csv")

df = pd.read_csv(DATA_PATH)
df["price_millions"] = df["price"] / 1_000_000
df["price_per_bedroom_millions"] = df["price_millions"] / df["bedrooms"]

CITIES = ["Abuja", "Lagos"]
PROP_TYPES = sorted(df["title"].unique().tolist())
MIN_BED = int(df["bedrooms"].min())
MAX_BED = int(df["bedrooms"].max())

NAVY = "#1B4965"      # Abuja
TERRACOT = "#E07A5F"  # Lagos
AMBER = "#D98E04"     # Eyebrow highlight
BG_PAGE = "#F4F7FA"
BORDER = "#CBD5E1"
CITY_COLORS = {"Abuja": NAVY, "Lagos": TERRACOT}

# ---------------------------------------------------------------------------
# 2. HELPERS
# ---------------------------------------------------------------------------
def base_layout(fig, title, y_title="", x_title="", height=360):
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=NAVY, family="Calibri, sans-serif")),
        xaxis_title=x_title,
        yaxis_title=y_title,
        height=height,
        margin=dict(l=55, r=25, t=50, b=50),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Calibri, sans-serif", color="#1A252C", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, title=None),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#E2E8F0", linecolor=BORDER)
    return fig


def empty_figure(message="No listings match your current filters. Broaden a filter above."):
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper", x=0.5, y=0.5,
        showarrow=False, font=dict(size=14, color="#52606D")
    )
    fig.update_layout(
        height=320, plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig


def kpi_card(label, value_id, accent=NAVY):
    return html.Div(
        [
            html.Div(label, style={"fontSize": "12px", "fontWeight": "600", "color": "#52606D", "marginBottom": "6px"}),
            html.Div("—", id=value_id, style={"fontSize": "26px", "fontWeight": "700", "color": accent, "fontFamily": "Georgia, serif"}),
        ],
        style={
            "flex": "1 1 200px",
            "background": "white",
            "borderRadius": "8px",
            "padding": "14px 18px",
            "border": f"1px solid {BORDER}",
            "borderLeft": f"5px solid {accent}",
            "boxShadow": "0 1px 3px rgba(0,0,0,0.05)",
        },
    )


def rq_card(tag, question, finding_id, chart_components):
    return html.Div(
        [
            html.Div(tag, style={"fontSize": "11px", "fontWeight": "700", "color": AMBER, "letterSpacing": "0.6px"}),
            html.H3(question, style={"margin": "4px 0 10px 0", "fontSize": "18px", "color": NAVY, "fontFamily": "Georgia, serif"}),
            html.Div(
                id=finding_id,
                style={
                    "background": "#EBF1F5",
                    "borderLeft": f"4px solid {NAVY}",
                    "padding": "10px 14px",
                    "borderRadius": "4px",
                    "fontSize": "13.5px",
                    "color": "#1A252C",
                    "marginBottom": "12px",
                },
            ),
            chart_components,
        ],
        style={
            "background": "white",
            "borderRadius": "10px",
            "padding": "18px 20px",
            "marginBottom": "18px",
            "border": f"1px solid {BORDER}",
            "boxShadow": "0 1px 4px rgba(0,0,0,0.05)",
        },
    )


# ---------------------------------------------------------------------------
# 3. DASH APP & LAYOUT
# ---------------------------------------------------------------------------
app = Dash(__name__, title="Group 13 | Abuja & Lagos House Price Monitor")
server = app.server  # Required by gunicorn app:server on Render

app.layout = html.Div(
    style={"background": BG_PAGE, "minHeight": "100vh", "fontFamily": "Calibri, Arial, sans-serif", "color": "#1A252C"},
    children=[
        # Header
        html.Div(
            style={"background": NAVY, "color": "white", "padding": "22px 28px", "borderBottom": f"4px solid {TERRACOT}"},
            children=[
                html.Div("SEN 381 DATA SCIENCE  •  VERITAS UNIVERSITY, ABUJA  •  GROUP 13",
                         style={"fontSize": "11px", "fontWeight": "700", "color": "#F6C453", "letterSpacing": "0.8px"}),
                html.H1("Abuja & Lagos Residential House Price Monitor",
                        style={"margin": "4px 0 6px 0", "fontSize": "28px", "fontFamily": "Georgia, serif"}),
                html.Div(
                    "Interactive explorer for 11,254 cleaned residential property sales  |  "
                    "Miyetti Zoe Lawal (VUG/SEN/24/13082) • Mahmud Kamaldeen (VUG/SEN/24/11395) • AMU Yuadoo Douglas (VUG/SEN/24/11220)",
                    style={"fontSize": "13px", "color": "#DCE7EE"},
                ),
            ],
        ),

        # Main Container
        html.Div(
            style={"maxWidth": "1260px", "margin": "0 auto", "padding": "20px 22px 40px 22px"},
            children=[
                # KPI Row
                html.Div(
                    [
                        kpi_card("Filtered Listings", "kpi-count", NAVY),
                        kpi_card("Median Sale Price", "kpi-median", NAVY),
                        kpi_card("Mean Sale Price", "kpi-mean", TERRACOT),
                        kpi_card("Highest-Median District", "kpi-top", AMBER),
                    ],
                    style={"display": "flex", "flexWrap": "wrap", "gap": "14px", "marginBottom": "18px"},
                ),

                # Filters Bar (4 working filters)
                html.Div(
                    style={
                        "background": "white", "borderRadius": "10px", "padding": "16px 20px",
                        "border": f"1px solid {BORDER}", "marginBottom": "20px",
                        "display": "grid", "gridTemplateColumns": "repeat(auto-fit, minmax(220px, 1fr))", "gap": "18px",
                    },
                    children=[
                        html.Div([
                            html.Label("City (State)", style={"fontWeight": "700", "fontSize": "13px", "color": NAVY}),
                            dcc.Checklist(
                                id="city-filter",
                                options=[{"label": f" {c}", "value": c} for c in CITIES],
                                value=CITIES,
                                inline=True,
                                style={"marginTop": "8px", "fontSize": "14px"},
                                inputStyle={"marginRight": "5px"},
                                labelStyle={"marginRight": "16px"},
                            ),
                        ]),
                        html.Div([
                            html.Label("Property Type", style={"fontWeight": "700", "fontSize": "13px", "color": NAVY}),
                            dcc.Dropdown(
                                id="type-filter",
                                options=[{"label": t, "value": t} for t in PROP_TYPES],
                                value=PROP_TYPES,
                                multi=True,
                                placeholder="Select property types...",
                                style={"marginTop": "6px", "fontSize": "13px"},
                            ),
                        ]),
                        html.Div([
                            html.Label("Bedrooms Range", style={"fontWeight": "700", "fontSize": "13px", "color": NAVY}),
                            dcc.RangeSlider(
                                id="bed-filter",
                                min=MIN_BED, max=MAX_BED, step=1,
                                value=[MIN_BED, MAX_BED],
                                marks={i: str(i) for i in range(MIN_BED, MAX_BED + 1)},
                            ),
                        ]),
                        html.Div([
                            html.Label("Max Price Cap (₦ Millions)", style={"fontWeight": "700", "fontSize": "13px", "color": NAVY}),
                            dcc.Slider(
                                id="price-filter",
                                min=50, max=4000, step=50, value=4000,
                                marks={100: "₦100M", 500: "₦500M", 1000: "₦1B", 2000: "₦2B", 4000: "₦4B"},
                                tooltip={"placement": "bottom", "always_visible": False},
                            ),
                        ]),
                    ],
                ),

                # RQ1 Card
                rq_card(
                    "RQ1 • CITY-LEVEL COMPARISON",
                    "How do residential sale prices compare between Abuja and Lagos?",
                    "rq1-finding",
                    dcc.Graph(id="rq1-chart", config={"displayModeBar": False}),
                ),

                # RQ2 Card
                rq_card(
                    "RQ2 • DISTRICT & LOCATION IMPACT",
                    "Which districts are the most expensive and most affordable?",
                    "rq2-finding",
                    html.Div(
                        [
                            dcc.Graph(id="rq2-exp-chart", config={"displayModeBar": False}, style={"flex": "1 1 420px"}),
                            dcc.Graph(id="rq2-aff-chart", config={"displayModeBar": False}, style={"flex": "1 1 420px"}),
                        ],
                        style={"display": "flex", "flexWrap": "wrap", "gap": "14px"},
                    ),
                ),

                # RQ3 Card
                rq_card(
                    "RQ3 • PROPERTY TYPE DIFFERENCES",
                    "How do median prices vary across the seven property categories?",
                    "rq3-finding",
                    dcc.Graph(id="rq3-chart", config={"displayModeBar": False}),
                ),

                # RQ4 Card
                rq_card(
                    "RQ4 • PRICE PER BEDROOM EFFICIENCY",
                    "What is the median price per bedroom across major high-volume districts?",
                    "rq4-finding",
                    dcc.Graph(id="rq4-chart", config={"displayModeBar": False}),
                ),

                # RQ5 Card
                rq_card(
                    "RQ5 • STRUCTURAL FEATURE INFLUENCE",
                    "How strongly do bedrooms, bathrooms, toilets, and parking relate to price?",
                    "rq5-finding",
                    html.Div(
                        [
                            dcc.Graph(id="rq5-corr-chart", config={"displayModeBar": False}, style={"flex": "1 1 420px"}),
                            dcc.Graph(id="rq5-scale-chart", config={"displayModeBar": False}, style={"flex": "1 1 420px"}),
                        ],
                        style={"display": "flex", "flexWrap": "wrap", "gap": "14px"},
                    ),
                ),

                # Footer
                html.Div(
                    "Data source: Nigeria Houses and Prices Dataset (Nigeria Property Centre via Kaggle, cleaned in Milestone 2). "
                    "District rankings apply n ≥ 15 listings when available (falling back to n ≥ 1 under tight filters). "
                    "Prices reflect asking prices, not closed transactions.",
                    style={"fontSize": "12px", "color": "#52606D", "textAlign": "center", "paddingTop": "10px"},
                ),
            ],
        ),
    ],
)


# ---------------------------------------------------------------------------
# 4. CALLBACK
# ---------------------------------------------------------------------------
@app.callback(
    Output("kpi-count", "children"),
    Output("kpi-median", "children"),
    Output("kpi-mean", "children"),
    Output("kpi-top", "children"),
    Output("rq1-finding", "children"),
    Output("rq1-chart", "figure"),
    Output("rq2-finding", "children"),
    Output("rq2-exp-chart", "figure"),
    Output("rq2-aff-chart", "figure"),
    Output("rq3-finding", "children"),
    Output("rq3-chart", "figure"),
    Output("rq4-finding", "children"),
    Output("rq4-chart", "figure"),
    Output("rq5-finding", "children"),
    Output("rq5-corr-chart", "figure"),
    Output("rq5-scale-chart", "figure"),
    Input("city-filter", "value"),
    Input("type-filter", "value"),
    Input("bed-filter", "value"),
    Input("price-filter", "value"),
)
def update_dashboard(cities, prop_types, bed_range, max_price):
    if not cities or not prop_types:
        ef = empty_figure("Select at least one city and one property type.")
        return "0", "—", "—", "—", "No data selected.", ef, "No data selected.", ef, ef, "No data selected.", ef, "No data selected.", ef, "No data selected.", ef, ef

    sel = df[
        df["state"].isin(cities)
        & df["title"].isin(prop_types)
        & df["bedrooms"].between(bed_range[0], bed_range[1])
        & (df["price_millions"] <= max_price)
    ].copy()

    if sel.empty:
        ef = empty_figure()
        return "0", "—", "—", "—", "No listings match the current filters.", ef, "No listings match the current filters.", ef, ef, "No listings match the current filters.", ef, "No listings match the current filters.", ef, "No listings match the current filters.", ef, ef

    # KPIs
    n_rows = f"{len(sel):,}"
    med_all = sel["price_millions"].median()
    mean_all = sel["price_millions"].mean()

    dist = sel.groupby(["state", "town"], as_index=False).agg(
        Listings=("price", "count"),
        Median_M=("price_millions", "median"),
        Median_PPB_M=("price_per_bedroom_millions", "median"),
    )
    min_n = 15 if (dist["Listings"] >= 15).sum() >= 2 else 1
    valid_d = dist[dist["Listings"] >= min_n].copy()
    top_d = valid_d.sort_values("Median_M", ascending=False).iloc[0]
    low_d = valid_d.sort_values("Median_M", ascending=True).iloc[0]
    kpi_top_txt = f"₦{top_d['Median_M']:.0f}M ({top_d['town']})"

    # RQ1: Summary bar comparison (Q25, Median, Q75, Mean)
    rq1_rows = []
    for c in [ct for ct in CITIES if ct in sel["state"].unique()]:
        sub = sel[sel["state"] == c]["price_millions"]
        rq1_rows.extend([
            {"City": c, "Metric": "25th Pct", "Price (₦M)": sub.quantile(0.25)},
            {"City": c, "Metric": "Median", "Price (₦M)": sub.median()},
            {"City": c, "Metric": "75th Pct", "Price (₦M)": sub.quantile(0.75)},
            {"City": c, "Metric": "Mean", "Price (₦M)": sub.mean()},
        ])
    rq1_df = pd.DataFrame(rq1_rows)
    fig1 = px.bar(
        rq1_df, x="Metric", y="Price (₦M)", color="City", barmode="group",
        color_discrete_map=CITY_COLORS, text_auto=".0f",
    )
    fig1.update_traces(textposition="outside")
    base_layout(fig1, "City-level price benchmarks (₦ Millions)", y_title="₦ Millions", height=350)

    if len(sel["state"].unique()) == 2:
        abj = sel[sel["state"] == "Abuja"]["price_millions"]
        lag = sel[sel["state"] == "Lagos"]["price_millions"]
        rq1_txt = (
            f"Abuja median: ₦{abj.median():.1f}M (mean ₦{abj.mean():.1f}M, n={len(abj):,}) vs. "
            f"Lagos median: ₦{lag.median():.1f}M (mean ₦{lag.mean():.1f}M, n={len(lag):,}). "
            f"Mean gap: ₦{abj.mean() - lag.mean():+.1f}M."
        )
    else:
        only = sel["state"].iloc[0]
        rq1_txt = f"{only}: median ₦{med_all:.1f}M, mean ₦{mean_all:.1f}M across {len(sel):,} filtered listings."

    # RQ2: Top 10 Expensive & Top 10 Affordable Districts
    valid_d["Label"] = valid_d["town"] + " (" + valid_d["state"].str[:3].str.upper() + ")"
    top10 = valid_d.sort_values("Median_M", ascending=False).head(10).sort_values("Median_M", ascending=True)
    bot10 = valid_d.sort_values("Median_M", ascending=True).head(10).sort_values("Median_M", ascending=False)

    fig2_exp = px.bar(
        top10, x="Median_M", y="Label", color="state", orientation="h",
        color_discrete_map=CITY_COLORS, text_auto=".0f",
        hover_data={"Listings": True, "Median_PPB_M": ":.1f", "state": False},
    )
    fig2_exp.update_traces(textposition="outside")
    base_layout(fig2_exp, f"Most expensive districts (n ≥ {min_n})", x_title="Median Price (₦M)", height=360)

    fig2_aff = px.bar(
        bot10, x="Median_M", y="Label", color="state", orientation="h",
        color_discrete_map=CITY_COLORS, text_auto=".1f",
        hover_data={"Listings": True, "Median_PPB_M": ":.1f", "state": False},
    )
    fig2_aff.update_traces(textposition="outside")
    base_layout(fig2_aff, f"Most affordable districts (n ≥ {min_n})", x_title="Median Price (₦M)", height=360)

    ratio = (top_d["Median_M"] / low_d["Median_M"]) if low_d["Median_M"] > 0 else np.nan
    rq2_txt = (
        f"Across {len(valid_d)} qualifying districts (n ≥ {min_n}), {top_d['town']} ({top_d['state']}, ₦{top_d['Median_M']:.0f}M) "
        f"is {ratio:.1f}× higher than {low_d['town']} ({low_d['state']}, ₦{low_d['Median_M']:.1f}M)."
    )

    # RQ3: Property Type by City
    t_order = sel.groupby("title")["price_millions"].median().sort_values(ascending=False).index.tolist()
    tc = sel.groupby(["title", "state"], as_index=False).agg(
        Median_M=("price_millions", "median"),
        Listings=("price", "count"),
    )
    fig3 = px.bar(
        tc, x="title", y="Median_M", color="state", barmode="group",
        category_orders={"title": t_order}, color_discrete_map=CITY_COLORS,
        text_auto=".0f", hover_data={"Listings": True},
    )
    fig3.update_traces(textposition="outside")
    base_layout(fig3, "Median sale price by property type and city", y_title="Median Price (₦M)", height=360)
    top_type = t_order[0]
    top_type_sub = sel[sel["title"] == top_type]
    rq3_txt = (
        f"Highest-median category: {top_type} at ₦{top_type_sub['price_millions'].median():.1f}M "
        f"({len(top_type_sub):,} listings; {len(top_type_sub) / len(sel) * 100:.1f}% of filtered supply)."
    )

    # RQ4: Price per Bedroom in top 6 volume districts per selected city
    major = []
    for c in [ct for ct in CITIES if ct in sel["state"].unique()]:
        major.extend(sel[sel["state"] == c]["town"].value_counts().head(6).index.tolist())
    ppb = sel[sel["town"].isin(major)].groupby(["state", "town"], as_index=False).agg(
        Listings=("price", "count"),
        Median_PPB_M=("price_per_bedroom_millions", "median"),
    )
    ppb["Label"] = ppb["town"] + " (" + ppb["state"].str[:3].str.upper() + ")"
    ppb = ppb.sort_values("Median_PPB_M", ascending=True)
    fig4 = px.bar(
        ppb, x="Median_PPB_M", y="Label", color="state", orientation="h",
        color_discrete_map=CITY_COLORS, text_auto=".1f", hover_data={"Listings": True},
    )
    fig4.update_traces(textposition="outside")
    base_layout(fig4, "Median price per bedroom — top-volume districts", x_title="₦ Millions per Bedroom", height=400)
    ppb_hi = ppb.iloc[-1]
    ppb_lo = ppb.iloc[0]
    rq4_txt = (
        f"Filtered median price/bedroom: ₦{sel['price_per_bedroom_millions'].median():.2f}M/bed. "
        f"Among top-volume hubs: {ppb_hi['town']} (₦{ppb_hi['Median_PPB_M']:.1f}M/bed) vs. "
        f"{ppb_lo['town']} (₦{ppb_lo['Median_PPB_M']:.1f}M/bed)."
    )

    # RQ5: Correlation Heatmap + Bedroom Scaling Curve
    corr_cols = ["bedrooms", "bathrooms", "toilets", "parking_space", "price_millions", "price_per_bedroom_millions"]
    corr_labels = ["Bedrooms", "Bathrooms", "Toilets", "Parking", "Price (₦M)", "Price/Bed"]
    if len(sel) >= 3:
        cm = sel[corr_cols].corr().fillna(0).round(2)
        cm.index = corr_labels
        cm.columns = corr_labels
        fig5_corr = px.imshow(
            cm, text_auto=".2f", color_continuous_scale="RdBu", zmin=-1, zmax=1, aspect="auto",
        )
        base_layout(fig5_corr, "Pearson correlation matrix", height=350)
        fig5_corr.update_layout(coloraxis_colorbar=dict(title="r"))
        r_bed = cm.loc["Bedrooms", "Price (₦M)"]
        r_park = cm.loc["Parking", "Price (₦M)"]
        rq5_txt = (
            f"Linear correlation with price — Bedrooms: r = {r_bed:.2f}, Bathrooms: r = {cm.loc['Bathrooms', 'Price (₦M)']:.2f}, "
            f"Toilets: r = {cm.loc['Toilets', 'Price (₦M)']:.2f}, Parking: r = {r_park:.2f}."
        )
    else:
        fig5_corr = empty_figure("Need at least 3 listings to compute correlations.")
        rq5_txt = "Too few filtered listings to compute correlation coefficients."

    bed_df = sel.groupby(["bedrooms", "state"], as_index=False)["price_millions"].median()
    fig5_scale = px.line(
        bed_df, x="bedrooms", y="price_millions", color="state", markers=True,
        color_discrete_map=CITY_COLORS,
    )
    fig5_scale.update_xaxes(dtick=1)
    base_layout(fig5_scale, "Median price scaling by bedroom count", x_title="Bedrooms", y_title="Median Price (₦M)", height=350)

    return (
        n_rows, f"₦{med_all:.1f}M", f"₦{mean_all:.1f}M", kpi_top_txt,
        rq1_txt, fig1,
        rq2_txt, fig2_exp, fig2_aff,
        rq3_txt, fig3,
        rq4_txt, fig4,
        rq5_txt, fig5_corr, fig5_scale,
    )


if __name__ == "__main__":
    app.run(debug=True)
