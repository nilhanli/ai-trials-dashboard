from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pycountry
import streamlit as st

DATA = Path(__file__).parent / "data" / "dashboard_trials.csv"
REVIEW_CUTOFF = "2025-12-17"
REPO_URL = "https://github.com/nilhanli/ai-trials-dashboard"

BLUE, ORANGE = "#257de0", "#f47230"
TEXT_2 = "#666666"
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


@st.cache_data(ttl=3600)
def load():
    d = pd.read_csv(DATA)
    d["source"] = d.label_source.map(lambda s: "Reviewer annotation" if s == "reviewer" else "LLM annotation")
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


def style(fig, height=360):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8), plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)", font=dict(size=13), bargap=0.25,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)", title=None)
    return fig


def hbar(counts, height=None):
    counts = counts.sort_values()
    fig = go.Figure(go.Bar(
        x=counts.values, y=counts.index, orientation="h", marker_color=BLUE,
        text=counts.values, textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x} trials<extra></extra>",
    ))
    fig = style(fig, height or max(240, 28 * len(counts)))
    fig.update_xaxes(showticklabels=False)
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    return fig


df = load()
last_update = pd.to_datetime(df.updated_at.iloc[0]).strftime("%B %d, %Y")

st.title("AI Use in Interventional Clinical Trials")
st.caption(
    f"Interventional trials on ClinicalTrials.gov starting in 2022 or later that use artificial intelligence. "
    f"Updated weekly · last update: {last_update}"
)

# ---------------- filters ----------------
f1, f2, f3, f4, f5 = st.columns(5)
years = sorted(df.start_year.unique())
year_range = f1.select_slider("Start year", options=years, value=(min(years), max(years)))
countries = sorted({c for cs in df.countries_list for c in cs})
sel_countries = f2.multiselect("Country", countries)
conditions = sorted({c for cs in df.conditions_list for c in cs})
sel_conditions = f3.multiselect("Condition", conditions)
sel_modality = f4.multiselect("Data modality", sorted(df.modality.dropna().unique()))
sel_source = f5.multiselect("Annotation", ["Reviewer annotation", "LLM annotation"])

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

# ---------------- headline numbers ----------------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Trials", f"{len(d):,}")
k2.metric("Registered since Dec 17, 2025", f"{int((d.first_posted > REVIEW_CUTOFF).sum()):,}")
k3.metric("Generative AI", f"{(d.generative == 'Generative AI').mean():.0%}")
k4.metric("Countries", f"{len({c for cs in d.countries_list for c in cs})}")

# ---------------- trends ----------------
c1, c2 = st.columns(2)
with c1:
    st.subheader("Trials by start year")
    by_year = d.groupby(["start_year", "generative"]).size().reset_index(name="trials")
    fig = px.bar(by_year, x="start_year", y="trials", color="generative",
                 color_discrete_map={"Non-generative AI": BLUE, "Generative AI": ORANGE},
                 category_orders={"generative": ["Non-generative AI", "Generative AI"]})
    fig.update_traces(hovertemplate="%{x}: %{y} trials<extra>%{fullData.name}</extra>",
                      marker_line_color="white", marker_line_width=2)
    fig.update_xaxes(type="category")
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Years after the current year are planned start dates.")
with c2:
    st.subheader("Newly registered trials per month")
    new = d[d.first_posted > REVIEW_CUTOFF]
    if new.empty:
        st.caption("No trials registered after December 17, 2025 match these filters.")
    else:
        per_month = new.first_posted.str[:7].value_counts().sort_index()
        fig = go.Figure(go.Bar(x=per_month.index, y=per_month.values, marker_color=BLUE,
                               hovertemplate="%{x}: %{y} trials<extra></extra>"))
        st.plotly_chart(style(fig), width="stretch")
        st.caption("Trials first posted after the original reviewer search (December 17, 2025); "
                   "the current month is incomplete.")

# ---------------- AI characteristics and conditions ----------------
c3, c4 = st.columns(2)
with c3:
    st.subheader("Data modality")
    st.plotly_chart(hbar(d.modality.value_counts()), width="stretch")
with c4:
    st.subheader("Condition category")
    st.plotly_chart(hbar(d.conditions_list.explode().value_counts()), width="stretch")
    st.caption("Grouped from ClinicalTrials.gov MeSH terms. A trial can appear in more than one category.")

# ---------------- geography and status ----------------
st.subheader("Countries")
by_country = d.countries_list.explode().dropna().value_counts().rename_axis("country").reset_index(name="trials")
by_country["iso3"] = by_country.country.map(iso3)
fig = px.choropleth(by_country.dropna(subset=["iso3"]), locations="iso3", color="trials",
                    hover_name="country", color_continuous_scale=["#cce3fd", "#257de0", "#0e3d7e"])
fig.update_traces(hovertemplate="%{hovertext}: %{z} trials<extra></extra>", marker_line_color="white")
fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                bgcolor="rgba(0,0,0,0)", landcolor="#efefef", showland=True)
fig.update_layout(height=430, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                  coloraxis_colorbar=dict(title="Trials", thickness=12))
st.plotly_chart(fig, width="stretch")
st.caption(f"Trials with sites in several countries are counted in each. "
           f"{int((d.countries_list.map(len) == 0).sum())} trials list no country.")

c5, c6 = st.columns(2)
with c5:
    st.subheader("Recruitment status")
    st.plotly_chart(hbar(d.status.value_counts()), width="stretch")
with c6:
    st.subheader("Annotation source")
    st.plotly_chart(hbar(d.source.value_counts(), height=150), width="stretch")
    st.caption("Reviewer annotation: trials in the original reviewed set (search date December 17, 2025). "
               "LLM annotation: trials registered later, annotated by Claude Haiku 5.5.")

# ---------------- trial table ----------------
st.subheader("Trials")
search = st.text_input("Search titles", placeholder="e.g. colonoscopy, chatbot, sepsis")
table = d if not search else d[d.brief_title.str.contains(search, case=False, na=False)]
st.dataframe(
    table[["url", "brief_title", "start_year", "status", "modality", "generative", "condition_category",
           "countries", "source"]].sort_values("start_year", ascending=False),
    column_config={
        "url": st.column_config.LinkColumn("Trial", display_text=r"https://clinicaltrials.gov/study/(.*)"),
        "brief_title": "Title", "start_year": st.column_config.NumberColumn("Start year", format="%d"),
        "status": "Status", "modality": "Data modality", "generative": "Generative AI",
        "condition_category": "Condition category", "countries": "Countries", "source": "Annotation",
    },
    hide_index=True, width="stretch", height=420,
)
st.download_button("Download data (CSV)", table.drop(columns=["conditions_list", "countries_list"]).to_csv(index=False),
                   file_name="ai_interventional_trials.csv", mime="text/csv")

# ---------------- methods ----------------
with st.expander("About the data"):
    st.markdown(f"""
**Search.** ClinicalTrials.gov is searched weekly for interventional trials starting on or after January 1, 2022
that mention artificial intelligence, machine learning, deep learning, large language models or prediction models.
Trials that are suspended, terminated, withdrawn or of unknown status, and trials with drug interventions, are excluded.

**Annotation.** Trials in the original study (search date December 17, 2025) carry the reviewers' annotations.
Trials first posted after that date are screened and annotated by Claude Haiku 5.5 with a fixed annotation codebook.

**Conditions** are grouped from the MeSH terms ClinicalTrials.gov assigns to each trial.

Source code and data: [GitHub]({REPO_URL}).
""")
