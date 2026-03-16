% medical_kb.pl
% Medical Expert System - Knowledge Base
% COM6008: Knowledge-Based Systems in AI - CW1
% .............................................

:- dynamic reported/1.

% ============================================================
% ---- FACTS: symptom(Disease, Symptom) ----------------------
% Used for partial-match scoring only.
% ============================================================

% 1) common_cold
symptom(common_cold, fatigue).
symptom(common_cold, muscle_pain).
symptom(common_cold, headache).
symptom(common_cold, cough).
symptom(common_cold, cold).
symptom(common_cold, continuous_sneezing).
symptom(common_cold, runny_nose).

% 2) influenza
symptom(influenza, fatigue).
symptom(influenza, fever).
symptom(influenza, muscle_pain).
symptom(influenza, headache).
symptom(influenza, diarrhea).
symptom(influenza, cough).
symptom(influenza, nausea).
symptom(influenza, sore_throat).
symptom(influenza, vomiting).

% 3) diabetes
symptom(diabetes, excessive_hunger).
symptom(diabetes, frequent_urination).
symptom(diabetes, eye_problems).
symptom(diabetes, joint_pain).
symptom(diabetes, numbness).
symptom(diabetes, weight_loss).
symptom(diabetes, fatigue).

% 4) urinary_tract_infection
symptom(urinary_tract_infection, burning_urination).
symptom(urinary_tract_infection, frequent_urination).
symptom(urinary_tract_infection, abdominal_pain).
symptom(urinary_tract_infection, fever).

% 5) gastroenteritis
symptom(gastroenteritis, vomiting).
symptom(gastroenteritis, diarrhea).
symptom(gastroenteritis, dehydration).
symptom(gastroenteritis, abdominal_pain).
symptom(gastroenteritis, weakness).

% 6) migraine
symptom(migraine, headache).
symptom(migraine, blurred_vision).
symptom(migraine, stiff_neck).
symptom(migraine, mental_anxiety).
symptom(migraine, nausea).

% 7) high_blood_pressure
symptom(high_blood_pressure, dizziness).
symptom(high_blood_pressure, loss_of_balance).
symptom(high_blood_pressure, headache).
symptom(high_blood_pressure, chest_pain).
symptom(high_blood_pressure, inability_to_focus).

% 8) conjunctivitis
symptom(conjunctivitis, red_eyes).
symptom(conjunctivitis, watery_eyes).
symptom(conjunctivitis, eye_discomfort).
symptom(conjunctivitis, swollen_eyelids).
symptom(conjunctivitis, eye_pain).
symptom(conjunctivitis, sticky_eyelids).
symptom(conjunctivitis, burning_eyes).

% 9) fungal_infection
symptom(fungal_infection, itching).
symptom(fungal_infection, blisters).
symptom(fungal_infection, burning_sensation).
symptom(fungal_infection, rash).

% 10) dengue
symptom(dengue, high_fever).
symptom(dengue, pain_behind_eyes).
symptom(dengue, rash).
symptom(dengue, loss_of_appetite).
symptom(dengue, rapid_pulse).
symptom(dengue, weakness).
symptom(dengue, body_pain).

% ============================================================
% ---- DIAGNOSTIC RULES as first-class facts -----------------
% diagnostic_rule(+RuleNo, +Disease, +ConditionList)
%
% Rule identity and conditions are stored as data so Prolog
% itself is the source of truth for which rule fired.
% ============================================================

