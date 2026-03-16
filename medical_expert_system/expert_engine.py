"""
expert_engine.py
----------------
Medical Expert System engine.
Loads the Prolog knowledge base via pyswip (SWI-Prolog).
Falls back to a pure-Python implementation if SWI-Prolog is not installed.

Design notes
------------
* The Prolog KB is the single source of truth for rule identity and firing.
  Python never reconstructs which rule fired; it queries Prolog for that.
* List arguments are never passed as Prolog query strings.  Instead, symptoms
  are asserted one-by-one as reported/1 facts so Prolog evaluates them through
  its normal resolution — avoiding brittle string serialisation.
* The Python RULES / SYMPTOM_DB structures serve only the pure-Python fallback
  path; they are kept in sync with the KB as documentation.
"""

from pathlib import Path

KB_PATH = Path(__file__).parent / "medical_kb.pl"

# ──────────────────────────────────────────────────────────────
# 1.  Pure-Python mirror of the Prolog KB  (fallback only)
# ──────────────────────────────────────────────────────────────

SYMPTOM_DB: dict[str, list[str]] = {
    "common_cold": [
        "fatigue", "muscle_pain", "headache",
        "cough", "cold", "continuous_sneezing", "runny_nose",
    ],
    "influenza": [
        "fatigue", "fever", "muscle_pain", "headache", "diarrhea",
        "cough", "nausea", "sore_throat", "vomiting",
    ],
    "diabetes": [
        "excessive_hunger", "frequent_urination", "eye_problems",
        "joint_pain", "numbness", "weight_loss", "fatigue",
    ],
    "urinary_tract_infection": [
        "burning_urination", "frequent_urination", "abdominal_pain", "fever",
    ],
    "gastroenteritis": [
        "vomiting", "diarrhea", "dehydration", "abdominal_pain", "weakness",
    ],
    "migraine": [
        "headache", "blurred_vision", "stiff_neck", "mental_anxiety", "nausea",
    ],
    "high_blood_pressure": [
        "dizziness", "loss_of_balance", "headache", "chest_pain", "inability_to_focus",
    ],
    "conjunctivitis": [
        "red_eyes", "watery_eyes", "eye_discomfort",
        "swollen_eyelids", "eye_pain", "sticky_eyelids", "burning_eyes",
    ],
    "fungal_infection": [
        "itching", "blisters", "burning_sensation", "rash",
    ],
    "dengue": [
        "high_fever", "pain_behind_eyes", "rash",
        "loss_of_appetite", "rapid_pulse", "weakness", "body_pain",
    ],
}

# Python mirror of diagnostic_rule/3 facts — used only by python_diagnose().
# Format: (rule_no, disease, conditions_list)
RULES: list[tuple[int, str, list[str]]] = [
    ( 1, "common_cold",             ["runny_nose", "continuous_sneezing", "cough"]),
    ( 2, "common_cold",             ["cold", "runny_nose", "cough"]),
    ( 3, "influenza",               ["fever", "muscle_pain", "headache", "cough"]),
    ( 4, "influenza",               ["fever", "sore_throat", "cough", "fatigue"]),
    ( 5, "diabetes",                ["frequent_urination", "excessive_hunger", "weight_loss"]),
    ( 6, "diabetes",                ["frequent_urination", "fatigue", "numbness"]),
    ( 7, "urinary_tract_infection", ["burning_urination", "frequent_urination"]),
    ( 8, "urinary_tract_infection", ["burning_urination", "abdominal_pain", "fever"]),
    ( 9, "gastroenteritis",         ["vomiting", "diarrhea", "abdominal_pain"]),
    (10, "gastroenteritis",         ["diarrhea", "dehydration", "weakness"]),
    (11, "migraine",                ["headache", "blurred_vision", "nausea"]),
    (12, "migraine",                ["headache", "stiff_neck", "nausea"]),
    (13, "high_blood_pressure",     ["headache", "dizziness", "chest_pain"]),
    (14, "high_blood_pressure",     ["dizziness", "loss_of_balance", "inability_to_focus"]),
    (15, "conjunctivitis",          ["red_eyes", "watery_eyes", "eye_discomfort"]),
    (16, "conjunctivitis",          ["swollen_eyelids", "sticky_eyelids", "burning_eyes"]),
    (17, "fungal_infection",        ["itching", "rash", "burning_sensation"]),
    (18, "fungal_infection",        ["itching", "blisters", "rash"]),
    (19, "dengue",                  ["high_fever", "pain_behind_eyes", "rash"]),
    (20, "dengue",                  ["high_fever", "weakness", "body_pain", "loss_of_appetite"]),
]

