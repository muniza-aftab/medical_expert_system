# Medical Expert System
### COM6008 Knowledge-Based Systems in AI — CW1

A rule-based expert system for medical diagnosis built with:
- **Prolog** (`medical_kb.pl`) — knowledge base with 20 diagnostic rules
- **Python** (`expert_engine.py`) — inference engine with Prolog bridge + pure-Python fallback
- **Streamlit** (`app.py`) — interactive web interface

---

## Quick Start (VS Code)

### 1. Install Python dependencies
```bash
pip install streamlit pandas
```

### 2. Run the app
```bash
streamlit run app.py
```
The app opens automatically at `http://localhost:8501`

---

## Optional: Enable SWI-Prolog Engine

If you want to use the actual Prolog inference engine:

1. Install [SWI-Prolog](https://www.swi-prolog.org/Download.html)
2. Install pyswip:
   ```bash
   pip install pyswip
   ```
3. Toggle **"Use SWI-Prolog engine"** in the sidebar

> The app works perfectly without SWI-Prolog — it automatically uses the Python engine.

---

## File Structure

```
medical_expert_system/
├── medical_kb.pl       ◄── PROLOG KNOWLEDGE BASE (facts + 20 rules)
├── expert_engine.py    ◄── Python inference engine + Prolog bridge
├── app.py              ◄── Streamlit UI
├── requirements.txt
└── README.md
```

---

## The 20 Diagnostic Rules (in medical_kb.pl)

| # | Disease | Key Conditions |
|---|---------|---------------|
| 1 | Common Cold | runny_nose ∧ continuous_sneezing ∧ cough |
| 2 | Common Cold | high_fever ∧ cold ∧ headache |
| 3 | Influenza | fever ∧ diarrhea ∧ vomiting |
| 4 | Influenza | fever ∧ cough ∧ sore_throat ∧ muscle_pain |
| 5 | Influenza | fatigue ∧ muscle_pain ∧ nausea |
| 6 | Diabetes | excessive_hunger ∧ frequent_urination ∧ weight_loss |
| 7 | Diabetes | numbness ∧ fatigue ∧ eye_problems |
| 8 | UTI | burning_urination ∧ frequent_urination |
| 9 | UTI | burning_urination ∧ abdominal_pain ∧ fever |
| 10 | Gastroenteritis | vomiting ∧ diarrhea ∧ abdominal_pain |
| 11 | Gastroenteritis | dehydration ∧ weakness ∧ diarrhea |
| 12 | Migraine | headache ∧ blurred_vision ∧ nausea |
| 13 | Migraine | stiff_neck ∧ indigestion ∧ acidity ∧ mental_anxiety |
| 14 | High Blood Pressure | chest_pain ∧ headache ∧ dizziness |
| 15 | High Blood Pressure | loss_of_balance ∧ inability_to_focus ∧ dizziness |
| 16 | Conjunctivitis | red_eyes ∧ watery_eyes ∧ eye_discomfort |
| 17 | Conjunctivitis | swollen_eyelids ∧ eye_pain ∧ sticky_eyelids ∧ burning_eyes |
| 18 | Fungal Infection | itching ∧ rash ∧ burning_sensation |
| 19 | Fungal Infection | blisters ∧ body_pain ∧ itching |
| 20 | Dengue | high_fever ∧ pain_behind_eyes ∧ rash ∧ rapid_pulse |

---

## Testing Evidence

The app automatically generates a **Test Evidence Table** after each diagnosis showing symptom match scores across all 10 diseases — this satisfies the "evidence of testing" requirement in the brief.

---

> ⚠️ For educational purposes only. Not medical advice.
