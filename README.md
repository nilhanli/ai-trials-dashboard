# A Dashboard of AI Use in Interventional Clinical Trials Registered on ClinicalTrials.gov

A weekly-updated dashboard of interventional clinical trials on ClinicalTrials.gov that use artificial intelligence (AI). AI use, data modality and generative AI are annotated by a large language model (Claude Haiku 5.5) with a codebook based on the annotation guideline of Bozkurt et al. (JAMA Network Open, 2026). The annotations were validated against that study's expert annotations and a blinded review of newly registered trials.

**Dashboard:** [https://ai-trials-dashboard.streamlit.app](https://ai-trials-dashboard.streamlit.app)

## How it works

Every Monday, `pipeline.ipynb` searches ClinicalTrials.gov with the original study's search terms and eligibility criteria. New trials, and trials whose registry text has changed, are annotated by the model with `codebook/codebook_v3.md`. The updated data is committed to `data/` and shown on the dashboard.

## Repository contents

| Path | Content |
| --- | --- |
| `pipeline.ipynb` | Search, eligibility, annotation and output |
| `codebook/codebook_v3.md` | Annotation codebook used by the model |
| `streamlit_app.py` | Dashboard |
| `.github/workflows/weekly_update.yml` | Weekly schedule |
| `data/llm_labels.jsonl` | Model annotations (earlier pilot annotations are kept in the file and not used) |
| `data/dashboard_trials.csv` | Table shown on the dashboard |
| `data/run_log.csv` | One line per weekly run |

## Running locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Citation

> Bozkurt S, Kar I, Balaji S, Ilhanli N, Ramalingam S, Ismail A, Parikh RB. Artificial intelligence use in interventional clinical trials registered on ClinicalTrials.gov. *JAMA Netw Open.* 2026;9(11):e2642797. doi:[10.1001/jamanetworkopen.2026.42797](https://doi.org/10.1001/jamanetworkopen.2026.42797)
