# Annotation codebook: AI use in interventional clinical trials

Version 3 (study). Version 2 with the Unclear and Multimodal rules clarified. Derived from the pilot codebook v2, which was based on the annotation guideline of Bozkurt et al. (JAMA Netw Open, 2026).

Annotate each trial from the registry fields provided: title, brief summary, conditions, intervention types, names and descriptions, and sentences mentioning AI terms. The sentences mentioning AI terms were extracted from the whole registry record, so they can come from sections that are not shown. Do not use outside knowledge about the trial, sponsor, or product. When neither the text nor the procedure or device it describes supports a category, choose the "Unclear" option rather than guessing.

---

## 1. AI used (yes / no)

Does the trial itself use, test, or deliver an AI or machine-learning method?

**Yes** if the trial uses any of the following as part of the study:
- Machine learning (supervised or unsupervised)
- Deep learning, neural networks (CNN, RNN, transformers)
- Decision trees, random forests, gradient boosting, other ensemble methods
- Reinforcement learning
- Bayesian classifiers
- Natural language processing, large language models, text-mining models
- Any tool or model explicitly described as "AI", "artificial intelligence", or "machine learning"

**No** if any of the following applies, with the matching exclusion reason:
- `classical_statistics`: only classical statistical models (linear, logistic, or Cox regression; standard nomograms; simple risk scores), or a "predictive/prediction model" with no AI or ML method described
- `not_artificial_intelligence`: "AI" stands for something else (e.g., aromatase inhibitor, adequate intake, apnea index)
- `background_only`: AI or ML is mentioned only as background, motivation, or future work, not as part of this trial

If AI used = no, leave the modality and generative AI fields empty.

---

## 2. Data modality (choose one)

The main type of data the AI takes as input.

| Category | Definition |
|---|---|
| Visual | Images or video: radiology, endoscopy, pathology slides, photographs, retinal images, video recordings |
| Text | Free text: clinical notes, patient messages, chatbot or LLM conversations in text, documents |
| Structured Clinical Data | Tabular clinical data: EHR fields, lab values, questionnaires, demographics, registries |
| Physiological Signals & Sensor Data | Waveforms and sensor streams: ECG, EEG, EMG, continuous glucose monitoring, wearables, accelerometers, gait sensors |
| Audio/Speech | Speech or sound recordings: voice, conversations, heart or lung sounds |
| Behavioral & Interaction Data | Data on user behavior or interaction: app use, VR/AR performance, game play, engagement logs |
| Biomarker/Omics Data | Genomic, proteomic, metabolomic, or other molecular data |
| Social Media | Posts or data from social media platforms |
| Healthcare Administrative and Operational Data | Claims, scheduling, staffing, or other operational records |
| Multimodal | Two or more of the above combined as AI input (e.g., images + EHR; audio + text) |
| Unclear | Neither the registry text nor the procedure or device it describes indicates the input data |

Decision rules:
- Choose Multimodal whenever the registry text names more than one kind of input data used by the AI, that is, data from two or more categories in the table (e.g., images plus EHR data; EEG plus clinical data; speech that is transcribed and processed as text, as in ambient AI scribes). Several data types within one category are not Multimodal (e.g., MRI and ultrasound images are both Visual).
- When the registry text does not name the AI's input data, infer the modality from the procedure or device the AI works with (e.g., AI-assisted colonoscopy, endoscopy or ultrasound → Visual; a risk score calculated from the electronic health record → Structured Clinical Data). Choose Unclear only when neither the text nor the procedure or device indicates the input data.
- ECG is Physiological Signals & Sensor Data, also when ECG images are analyzed. Echocardiography and other ultrasound are Visual.

---

## 3. Generative AI (yes / no)

**Yes** only if the registry text explicitly states that the trial uses generative AI: it names a large language model or generative model (e.g., LLM, GPT, ChatGPT, Gemini, Claude, Llama, "generative AI"), or states that the AI generates text, images, audio, or video.
**No** otherwise. An "AI chatbot", "conversational agent", "virtual assistant", or "AI documentation tool" is No unless the text states it is based on a large language model or generative AI.

---

## Output

For each trial, record:

| Field | Values |
|---|---|
| AI used | yes, no |
| Exclusion reason | classical_statistics, not_artificial_intelligence, background_only; empty if AI used = yes |
| Data modality | one category from section 2; empty if AI used = no |
| Generative AI | yes, no; empty if AI used = no |
| Evidence | a short quote from the registry text supporting the decisions |
