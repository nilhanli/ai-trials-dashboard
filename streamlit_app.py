from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pycountry
import streamlit as st

DATA = Path(__file__).parent / "data" / "dashboard_trials.csv"
REVIEW_CUTOFF = "2025-12-17"
REPO_URL = "https://github.com/nilhanli/ai-trials-dashboard"
PAPER_CITATION = ("Bozkurt S, et al. AI Use in Interventional Clinical Trials Registered on "
                  "ClinicalTrials.gov. JAMA Netw Open. 2026. doi:10.1001/jamanetworkopen.2026.42797")
PAPER_URL = "https://doi.org/10.1001/jamanetworkopen.2026.42797"

BLUE, BLUE_LIGHT, ORANGE = "#257de0", "#a9cdf5", "#f47230"
TEXT, TEXT_2 = "#1f2937", "#6b7280"
GRID = "rgba(107,114,128,0.15)"
COUNTRY_FIX = {
    "Turkey (Türkiye)": "TUR", "Macau": "MAC", "Palestinian Territories": "PSE",
    "Democratic Republic of the Congo": "COD",
}
STATUS_LABEL = {
    "RECRUITING": "Recruiting", "NOT_YET_RECRUITING": "Not yet recruiting",
    "COMPLETED": "Completed", "ACTIVE_NOT_RECRUITING": "Active, not recruiting",
    "ENROLLING_BY_INVITATION": "Enrolling by invitation",
}

