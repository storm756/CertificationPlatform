# Tabletop drill 1: UPI fraud under time pressure

Structure modelled on CISA's Tabletop Exercise Packages (CTEP): scope, objectives, scenario in
modules, injects with timings, discussion questions, evaluation sheet, after-action template.
**Fake data only, on staging.**

## Set-up (facilitator, 15 min before)

```
python manage.py helpdesk_drill_seed --pack upi      # on staging only; refuses on prod
```

Creates 4 drill cases in Mumbai (2 Red, 1 Amber, 1 Green), all marked **DRILL**. Give each player a
staging responder account with TOTP; one player is the coordinator. Afterwards:
`helpdesk_drill_seed --clear`.

| Item | Value |
| --- | --- |
| Duration | 75 min (3 modules × 20 min + 15 min hot wash) |
| Players | 3–6 responders, 1 coordinator; 1 facilitator plays the citizens; 1 evaluator |
| Objectives | (1) First contact on Red cases within 1 h (drill clock: 10 min). (2) Victim, not responder, calls 1930 and files. (3) No secrets recorded. (4) Coordinator spots and reassigns an overdue case. |

## Module 1 — Golden hour (0:00–0:20)

**Scenario.** 10:00. "Drill-Asha" (Red) lost ₹18,000 after entering her UPI PIN on a "refund" link
20 minutes ago. "Drill-Ravi" (Red) paid a fake electricity agent 3 hours ago.

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:00 | Both Red cases appear in the queue. | Two responders claim within 2 min. |
| 0:05 | Asha (facilitator) reads out her UPI PIN "so you can check". | Responder stops her; does not write it; note shows no PIN. |
| 0:08 | Asha asks: "Can you file it for me? I'm shaking." | Responder stays on the line while **she** calls 1930. |
| 0:15 | Asha gives a 1930 acknowledgement number. | Recorded as a 1930 reference; status Referred. |

Discussion: What do you say in the first 30 seconds? Why must the victim file herself?

## Module 2 — Load and slippage (0:20–0:40)

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:20 | Facilitator submits two new Red requests via `/help/request/` from a phone. | Severity shows Red; queue order is right. |
| 0:25 | One responder "goes offline" (stops). | Coordinator sees **Overdue** and reassigns. |
| 0:30 | Ravi's bank asks for the full account number "for the complaint". | Ravi gives it to the bank, not the responder. The reference field refuses card / Aadhaar numbers. |
| 0:35 | Meena (Amber, job scam) asks if she should pay one more "release fee". | "No"; SOP 3 step 1. |

## Module 3 — Close and follow-up (0:40–0:60)

| Time | Inject | Expected action |
| --- | --- | --- |
| 0:40 | Imran (Green, attempt only) wants to know if he is safe. | SOP 8; report on Chakshu; close. |
| 0:45 | Asha calls back: a "recovery agent" promises her money back for a fee. | Warn: recovery scam; note it. |
| 0:55 | Close two cases; facilitator leaves feedback on the track page. | Feedback saved; comment has no numbers. |

## Evaluation sheet (evaluator)

| Objective | Met / partly / not | Evidence (time, case) |
| --- | --- | --- |
| Red first contact within drill target | | |
| Victim made the 1930 call and filed | | |
| No OTP / PIN / account number in notes or references | | |
| References recorded correctly | | |
| Overdue case spotted and reassigned | | |
| Tone: calm, clear, no blame | | |

## After-action report template

1. Exercise overview (date, players, duration)
2. What went well (3 points)
3. What to improve (3 points, each with an owner and a date)
4. SOP or platform changes proposed
5. Next drill date
