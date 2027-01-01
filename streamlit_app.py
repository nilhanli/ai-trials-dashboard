from pathlib import Path

import numpy as np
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

BLUE, BLUE_LIGHT, ORANGE, GREY = "#257de0", "#a9cdf5", "#f47230", "#b8bec8"
NO_TERM = "No condition category"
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
st.html("""
<style>
.block-container {max-width: 1320px; padding-top: 1.4rem; padding-bottom: 0.8rem;}
[data-testid="stHeader"] {height: 0; background: transparent;}
[data-testid="stVerticalBlock"] {gap: 0.55rem;}
[data-testid="stHorizontalBlock"] {gap: 0.7rem;}
[data-testid="stVerticalBlockBorderWrapper"] > div {padding: 0.15rem 0.1rem;}
h1 {font-weight: 700; letter-spacing: -0.02em; font-size: 1.75rem !important; padding: 0 !important;}
p.subtitle {color: #6b7280; font-size: 0.9rem; margin: 0;}
p.subtitle b {color: #1f2937; font-weight: 600;}
p.card-title {font-weight: 600; font-size: 0.92rem; margin: 0 0 0 0.1rem;}
p.card-title span {font-weight: 400; color: #6b7280; font-size: 0.8rem;}
[data-testid="stTab"] p {font-size: 1rem !important; font-weight: 600;}
[data-testid="stTab"] {padding: 0.25rem 0.2rem;}
.stTabs [data-baseweb="tab-list"] {gap: 1.4rem;}
[data-testid="stWidgetLabel"] p {font-size: 0.8rem;}
.stats {display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.7rem;}
.stat {background: #fff; border: 1px solid #e3e6eb; border-radius: 10px; padding: 0.45rem 0.9rem;}
.stat .label {color: #6b7280; font-size: 0.78rem;}
.stat .value {color: #1f2937; font-size: 1.5rem; font-weight: 700; line-height: 1.25;}
.footer {color: #6b7280; font-size: 0.74rem; line-height: 1.5; margin-top: 0.2rem;}
.footer a {color: #257de0; text-decoration: none;}
</style>
""")


@st.cache_data
def load(file_version):
    d = pd.read_csv(DATA)
    d["generative"] = d.generative_ai.map({"yes": "Generative AI", "no": "Non-generative AI"}).fillna("Non-generative AI")
    d["modality"] = d.modality.replace({"Healthcare Administrative and Operational Data": "Administrative & Operational Data"})
    d["status"] = d.overall_status.map(STATUS_LABEL).fillna(d.overall_status)
    d["conditions_list"] = d.condition_category.fillna(NO_TERM).str.split("; ")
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


def style(fig, height=230):
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter, sans-serif", size=11.5, color=TEXT),
        bargap=0.28, legend=dict(orientation="h", yanchor="bottom", y=0.98, x=0, title=None, font_size=11),
        hoverlabel=dict(bgcolor="white", font_color=TEXT, bordercolor="#e3e6eb"),
    )
    fig.update_xaxes(showgrid=False, title=None, tickfont_color=TEXT_2, linecolor="#d1d5db")
    fig.update_yaxes(gridcolor=GRID, title=None, tickfont_color=TEXT_2, zeroline=False)
    return fig


def short(label, limit=40):
    return label if len(label) <= limit else label[:limit - 1].rstrip(" ,") + "…"


def hbar(counts, height=230, residual=(), font_size=11.5):
    counts = counts.sort_values()
    counts = pd.concat([counts[counts.index.isin(residual)].sort_values(ascending=False),
                        counts[~counts.index.isin(residual)]])
    labels = [short(str(c)) for c in counts.index]
    fig = go.Figure(go.Bar(
        x=counts.values, y=labels, customdata=counts.index, orientation="h",
        marker_color=[GREY if c in residual else BLUE for c in counts.index],
        marker_cornerradius=4, text=counts.values, textposition="outside", cliponaxis=False,
        textfont=dict(color=TEXT_2, size=font_size),
        hovertemplate="%{customdata}: %{x} trials<extra></extra>",
    ))
    fig = style(fig, height)
    longest = max(len(label) for label in labels)
    fig.update_layout(bargap=0.2, margin=dict(l=int(longest * font_size * 0.55) + 14, r=34))
    fig.update_xaxes(showticklabels=False, showline=False)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)", automargin=False,
                     tickfont=dict(color=TEXT, size=font_size,
                                   family="Helvetica Neue, Helvetica, Arial, sans-serif"))
    return fig


def model_name(source):
    words = source.split(" (")[0].split("-")
    name = " ".join(w.capitalize() for w in words if not w.isdigit())
    version = ".".join(w for w in words if w.isdigit())
    return f"{name} {version}".strip()


