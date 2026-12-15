# A Dashboard of AI Use in Interventional Clinical Trials Registered on ClinicalTrials.gov

A weekly-updated dashboard of interventional clinical trials on ClinicalTrials.gov that use artificial intelligence (AI). It extends the 1,212 expert-annotated trials of Bozkurt et al. (JAMA Network Open, 2026) with trials first posted after that study's search date (December 17, 2025), which are annotated by a large language model (Claude Haiku 5.5) using the same annotation guideline.

**Dashboard:** [https://ai-trials-dashboard.streamlit.app](https://ai-trials-dashboard.streamlit.app)

## How it works

Every Monday, `pipeline.ipynb` searches ClinicalTrials.gov with the original study's search terms and eligibility criteria. Trials from the original study keep the reviewers' annotations; newly posted trials are annotated once by the model with `codebook_v2.md`. The updated data is committed to `data/` and shown on the dashboard.

## Repository contents

| Path | Content |
| --- | --- |
| `pipeline.ipynb` | Search, eligibility, annotation and output |
| `codebook_v2.md` | Annotation codebook used by the model |
| `streamlit_app.py` | Dashboard |
| `.github/workflows/weekly_update.yml` | Weekly schedule |
| `data/gold_labels.csv` | Reviewer annotations of the 1,212 original trials |
| `data/llm_labels.jsonl` | Model annotations |
| `data/dashboard_trials.csv` | Table shown on the dashboard |
| `data/run_log.csv` | One line per weekly run |

## Running locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Citation

> Bozkurt S, Kar I, Balaji S, Ilhanli N, Ramalingam S, Ismail A, Parikh RB. Artificial intelligence use in interventional clinical trials registered on ClinicalTrials.gov. *JAMA Netw Open.* 2026;9(11):e2642797. doi:[10.1001/jamanetworkopen.2026.42797](https://doi.org/10.1001/jamanetworkopen.2026.42797)
