# A Dashboard of AI Use in Interventional Clinical Trials Registered on ClinicalTrials.gov

A weekly-updated dashboard of interventional clinical trials on ClinicalTrials.gov that use artificial intelligence (AI). AI use in each trial is annotated by a large language model (Claude Haiku 5.5) with a codebook based on the annotation guideline of Bozkurt et al. (JAMA Network Open, 2026), and validated against that study's 1,212 expert-annotated trials.

**Dashboard:** [https://ai-trials-dashboard.streamlit.app](https://ai-trials-dashboard.streamlit.app)

## How it works

Every Monday, `pipeline.ipynb` searches ClinicalTrials.gov with the original study's search terms and eligibility criteria. New trials, and trials whose registry text has changed, are annotated by the model with `codebook_v2.md`. The updated data is committed to `data/` and shown on the dashboard.

## Repository contents

| Path | Content |
| --- | --- |
| `pipeline.ipynb` | Search, eligibility, annotation and output |
| `codebook_v2.md` | Annotation codebook used by the model |
| `streamlit_app.py` | Dashboard |
| `.github/workflows/weekly_update.yml` | Weekly schedule |
| `data/gold_labels.csv` | Expert annotations of the 1,212 original trials, used for validation |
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