ADVICE: dict[str, str] = {
    "common_cold":              "Rest, stay hydrated, and use over-the-counter cold remedies. See a doctor if symptoms worsen after 10 days.",
    "influenza":                "Rest and fluids are key. Antiviral medication may help if started within 48 hours. Seek medical care if breathing is affected.",
    "diabetes":                 "Consult a physician immediately for blood glucose testing. Lifestyle changes and medication management are essential.",
    "urinary_tract_infection":  "Drink plenty of water. A doctor will likely prescribe antibiotics. Complete the full course.",
    "gastroenteritis":          "Stay hydrated with oral rehydration salts. Avoid solid food initially. Seek care if symptoms persist beyond 48 hours.",
    "migraine":                 "Rest in a dark, quiet room. Over-the-counter pain relief may help. Consult a neurologist for recurring attacks.",
    "high_blood_pressure":      "Avoid salt and stress. Seek urgent medical evaluation. Medication may be required.",
    "conjunctivitis":           "Avoid touching your eyes. Wash hands frequently. Antibiotic or antihistamine eye drops may be prescribed.",
    "fungal_infection":         "Apply antifungal cream as directed. Keep the affected area clean and dry. See a doctor if it spreads.",
    "dengue":                   "Seek immediate medical attention. There is no specific antiviral; treatment is supportive (fluids, rest, fever management).",
}

# ──────────────────────────────────────────────────────────────
# 2.  Safety subsystem — red-flag symptoms
#     Python dict mirrors red_flag/1 facts in medical_kb.pl.
# ──────────────────────────────────────────────────────────────

RED_FLAGS: dict[str, str] = {
    "chest_pain":            "⚠️ Chest pain can indicate a serious cardiac condition. Seek urgent medical evaluation immediately.",
    "rapid_pulse":           "⚠️ Rapid pulse may indicate a serious underlying condition. Seek medical attention promptly.",
    "loss_of_consciousness": "🚨 Loss of consciousness is a medical emergency. Call emergency services immediately.",
    "vomiting_blood":        "🚨 Vomiting blood requires immediate emergency attention. Call emergency services now.",
}


def get_triggered_red_flag_symptoms(reported: list[str]) -> list[str]:
    """Return red-flag symptom names present in reported (Python path)."""
    return [sym for sym in RED_FLAGS if sym in reported]


def get_red_flag_messages(reported: list[str]) -> list[str]:
    """Return user-facing warning messages for red-flag symptoms in reported."""
    return [RED_FLAGS[sym] for sym in get_triggered_red_flag_symptoms(reported)]


# ──────────────────────────────────────────────────────────────
# 3.  Status + explanation helpers  (shared by both paths)
# ──────────────────────────────────────────────────────────────

def _compute_status_and_explanation(
    fired: list[dict], score: int, pct: float
) -> tuple[str, str]:
    """
    Derive (status, explanation) from inference results.

    Strong match  — at least one rule fired.
    Possible match — no rule fired, overlap >= 40 %, AND >= 2 matched symptoms.
    Weak match    — otherwise.
    """
    if fired:
        return "Strong match", "Exact rule fired"
    elif pct >= 40 and score >= 2:
        return "Possible match", "Partial symptom overlap only"
    else:
        return "Weak match", "Partial symptom overlap only"


# ──────────────────────────────────────────────────────────────
# 4.  Shared helpers
# ──────────────────────────────────────────────────────────────