def card(title, note=None):
    box = st.container(border=True)
    extra = f" <span>· {note}</span>" if note else ""
    box.html(f'<p class="card-title">{title}{extra}</p>')
    return box


def stats(items):
    cells = "".join(f'<div class="stat"><div class="label">{k}</div><div class="value">{v}</div></div>'
                    for k, v in items)
    st.html(f'<div class="stats">{cells}</div>')


df = load(DATA.stat().st_mtime)
last_update = pd.to_datetime(df.updated_at.iloc[0]).strftime("%B %d, %Y")

st.title("AI Use in Interventional Clinical Trials")
st.html(
    f'<p class="subtitle">Interventional trials on ClinicalTrials.gov starting in 2022 or later that use '
    f'artificial intelligence · Updated weekly · <b>Last update: {last_update}</b></p>'
)

# ---------------- filters ----------------
with st.container():
    f1, f2, f3, f4, f5 = st.columns([1.3, 1, 1, 1, 0.8])
    years = sorted(df.start_year.unique())
    year_range = f1.select_slider("Start year", options=years, value=(min(years), max(years)))
    countries = sorted({c for cs in df.countries_list for c in cs})
    sel_countries = f2.multiselect("Country", countries, placeholder="All countries")
    conditions = sorted({c for cs in df.conditions_list for c in cs})
    sel_conditions = f3.multiselect("Condition", conditions, placeholder="All conditions")
    sel_modality = f4.multiselect("Data modality", sorted(df.modality.dropna().unique()), placeholder="All modalities")
    sel_ai_type = f5.multiselect("AI type", ["Generative AI", "Non-generative AI"], placeholder="All")

d = df[df.start_year.between(*year_range)]
if sel_countries:
    d = d[d.countries_list.map(lambda cs: bool(set(cs) & set(sel_countries)))]
if sel_conditions:
    d = d[d.conditions_list.map(lambda cs: bool(set(cs) & set(sel_conditions)))]
if sel_modality:
    d = d[d.modality.isin(sel_modality)]
if sel_ai_type:
    d = d[d.generative.isin(sel_ai_type)]

if d.empty:
    st.info("No trials match these filters.")
    st.stop()

overview, explore = st.tabs(["Overview", "Explore trials"])

# ---------------- tab 1: overview ----------------
with overview:
    stats([
        ("Trials", f"{len(d):,}"),
        ("First posted after Dec 17, 2025", f"{int((d.first_posted > REVIEW_CUTOFF).sum()):,}"),
        ("Generative AI", f"{(d.generative == 'Generative AI').mean():.0%}"),
        ("Randomized", f"{(d.allocation == 'RANDOMIZED').mean():.0%}"),
        ("Countries with sites", f"{len({c for cs in d.countries_list for c in cs})}"),
    ])

    c1, c2, c3 = st.columns([1.05, 0.85, 1.3])
    with c1:
        with card("Trials by start year", "later years are planned"):
            by_year = d.groupby(["start_year", "generative"]).size().reset_index(name="trials")
            fig = px.bar(by_year, x="start_year", y="trials", color="generative",
                         color_discrete_map={"Non-generative AI": BLUE, "Generative AI": ORANGE},
                         category_orders={"generative": ["Non-generative AI", "Generative AI"]})
            fig.update_traces(hovertemplate="%{x}: %{y} trials<extra>%{fullData.name}</extra>",
                              marker_line_color="white", marker_line_width=1.5)
            fig.update_xaxes(type="category")
            st.plotly_chart(style(fig, 165), width="stretch", config={"displayModeBar": False})
        with card("Newly posted trials per month", "after Dec 17, 2025"):
            new = d[d.first_posted > REVIEW_CUTOFF]
            if new.empty:
                st.caption("No newly registered trials match these filters.")
            else:
                per_month = new.first_posted.str[:7].value_counts().sort_index()
                labels = pd.to_datetime(per_month.index).strftime("%b<br>%y")
                colors = [BLUE] * (len(per_month) - 1) + [BLUE_LIGHT]
                fig = go.Figure(go.Bar(x=labels, y=per_month.values, marker_color=colors,
                                       marker_cornerradius=3,
                                       hovertemplate="%{x}: %{y} trials<extra></extra>"))
                fig.update_xaxes(type="category", tickangle=0, tickfont_size=10)
                st.plotly_chart(style(fig, 150), width="stretch", config={"displayModeBar": False})
    with c2:
        with card("Data modality", "input data of the AI"):
            st.plotly_chart(hbar(d.modality.value_counts(), height=410, residual=("Unclear",), font_size=10.5), width="stretch",
                            config={"displayModeBar": False})
    with c3:
        with card("Condition category", "MeSH disease categories"):
            st.plotly_chart(hbar(d.conditions_list.explode().value_counts(), height=410,
                                 residual=(NO_TERM,), font_size=10.5), width="stretch",
                            config={"displayModeBar": False})

