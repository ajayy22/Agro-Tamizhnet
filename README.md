# AGRO-TAMIZHNET 🌾
### Explainable, district-level crop recommendation for Tamil Nadu

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![XGBoost](https://img.shields.io/badge/Model-XGBoost-189FDD)](https://xgboost.ai/)
[![SHAP](https://img.shields.io/badge/XAI-SHAP-FF0055)](https://github.com/shap/shap)
[![Streamlit](https://img.shields.io/badge/App-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Paper](https://img.shields.io/badge/IEEE-IConSCEPT%202026-00629B?logo=ieee&logoColor=white)](#-publication)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> Most crop recommenders score ~98% on benchmark data, yet they never tell a farmer **why** a crop was chosen, and never check whether the farmer's **district has ever grown it**. AGRO-TAMIZHNET fixes both: every recommendation comes with a SHAP explanation and a check against 21 years of Tamil Nadu government crop records.

This repository contains the code, data, trained models and evaluation scripts for the paper
**"Beyond Crop Prediction: Explainable District-Level Recommendations through Historical Agricultural Evidence using AI"**, accepted for oral presentation at **IEEE IConSCEPT 2026** (NIT Puducherry).

---

## 📌 Table of contents
- [Why this project](#-why-this-project)
- [Key results](#-key-results)
- [How it works](#-how-it-works)
- [The dashboard](#-the-dashboard)
- [Repository structure](#-repository-structure)
- [Getting started](#-getting-started)
- [Notebooks walkthrough](#-notebooks-walkthrough)
- [Reproducing the paper's evaluation](#-reproducing-the-papers-evaluation)
- [Data sources](#-data-sources)
- [Limitations](#-limitations)
- [Publication](#-publication)
- [Author](#-author)

---

## 💡 Why this project

Think of a crop recommender like a GPS. A good GPS doesn't just say *"turn left"*; it shows you the map, and it knows which roads actually exist in your town.

Most crop recommenders are a GPS without a map:

| Problem | What it means for a farmer |
|---|---|
| **Black-box output** | The model returns a crop name, with no reason the farmer can check |
| **No local grounding** | Models are trained on pooled data and never compared with what a district actually grows |
| **Accuracy has saturated** | Everyone reports ~98% on the standard benchmark, so accuracy alone no longer separates good systems from bad ones |

AGRO-TAMIZHNET adds both the *reason* (SHAP) and the *map* (district history).

---

## 📊 Key results

| What we measured | Result |
|---|---|
| Held-out accuracy (440 test rows, 22 crops) | **98.64%** |
| 5-fold cross-validation accuracy | **99.32 ± 0.25%** |
| Macro precision / recall / F1 | 0.985 / 0.988 / **0.986** |
| Classifier's top-1 crop has a local historical record (31 districts × 9 weather scenarios = 279 cases) | **45%**, vs **46%** for a random crop |

> **The headline finding:** on its own, a highly accurate classifier suggests locally grown crops *no more often than chance*. That's exactly why the district evidence layer exists: every suggestion carries a support flag showing whether the district has grown that crop before.

**Explainability.** Global SHAP importance ranks humidity (0.95) and rainfall (0.94) highest, followed by phosphorus (0.76), nitrogen, potassium, temperature and pH.

| Global SHAP feature importance | Confusion matrix (held-out test set) |
|:---:|:---:|
| <img src="results/shap_global_importance.png" width="420" alt="Global SHAP feature importance"/> | <img src="results/confusion_matrix.png" width="420" alt="Confusion matrix on the held-out test set"/> |

**District evidence: Tirunelveli case study**

| Signal | Result |
|---|---|
| Dominant crop (largest cumulative area, 1997–2017) | Rice, 1,599,165 ha |
| Speciality crop (highest location quotient, ≥3 years of records) | Cotton, LQ = 1.83 |
| Navarai (summer) share of rice area | 3.67% (1998) → 39.83% (2017) |
| Registered GI product | None, and the system says so instead of inventing one |

**Seasonal shift.** Tamil Nadu's rice calendar is shifting unevenly: Tirunelveli moved +36.2 points towards the summer season, Thanjavur only +7.1, while Tiruchirappalli moved the other way. An independent statewide series (2010–20) confirms the direction: Navarai rose from 8.15% to 20.14%.

---

## ⚙️ How it works

```mermaid
flowchart LR
    A["Farmer input<br/>district + season"] --> B["Soil table +<br/>live weather (Open-Meteo)"]
    B --> C["XGBoost classifier<br/>22 crops"]
    C --> D["SHAP<br/>per-feature explanation"]
    C --> E["District evidence layer"]
    E --> E1["Historical yield<br/>(median production/area)"]
    E --> E2["Location quotient<br/>dominant vs speciality"]
    E --> E3["Rice-season shift<br/>1998 → 2017"]
    E --> E4["Verified GI products"]
    D --> F["Bilingual dashboard<br/>Tamil / English"]
    E1 --> F
    E2 --> F
    E3 --> F
    E4 --> F
```

**1. Recommendation.** An XGBoost classifier (100 trees, depth 6, learning rate 0.1) maps seven inputs (N, P, K, temperature, humidity, pH, rainfall) to one of 22 crops.

**2. Explanation.** SHAP TreeExplainer splits each prediction into per-feature contributions, so the farmer sees *what pushed the model* towards that crop. (SHAP explains the model, not the soil: it is not a causal claim.)

**3. District yield.** For each district and crop, yield is the median of yearly `production / area` from government records, instead of one global number for everyone. Estimates outside 0.05–200 t/ha are rejected; the bound's effect is tested in `evaluation/sens.py`.

**4. Dominant vs speciality crop.** A single "biggest crop" label is misleading: rice is the largest crop almost everywhere. The location quotient

$$LQ_{d,c} = \frac{A_{d,c} / A_d}{A_c / A_{TN}}$$

measures how concentrated crop *c* is in district *d* compared with the state. Both the dominant crop and the speciality crop (LQ > 1, ≥ 2,000 ha, ≥ 3 years of records) are shown separately.

**5. Seasonal shift.** Rice area is split into Kuruvai (autumn), Samba (winter) and Navarai (summer), and the 1998 vs 2017 shares are compared and cross-checked against a statewide series.

**6. GI layer.** 14 Geographical Indication products across 9 districts, each verified against at least two sources.

---

## 🖥️ The dashboard

A two-page Streamlit app, fully toggleable between **Tamil and English**:

- **Page 1: Recommendation.** Click a district on the map and pick a season. The app fetches live weather, recommends a crop with its SHAP explanation, shows the district's historical yield, and gives fertiliser guidance.
- **Page 2: Cultivation Trends.** Most-grown crops, cultivated-area trend, the rice-season shift study, and the dominant / speciality / GI profile for the selected district.

<!-- Add your screenshots to docs/ and uncomment:
<p align="center">
  <img src="docs/dashboard_home.png" width="48%"/>
  <img src="docs/dashboard_trends.png" width="48%"/>
</p>
-->

---

## 📁 Repository structure

```
agro-tamizhnet/
├── app.py                      # Streamlit app: recommendation page
├── common.py                   # Shared data loading, district maps, yield & LQ logic, GI list
├── pages/
│   └── 1_Cultivation_Trends.py # Streamlit app: district history page
├── notebooks/                  # Step-by-step research notebooks (1 → 10)
├── evaluation/                 # Scripts behind the paper's revision results
│   ├── cv.py                   #   5-fold CV for 5 classifiers + leakage-free hold-out
│   ├── grid.py                 #   hyperparameter grid search
│   ├── pfigs.py                #   confusion matrix + class-wise report
│   ├── sens.py                 #   yield plausibility-bound sensitivity
│   ├── topk.py                 #   district support check + LQ diagnostics
│   └── results/                #   saved JSON outputs
├── data/                       # Benchmark + Tamil Nadu datasets (see Data sources)
├── models/                     # Trained XGBoost model, scaler, label encoder
├── results/                    # Figures (SHAP, confusion matrix, TN trends)
├── .streamlit/config.toml      # Dashboard theme
├── requirements.txt            # Packages for the app
└── requirements-notebooks.txt  # Extra packages for notebooks 3, 8, 10
```

---

## 🚀 Getting started

**Requirements:** Python 3.10+ (developed on 3.13).

```bash
# 1. Clone the repository
git clone https://github.com/ajayy22/agro-tamizhnet.git
cd agro-tamizhnet

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install packages
pip install -r requirements.txt

# 4. Launch the dashboard
streamlit run app.py
```

The app opens at `http://localhost:8501`. Live weather needs an internet connection (Open-Meteo, no API key required).

To run the notebooks as well:

```bash
pip install -r requirements-notebooks.txt
jupyter notebook
```

---

## 📓 Notebooks walkthrough

| # | Notebook | What it does |
|---|---|---|
| 1 | `1_data_preprocessing` | Explores and prepares the 2,200-row crop benchmark |
| 2 | `2_xgboost_crop_recommendation` | Trains and compares classifiers; saves the XGBoost model |
| 3 | `3_lstm_yield_prediction` | Early global LSTM yield experiment (later replaced by the district yield estimator) |
| 4 | `4_shap_explainability` | Global and per-prediction SHAP explanations |
| 5 | `5_final_combined_output` | Recommendation + explanation in one output |
| 6 | `6_tamilnadu_analysis` | Tamil Nadu crop-production trends and season distribution |
| 7 | `7_tamilnadu_prediction_system` | District-level prediction with historical yield |
| 8 | `8_genai_explanation` | Experimental natural-language explanations with a text-generation model |
| 9 | `9_zero_input_system` | District soil + live weather, so the farmer needs no lab values |
| 10 | `10_hybrid_rag_advisory` | Experimental retrieval-based advisory over a small knowledge base |

Notebooks 3, 8 and 10 are research experiments and are not part of the deployed dashboard.

---

## 🔁 Reproducing the paper's evaluation

Run from the repository root:

```bash
python evaluation/cv.py      # 5-fold CV table + leakage-free hold-out
python evaluation/grid.py    # tuning grid (all settings within 98.24–98.81%)
python evaluation/pfigs.py   # confusion matrix + per-class precision/recall/F1
python evaluation/sens.py    # yield bound sensitivity (0.05–200 vs 0.1–100 vs 0.5–50 vs none)
python evaluation/topk.py    # district support check and LQ diagnostics
```

Outputs are written to `evaluation/results/`. Small differences (±0.2%) may appear across library versions.

---

## 🗂️ Data sources

| Dataset | Source | Used for |
|---|---|---|
| Crop Recommendation (2,200 rows, 22 crops) | Kaggle, A. Ingle | Training the classifier |
| Tamil Nadu crop production, 1997–2017 (32 districts, 41 crops) | Government of Tamil Nadu (via data.gov.in) | Yield, location quotient, seasonal shift |
| Statewide paddy season report, 2010–11 to 2019–20 | Government of Tamil Nadu Season & Crop Report | Independent check of the seasonal trend |
| Geographical Indication products | India GI Registry (DPIIT), cross-checked with NABARD | GI layer |
| Global crop yield data | FAO, via Kaggle | Early LSTM experiment (notebook 3) |
| Live weather | [Open-Meteo](https://open-meteo.com/) | Temperature, rainfall, humidity |

All datasets remain the property of their original publishers and are included here only for research reproducibility.

---

## ⚠️ Limitations

Honest about what this is and isn't:

- **Historical, not current.** District records end in 2017 (statewide in 2019–20), so the evidence layer describes established practice, not today's conditions.
- **Benchmark training data.** The classifier is trained on a public benchmark, not Tamil Nadu soil surveys. District soil values fall outside its range (nitrogen > 140 in 30 of 31 districts), so predictions there are extrapolations, which is what the support flag exposes.
- **Not field-validated yet.** No agronomist review or farmer user study has been run, so the dashboard is a research prototype.
- **Correlation, not causation.** SHAP values and seasonal trends describe patterns; they do not explain their causes.

**Planned:** post-2020 district data, expert and farmer evaluation, reconciliation with official yield statistics, and retraining on regional soil measurements.

---

## 📄 Publication

> A. Y and S. G, "Beyond Crop Prediction: Explainable District-Level Recommendations through Historical Agricultural Evidence using AI," in *Proc. IEEE Int. Conf. Signal Processing, Computation, Electronics, Power and Telecommunication (IConSCEPT)*, NIT Puducherry, Karaikal, India, Dec. 2026. *(Accepted; IEEE Xplore link will be added once published.)*

---

## 👤 Author

**Ajay Y**, M.Tech CSE (AI & ML), Vellore Institute of Technology, Chennai
Guided by **Dr. Suganya G**, School of Computer Science and Engineering, VIT Chennai

[![GitHub](https://img.shields.io/badge/GitHub-ajayy22-181717?logo=github)](https://github.com/ajayy22)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Ajay%20Y-0A66C2?logo=linkedin)](https://www.linkedin.com/in/ajay-y-60aa66226)

If you found this useful, consider giving the repo a ⭐