def get_all_symptoms() -> list[str]:
    """Sorted unique list of all disease symptoms plus red-flag symptoms."""
    all_s: set[str] = set()
    for symptoms in SYMPTOM_DB.values():
        all_s.update(symptoms)
    all_s.update(RED_FLAGS.keys())
    return sorted(all_s)


# ──────────────────────────────────────────────────────────────
# 5.  Pure-Python forward-chaining diagnosis  (fallback)
# ──────────────────────────────────────────────────────────────

def python_diagnose(reported: list[str]) -> list[dict]:
    """
    Pure-Python diagnosis — mirrors the Prolog inference exactly.
    Rule identity comes from the RULES list (which mirrors diagnostic_rule/3).
    """
    reported_set = set(reported)
    results = []

    for disease, symptoms in SYMPTOM_DB.items():
        matched = [s for s in symptoms if s in reported_set]
        score   = len(matched)
        pct     = round(score / len(symptoms) * 100, 1) if symptoms else 0.0

        fired = [
            {"rule_no": rno, "conditions": conds}
            for rno, d, conds in RULES
            if d == disease and all(c in reported_set for c in conds)
        ]

        status, explanation = _compute_status_and_explanation(fired, score, pct)

        if score > 0:
            results.append({
                "disease":     disease.replace("_", " ").title(),
                "score":       score,
                "total":       len(symptoms),
                "pct":         pct,
                "matched":     matched,
                "fired_rules": fired,
                "status":      status,
                "explanation": explanation,
                "advice":      ADVICE.get(disease, "Please consult a healthcare professional."),
            })

    results.sort(
        key=lambda x: (len(x["fired_rules"]) > 0, x["score"], x["pct"]),
        reverse=True,
    )
    return results


# ──────────────────────────────────────────────────────────────
# 6.  Prolog path helpers
# ──────────────────────────────────────────────────────────────

def _prolog_atom_to_str(atom) -> str:
    """Convert a pyswip Atom or string to a plain Python str."""
    # pyswip may return Atom objects; str() on them gives the atom name.
    return str(atom)


def _prolog_list_to_py(pl_list) -> list[str]:
    """
    Convert a pyswip list (nested cons cells or plain Python list) to
    a flat list of plain Python strings.
    """
    if isinstance(pl_list, list):
        return [_prolog_atom_to_str(item) for item in pl_list]
    # pyswip sometimes returns a Functor for '.' (cons cell) — flatten it.
    result = []
    node = pl_list
    while node:
        try:
            result.append(_prolog_atom_to_str(node.args[0]))
            node = node.args[1]
        except (AttributeError, IndexError):
            break
    return result


# ──────────────────────────────────────────────────────────────
# 7.  Prolog integration via pyswip  (optional)
# ──────────────────────────────────────────────────────────────

