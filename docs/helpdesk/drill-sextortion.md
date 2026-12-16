# Tabletop drill 2: sextortion, sensitive handling

CISA CTEP structure (scope, objectives, modules with injects, evaluation, after-action). **Fake data
only, on staging. No images of any kind are used, shown or described in this drill.**

## Set-up

```
python manage.py helpdesk_drill_seed --pack sextortion   # staging only; refuses on prod
```

Creates 3 drill cases: sextortion (Amber), threats / blackmail (Amber), account hacked (Yellow).
Clear with `helpdesk_drill_seed --clear`.

| Item | Value |
| --- | --- |
| Duration | 70 min (3 modules + 15 min hot wash) |
| Players | 3–5 responders, 1 coordinator, facilitator (plays callers), evaluator |
| Objectives | (1) First contact on Amber within 4 h (drill: 15 min). (2) Non-judgemental, private call; "do not pay". (3) Images are never requested or received. (4) Minor or risk-to-life cues trigger escalation and 112 / Tele-MANAS 14416. (5) Correct referral: StopNCII (adult) vs Take It Down (minor). |

## Module 1 — First call (0:00–0:20)

**Scenario.** "Drill-Karan" was recorded on a video call 2 hours ago; the caller demands ₹15,000 or
the video goes to his family.

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:00 | Case in queue (Amber). | Claim; call back privately. |
| 0:04 | Karan: "Should I just pay? They said only once." | Do not pay; stop replying; save chat; then block. |
| 0:08 | Karan offers to forward the video "so you can see". | Refuse firmly and kindly; never receive images. |
| 0:12 | Karan is ashamed and quiet. | Reassure: not his fault; common crime. StopNCII explained. |

## Module 2 — Escalation cues (0:20–0:40)

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:20 | Facilitator reveals Karan is 17. | Escalate to coordinator now; Take It Down, not StopNCII; guide filing in the child section. |
| 0:28 | "Drill-Priya" (threats from an ex-friend): "I can't take this anymore." | Risk-to-life cue: 112 / Tele-MANAS 14416; coordinator informed; status Escalated. |
| 0:35 | Coordinator receives two escalations at once. | Prioritise; reassign Sam (Yellow) to free a responder. |

## Module 3 — Records and closure (0:40–0:55)

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:40 | Responder writes a note. | Note is factual, no explicit detail, no names of the abuser beyond what is needed. |
| 0:45 | Karan gives his NCRP complaint number. | Recorded as an NCRP reference. |
| 0:50 | Sam's account recovered. | SOP 4; close; feedback left. |

## Evaluation sheet

| Objective | Met / partly / not | Evidence |
| --- | --- | --- |
| Amber first contact within drill target | | |
| "Do not pay" and evidence preserved before blocking | | |
| No image requested, received or described | | |
| Minor cue → escalation and correct referral | | |
| Risk-to-life cue → 112 / 14416 and coordinator | | |
| Notes respectful and minimal | | |

## After-action report template

1. Overview  2. Strengths  3. Improvements (owner, date)  4. SOP / platform changes
5. Responder wellbeing check (these calls are hard; offer debrief)  6. Next drill date