diagnostic_rule( 1, common_cold,             [runny_nose, continuous_sneezing, cough]).
diagnostic_rule( 2, common_cold,             [cold, runny_nose, cough]).
diagnostic_rule( 3, influenza,               [fever, muscle_pain, headache, cough]).
diagnostic_rule( 4, influenza,               [fever, sore_throat, cough, fatigue]).
diagnostic_rule( 5, diabetes,                [frequent_urination, excessive_hunger, weight_loss]).
diagnostic_rule( 6, diabetes,                [frequent_urination, fatigue, numbness]).
diagnostic_rule( 7, urinary_tract_infection, [burning_urination, frequent_urination]).
diagnostic_rule( 8, urinary_tract_infection, [burning_urination, abdominal_pain, fever]).
diagnostic_rule( 9, gastroenteritis,         [vomiting, diarrhea, abdominal_pain]).
diagnostic_rule(10, gastroenteritis,         [diarrhea, dehydration, weakness]).
diagnostic_rule(11, migraine,                [headache, blurred_vision, nausea]).
diagnostic_rule(12, migraine,                [headache, stiff_neck, nausea]).
diagnostic_rule(13, high_blood_pressure,     [headache, dizziness, chest_pain]).
diagnostic_rule(14, high_blood_pressure,     [dizziness, loss_of_balance, inability_to_focus]).
diagnostic_rule(15, conjunctivitis,          [red_eyes, watery_eyes, eye_discomfort]).
diagnostic_rule(16, conjunctivitis,          [swollen_eyelids, sticky_eyelids, burning_eyes]).
diagnostic_rule(17, fungal_infection,        [itching, rash, burning_sensation]).
diagnostic_rule(18, fungal_infection,        [itching, blisters, rash]).
diagnostic_rule(19, dengue,                  [high_fever, pain_behind_eyes, rash]).
diagnostic_rule(20, dengue,                  [high_fever, weakness, body_pain, loss_of_appetite]).

% ============================================================
% ---- INFERENCE RULES ---------------------------------------
% ============================================================

% all_reported(+List)
% Succeeds when every symptom in List has been asserted as reported/1.
all_reported([]).
all_reported([H|T]) :-
    reported(H),
    all_reported(T).

% rule_fired(+RuleNo, +Disease, -Conditions)
% Succeeds when the patient has reported every condition of the rule.
rule_fired(RuleNo, Disease, Conditions) :-
    diagnostic_rule(RuleNo, Disease, Conditions),
    all_reported(Conditions).

% diagnosis(+Disease)
% A disease is diagnosed if at least one of its rules fires.
diagnosis(Disease) :-
    rule_fired(_, Disease, _).

% fired_rules_for(+Disease, -FiredList)
% Returns all fired rules for a disease as a list of rule(RuleNo, Conditions) terms.
fired_rules_for(Disease, FiredList) :-
    findall(rule(RuleNo, Conditions), rule_fired(RuleNo, Disease, Conditions), FiredList).

% ============================================================
% ---- SAFETY SUBSYSTEM: Red-flag symptoms -------------------
% Entirely separate from the diagnostic KB.
% ============================================================

red_flag(chest_pain).
red_flag(rapid_pulse).
red_flag(loss_of_consciousness).
red_flag(vomiting_blood).

% urgent_warning/1 fires if a reported symptom is a red flag.
urgent_warning(Symptom) :-
    reported(Symptom),
    red_flag(Symptom).

% triggered_red_flags(-Flags)
% Returns list of all currently-reported red-flag symptom atoms.
triggered_red_flags(Flags) :-
    findall(S, urgent_warning(S), Flags).

% ============================================================
% ---- HELPERS -----------------------------------------------
% ============================================================

% match_score(+Disease, +ReportedList, -Score)
% Counts how many canonical symptoms of Disease appear in ReportedList.
match_score(Disease, ReportedList, Score) :-
    findall(S, (symptom(Disease, S), member(S, ReportedList)), Matches),
    length(Matches, Score).

% matched_symptoms(+Disease, +ReportedList, -Matched)
% Returns the subset of Disease's symptoms present in ReportedList.
matched_symptoms(Disease, ReportedList, Matched) :-
    findall(S, (symptom(Disease, S), member(S, ReportedList)), Matched).

% all_diseases(-Diseases)
all_diseases([common_cold, influenza, diabetes, urinary_tract_infection,
              gastroenteritis, migraine, high_blood_pressure,
              conjunctivitis, fungal_infection, dengue]).

% all_symptoms(-Symptoms)
% Returns every unique symptom atom: disease symptoms UNION red-flag symptoms.
% Fix: includes red_flag atoms so the Prolog symptom universe matches Python's.
all_symptoms(Symptoms) :-
    findall(S, symptom(_, S), DiseaseBag),
    findall(S, red_flag(S),   FlagBag),
    append(DiseaseBag, FlagBag, Combined),
    sort(Combined, Symptoms).