def _try_prolog_diagnose(reported: list[str]) -> tuple[list[dict], list[str]] | None:
    """
    Diagnosis via SWI-Prolog.

    Key design points
    -----------------
    * Symptoms are asserted one-by-one via assertz — no list serialisation.
    * Fired rules are queried from Prolog via fired_rules_for/2 and
      diagnostic_rule/3, so Prolog is the sole source of truth for rule
      identity and firing — Python does not reconstruct this.
    * matched_symptoms/3 is queried from Prolog for the matched list.
    * match_score/3 is queried from Prolog for the numeric score.
    * Red flags are queried via triggered_red_flags/1 from the safety KB.
    """
    try:
        from pyswip import Prolog  # type: ignore
        prolog = Prolog()
        prolog.consult(str(KB_PATH))

        # --- Assert symptoms into Prolog working memory ---
        # Each symptom is asserted individually — no list serialisation.
        for s in reported:
            prolog.assertz(f"reported({s})")

        diseases = [
            "common_cold", "influenza", "diabetes",
            "urinary_tract_infection", "gastroenteritis", "migraine",
            "high_blood_pressure", "conjunctivitis", "fungal_infection", "dengue",
        ]

        results = []
        for disease in diseases:
            total = len(SYMPTOM_DB.get(disease, []))

            # --- Query Prolog for the score (symptoms matched) ---
            # match_score/3 uses member/2 over reported working memory.
            # We pass an atom list built from the reported symptoms that are
            # known to this disease — but the simpler approach is to let
            # Prolog count via the dynamic reported/1 facts directly.
            # We use a findall inside Prolog via match_score_dynamic/2 below.
            # Since match_score/3 requires a list arg, we use the asserted
            # facts path: query matched_symptoms/3 which uses symptom/2 + reported/1.
            matched_res = list(prolog.query(f"matched_symptoms({disease}, _, Matched)"))
            if matched_res:
                matched_atoms = _prolog_list_to_py(matched_res[0].get("Matched", []))
            else:
                matched_atoms = []
            score = len(matched_atoms)
            pct   = round(score / total * 100, 1) if total else 0.0

            # --- Query Prolog for fired rules ---
            # fired_rules_for/2 returns rule(RuleNo, Conditions) terms.
            # diagnostic_rule/3 gives us the conditions for each rule number.
            fired_res = list(prolog.query(f"fired_rules_for({disease}, FiredList)"))
            fired = []
            if fired_res:
                pl_fired_list = fired_res[0].get("FiredList", [])
                if isinstance(pl_fired_list, list):
                    for term in pl_fired_list:
                        # Each term is rule(RuleNo, Conditions)
                        try:
                            rule_no    = int(str(term.args[0]))
                            conditions = _prolog_list_to_py(term.args[1])
                            fired.append({"rule_no": rule_no, "conditions": conditions})
                        except (AttributeError, IndexError, ValueError):
                            pass

            status, explanation = _compute_status_and_explanation(fired, score, pct)

            if score > 0 or fired:
                results.append({
                    "disease":     disease.replace("_", " ").title(),
                    "score":       score,
                    "total":       total,
                    "pct":         pct,
                    "matched":     matched_atoms,
                    "fired_rules": fired,
                    "status":      status,
                    "explanation": explanation,
                    "advice":      ADVICE.get(disease, "Please consult a healthcare professional."),
                })

        # --- Query Prolog safety subsystem for red flags ---
        flag_res = list(prolog.query("triggered_red_flags(Flags)"))
        triggered_flags = (
            _prolog_list_to_py(flag_res[0].get("Flags", [])) if flag_res else []
        )

        # --- Retract all reported symptoms to clean working memory ---
        for s in reported:
            list(prolog.query(f"retract(reported({s}))"))

        results.sort(
            key=lambda x: (len(x["fired_rules"]) > 0, x["score"], x["pct"]),
            reverse=True,
        )
        return results, triggered_flags

    except Exception:
        return None


# ──────────────────────────────────────────────────────────────
# 8.  Public entry points
# ──────────────────────────────────────────────────────────────

def diagnose(
    reported: list[str],
    use_prolog: bool = True,
) -> tuple[list[dict], str]:
    """Run diagnosis and return (results_list, engine_label)."""
    if use_prolog:
        prolog_result = _try_prolog_diagnose(reported)
        if prolog_result is not None:
            results, _ = prolog_result
            return results, "SWI-Prolog (via pyswip)"
    return python_diagnose(reported), "Python (built-in fallback)"


def diagnose_with_flags(
    reported: list[str],
    use_prolog: bool = True,
) -> tuple[list[dict], str, list[str], list[str]]:
    """
    Extended entry point returning diagnosis plus red-flag data.

    Returns
    -------
    results       : list of diagnosis result dicts
    engine_label  : which engine was used
    flag_symptoms : list of triggered red-flag symptom names
    flag_messages : list of user-facing warning strings
    """
    if use_prolog:
        prolog_result = _try_prolog_diagnose(reported)
        if prolog_result is not None:
            results, flag_symptoms = prolog_result
            flag_messages = [RED_FLAGS[s] for s in flag_symptoms if s in RED_FLAGS]
            return results, "SWI-Prolog (via pyswip)", flag_symptoms, flag_messages

    results       = python_diagnose(reported)
    flag_symptoms = get_triggered_red_flag_symptoms(reported)
    flag_messages = get_red_flag_messages(reported)
    return results, "Python (built-in fallback)", flag_symptoms, flag_messages