# ---------------- tab 2: explore ----------------
with explore:
    by_country = d.countries_list.explode().dropna().value_counts().rename_axis("country").reset_index(name="trials")
    by_country["iso3"] = by_country.country.map(iso3)
    no_country = int((d.countries_list.map(len) == 0).sum())
    m1, m2, m3 = st.columns([1.6, 1, 1])
    with m1:
        note = ("incl. other countries of multinational trials" if sel_countries
                else f"multinational trials counted in each; {no_country} list none")
        with card("Trials by country", note):
            mapped = by_country.dropna(subset=["iso3"])
            ticks = [t for t in (1, 10, 100, 1000) if t <= max(mapped.trials.max(), 1)]
            fig = go.Figure(go.Choropleth(
                locations=mapped.iso3, z=np.log10(mapped.trials), customdata=mapped.trials,
                text=mapped.country, colorscale=[[0, "#9fc6f2"], [0.5, BLUE], [1, "#0e3d7e"]],
                zmin=0, zmax=max(np.log10(mapped.trials.max()), 1),
                marker_line_color="white", marker_line_width=0.5,
                hovertemplate="%{text}: %{customdata} trials<extra></extra>",
                colorbar=dict(title=None, thickness=8, len=0.8, tickvals=np.log10(ticks), ticktext=ticks),
            ))
            fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                            bgcolor="rgba(0,0,0,0)", landcolor="#eceef1", showland=True,
                            showcountries=True, countrycolor="white", lataxis_range=[-58, 85])
            fig.update_layout(height=185, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                              font=dict(family="Inter, sans-serif", color=TEXT_2))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with m2:
        with card("Top countries"):
            top = by_country.head(7).set_index("country").trials
            st.plotly_chart(hbar(top, height=185), width="stretch", config={"displayModeBar": False})
    with m3:
        with card("Recruitment status"):
            st.plotly_chart(hbar(d.status.value_counts(), height=185), width="stretch",
                            config={"displayModeBar": False})

    with st.container(border=True):
        s1, s2, s3 = st.columns([3, 0.6, 1], vertical_alignment="bottom")
        search = s1.text_input("Search trial titles", placeholder="e.g. colonoscopy, chatbot, sepsis",
                               label_visibility="collapsed")
        table = d if not search else d[d.brief_title.str.contains(search, case=False, na=False, regex=False)]
        s2.caption(f"{len(table):,} trials")
        s3.download_button("Download data (CSV)",
                           table.drop(columns=["conditions_list", "countries_list"]).to_csv(index=False),
                           file_name="ai_interventional_trials.csv", mime="text/csv", width="stretch")
        st.dataframe(
            table[["url", "brief_title", "start_year", "status", "modality", "generative",
                   "condition_category", "countries"]].sort_values("start_year", ascending=False),
            column_config={
                "url": st.column_config.LinkColumn("Trial", display_text=r"https://clinicaltrials.gov/study/(.*)",
                                                   width=115),
                "brief_title": st.column_config.TextColumn("Title", width="large"),
                "start_year": st.column_config.NumberColumn("Start year", format="%d", width="small"),
                "status": "Status", "modality": "Data modality", "generative": "AI type",
                "condition_category": "Condition category", "countries": "Countries",
            },
            hide_index=True, width="stretch", height=212, row_height=30,
        )

# ---------------- footer ----------------
llm_models = ", ".join(sorted({model_name(m) for m in df.label_source.unique()}))
paper = f'<a href="{PAPER_URL}" target="_blank">{PAPER_CITATION}</a>' if PAPER_URL else PAPER_CITATION
st.html(f"""
<div class="footer">
Data: ClinicalTrials.gov, searched weekly with the search terms and eligibility criteria of the original study.
AI use, data modality and generative AI are annotated by a large language model ({llm_models}) with a codebook
based on the original study's annotation guideline; trials are annotated again when their registry text changes.
Against the original study's expert annotations, agreement was high for AI use, high to moderate for generative AI and moderate for data modality. Condition categories are the top-level MeSH disease categories of the MeSH terms ClinicalTrials.gov assigns; a trial can belong to several.<br>
Original study: {paper} · <a href="{REPO_URL}" target="_blank">Source code and data</a>
</div>
""")