st.set_page_config(page_title="AI Interventional Clinical Trials", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1320px; padding-top: 2.2rem; padding-bottom: 2rem;}
h1 {font-weight: 700; letter-spacing: -0.02em; margin-bottom: 0 !important;}
.subtitle {color: #6b7280; font-size: 1.02rem; margin: 0.2rem 0 1.2rem 0;}
.subtitle b {color: #1f2937; font-weight: 600;}
[data-testid="stMarkdownContainer"] p.card-title {font-weight: 600; font-size: 1.02rem; margin: 0.1rem 0 0 0.1rem;}
[data-testid="stMarkdownContainer"] p.card-note {color: #6b7280; font-size: 0.84rem; margin: -0.4rem 0 0 0.1rem;}
.stTabs [data-baseweb="tab-list"] {gap: 1.5rem;}
[data-testid="stTab"] p {font-size: 1.1rem !important; font-weight: 600;}
[data-testid="stTab"] {padding: 0.5rem 0.2rem;}
[data-testid="stMetricValue"] {font-weight: 700;}
.footer {color: #6b7280; font-size: 0.82rem; border-top: 1px solid #e3e6eb;
         margin-top: 1.5rem; padding-top: 0.9rem; line-height: 1.6;}
.footer a {color: #257de0; text-decoration: none;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load():
    d = pd.read_csv(DATA)
    d["source"] = d.label_source.map(lambda s: "Reviewer" if s == "reviewer" else "LLM")
    d["generative"] = d.generative_ai.map({"yes": "Generative AI", "no": "Non-generative AI"}).fillna("Non-generative AI")
    d["status"] = d.overall_status.map(STATUS_LABEL).fillna(d.overall_status)
    d["conditions_list"] = d.condition_category.fillna("No disease classification").str.split("; ")
    d["countries_list"] = d.countries.fillna("").map(lambda s: [c for c in s.split("; ") if c])
    return d


def iso3(name):
    if name in COUNTRY_FIX:
        return COUNTRY_FIX[name]
    try:
        return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        try:
            return pycountry.countries.search_fuzzy(name)[0].alpha_3
        except LookupError:
            return None


def style(fig, height=340):
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter, sans-serif", size=12.5, color=TEXT),
        bargap=0.28, legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None),
        hoverlabel=dict(bgcolor="white", font_color=TEXT, bordercolor="#e3e6eb"),
    )
    fig.update_xaxes(showgrid=False, title=None, tickfont_color=TEXT_2, linecolor="#d1d5db")
    fig.update_yaxes(gridcolor=GRID, title=None, tickfont_color=TEXT_2, zeroline=False)
    return fig


def hbar(counts, height=340):
    counts = counts.sort_values()
    fig = go.Figure(go.Bar(
        x=counts.values, y=counts.index, orientation="h", marker_color=BLUE,
        marker_cornerradius=4, text=counts.values, textposition="outside", cliponaxis=False,
        textfont_color=TEXT_2, hovertemplate="%{y}: %{x} trials<extra></extra>",
    ))
    fig = style(fig, height)
    fig.update_layout(bargap=0.22, margin=dict(r=36))
    fig.update_xaxes(showticklabels=False, showline=False)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)", tickfont_color=TEXT)
    return fig


def card(title, note=None):
    box = st.container(border=True)
    box.markdown(f'<p class="card-title">{title}</p>', unsafe_allow_html=True)
    if note:
        box.markdown(f'<p class="card-note">{note}</p>', unsafe_allow_html=True)
    return box


df = load()
last_update = pd.to_datetime(df.updated_at.iloc[0]).strftime("%B %d, %Y")

st.title("AI Use in Interventional Clinical Trials")
st.markdown(
    f'<p class="subtitle">Interventional trials on ClinicalTrials.gov starting in 2022 or later that use '
    f'artificial intelligence · Updated weekly · <b>Last update: {last_update}</b></p>',
    unsafe_allow_html=True,
)

# ---------------- filters ----------------
with st.container(border=True):
    f1, f2, f3, f4, f5 = st.columns([1.3, 1, 1, 1, 0.8])
    years = sorted(df.start_year.unique())
    year_range = f1.select_slider("Start year", options=years, value=(min(years), max(years)))
    countries = sorted({c for cs in df.countries_list for c in cs})
    sel_countries = f2.multiselect("Country", countries, placeholder="All countries")
    conditions = sorted({c for cs in df.conditions_list for c in cs})
    sel_conditions = f3.multiselect("Condition", conditions, placeholder="All conditions")
    sel_modality = f4.multiselect("Data modality", sorted(df.modality.dropna().unique()), placeholder="All modalities")
    sel_source = f5.multiselect("Annotated by", ["Reviewer", "LLM"], placeholder="All")

d = df[df.start_year.between(*year_range)]
if sel_countries:
    d = d[d.countries_list.map(lambda cs: bool(set(cs) & set(sel_countries)))]
if sel_conditions:
    d = d[d.conditions_list.map(lambda cs: bool(set(cs) & set(sel_conditions)))]
if sel_modality:
    d = d[d.modality.isin(sel_modality)]
if sel_source:
    d = d[d.source.isin(sel_source)]

if d.empty:
    st.info("No trials match these filters.")
    st.stop()

overview, explore = st.tabs(["Overview", "Explore trials"])

# ---------------- tab 1: overview ----------------
with overview:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Trials", f"{len(d):,}", border=True)
    k2.metric("Registered since Dec 17, 2025", f"{int((d.first_posted > REVIEW_CUTOFF).sum()):,}", border=True)
    k3.metric("Generative AI", f"{(d.generative == 'Generative AI').mean():.0%}", border=True)
    k4.metric("Countries", f"{len({c for cs in d.countries_list for c in cs})}", border=True)

    c1, c2 = st.columns(2)
    with c1:
        with card("Trials by start year", "Years after the current year are planned start dates."):
            by_year = d.groupby(["start_year", "generative"]).size().reset_index(name="trials")
            fig = px.bar(by_year, x="start_year", y="trials", color="generative",
                         color_discrete_map={"Non-generative AI": BLUE, "Generative AI": ORANGE},
                         category_orders={"generative": ["Non-generative AI", "Generative AI"]})
            fig.update_traces(hovertemplate="%{x}: %{y} trials<extra>%{fullData.name}</extra>",
                              marker_line_color="white", marker_line_width=2)
            fig.update_xaxes(type="category")
            st.plotly_chart(style(fig), width="stretch", config={"displayModeBar": False})
    with c2:
        with card("Newly registered trials per month",
                  "First posted after the original search (Dec 17, 2025); the current month is incomplete."):
            new = d[d.first_posted > REVIEW_CUTOFF]
            if new.empty:
                st.caption("No newly registered trials match these filters.")
            else:
                per_month = new.first_posted.str[:7].value_counts().sort_index()
                labels = pd.to_datetime(per_month.index).strftime("%b %y")
                colors = [BLUE] * (len(per_month) - 1) + [BLUE_LIGHT]
                fig = go.Figure(go.Bar(x=labels, y=per_month.values, marker_color=colors,
                                       marker_cornerradius=4,
                                       hovertemplate="%{x}: %{y} trials<extra></extra>"))
                fig.update_xaxes(type="category")
                st.plotly_chart(style(fig), width="stretch", config={"displayModeBar": False})

    c3, c4 = st.columns(2)
    with c3:
        with card("Data modality", "Type of data the AI system uses as input."):
            st.plotly_chart(hbar(d.modality.value_counts(), height=400), width="stretch",
                            config={"displayModeBar": False})
    with c4:
        with card("Condition category", "Grouped from MeSH terms. A trial can be in more than one category."):
            st.plotly_chart(hbar(d.conditions_list.explode().value_counts(), height=400), width="stretch",
                            config={"displayModeBar": False})

# ---------------- tab 2: explore ----------------
with explore:
    m1, m2 = st.columns([2.2, 1])
    with m1:
        by_country = d.countries_list.explode().dropna().value_counts().rename_axis("country").reset_index(name="trials")
        by_country["iso3"] = by_country.country.map(iso3)
        no_country = int((d.countries_list.map(len) == 0).sum())
        with card("Trials by country", f"Trials with sites in several countries are counted in each. "
                                       f"{no_country} trials list no country."):
            fig = px.choropleth(by_country.dropna(subset=["iso3"]), locations="iso3", color="trials",
                                hover_name="country", color_continuous_scale=["#dbeafe", BLUE, "#0e3d7e"])
            fig.update_traces(hovertemplate="%{hovertext}: %{z} trials<extra></extra>",
                              marker_line_color="white", marker_line_width=0.5)
            fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                            bgcolor="rgba(0,0,0,0)", landcolor="#eceef1", showland=True,
                            showcountries=True, countrycolor="white", lataxis_range=[-58, 85])
            fig.update_layout(height=380, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                              font=dict(family="Inter, sans-serif", color=TEXT_2),
                              coloraxis_colorbar=dict(title="Trials", thickness=10, len=0.7))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with m2:
        with card("Recruitment status"):
            st.plotly_chart(hbar(d.status.value_counts(), height=200), width="stretch",
                            config={"displayModeBar": False})
        with card("Top countries"):
            top = by_country.head(5).set_index("country").trials
            st.plotly_chart(hbar(top, height=170), width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        search = st.text_input("Search trial titles", placeholder="e.g. colonoscopy, chatbot, sepsis")
        table = d if not search else d[d.brief_title.str.contains(search, case=False, na=False, regex=False)]
        st.dataframe(
            table[["url", "brief_title", "start_year", "status", "modality", "generative",
                   "condition_category", "countries", "source"]].sort_values("start_year", ascending=False),
            column_config={
                "url": st.column_config.LinkColumn("Trial", display_text=r"https://clinicaltrials.gov/study/(.*)",
                                                   width=115),
                "brief_title": st.column_config.TextColumn("Title", width="large"),
                "start_year": st.column_config.NumberColumn("Start year", format="%d", width="small"),
                "status": "Status", "modality": "Data modality", "generative": "AI type",
                "condition_category": "Condition category", "countries": "Countries",
                "source": st.column_config.TextColumn("Annotated by", width="small"),
            },
            hide_index=True, width="stretch", height=430,
        )
        b1, b2 = st.columns([3, 1], vertical_alignment="center")
        b1.caption(f"{len(table):,} trials")
        b2.download_button("Download data (CSV)",
                           table.drop(columns=["conditions_list", "countries_list"]).to_csv(index=False),
                           file_name="ai_interventional_trials.csv", mime="text/csv", width="stretch")

# ---------------- footer ----------------
paper = f'<a href="{PAPER_URL}" target="_blank">{PAPER_CITATION}</a>' if PAPER_URL else PAPER_CITATION
st.markdown(f"""
<div class="footer">
Data: ClinicalTrials.gov, searched weekly. Trials in the original study (search date December 17, 2025) carry
the reviewers' annotations; trials registered after that date are annotated by a large language model
(Claude Haiku 5.5) using the same annotation codebook.<br>
Original study: {paper} · <a href="{REPO_URL}" target="_blank">Source code and data</a>
</div>
""", unsafe_allow_html=True)
