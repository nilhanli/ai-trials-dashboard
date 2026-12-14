# Annotation codebook: AI use in interventional clinical trials

Annotate each trial from its registry text only: title, brief summary, detailed description, interventions, and conditions. Do not use outside knowledge about the trial, sponsor, or product. When the text does not support a category, choose the "Unclear" option rather than guessing.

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

If AI used = no, leave all other fields empty.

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
| Unclear | The registry text does not state or clearly imply the input data |

Decision rules:
- Choose Multimodal whenever the registry text names more than one type of input data used by the AI (e.g., images plus EHR data; EEG plus clinical data; speech that is transcribed and processed as text, as in ambient AI scribes).
- Choose Unclear when the registry text does not name or describe the AI's input data. Do not infer the input from the clinical setting, the procedure, or the type of device (e.g., do not assume images because the trial involves radiotherapy or surgery).
- ECG is Physiological Signals & Sensor Data, also when ECG images are analyzed. Echocardiography and other ultrasound are Visual.

---

## 3. Generative AI (yes / no)

**Yes** only if the registry text explicitly states that the trial uses generative AI: it names a large language model or generative model (e.g., LLM, GPT, ChatGPT, Gemini, Claude, Llama, "generative AI"), or states that the AI generates text, images, audio, or video.
**No** otherwise. An "AI chatbot", "conversational agent", "virtual assistant", or "AI documentation tool" is No unless the text states it is based on a large language model or generative AI.

---

## 4. AI agent (yes / no)

**Yes** if the text describes the AI as an agent or as acting autonomously across multiple steps (e.g., "AI agent", "autonomous agent", "multi-agent system", a system that plans and carries out actions such as follow-up or care coordination on its own).
**No** otherwise.

---

## Output format

Return one JSON object per trial:

```json
{
  "ai_used": "yes | no",
  "exclusion_reason": "classical_statistics | not_artificial_intelligence | background_only | null",
  "modality": "<category from section 2 or null>",
  "generative_ai": "yes | no | null",
  "ai_agent": "yes | no | null",
  "evidence": "<short quote from the registry text supporting the AI, modality, and generative AI decisions>",
  "confidence": "high | medium | low"
}
```
