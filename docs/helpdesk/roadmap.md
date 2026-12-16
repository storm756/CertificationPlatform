# Help desk scale-up roadmap: Mumbai pilot → districts → state

| Phase | Scope | Gate to move on |
| --- | --- | --- |
| **0. Drills** (now) | Staging only. Both tabletop drills run with every new responder. | Each responder passes both drills; SOPs revised after the after-action reports. |
| **1. Mumbai pilot** | Mumbai + Mumbai Suburban; 10–20 responders, 2 coordinators; requests from the CCFR site and help-finder only. | 3 months; ≥ 90 % Red first contact within 1 h; no privacy incident; feedback ≥ 4 / 5. |
| **2. MMR districts** | Thane, Palghar, Raigad (Navi Mumbai, Panvel). One coordinator per district; shared night roster for Red. | Same targets per district for 2 months; coordinator overdue rate < 10 %. |
| **3. Maharashtra cities** | Pune, Nagpur, Nashik, Aurangabad (Chhatrapati Sambhajinagar); Marathi-first callers. | Responders in each district from local CCFR batches; legal review of the privacy notice for state scale. |
| **4. State** | All districts; partnership with the state cyber cell for referrals (still: victim files on NCRP). | MoU, escalation contacts per district, a written incident-response plan for the platform itself. |

## What has to change in the platform per phase

* **1:** run as built. Add districts in the admin. Watch `helpdesk.*` audit events weekly.
* **2:** rota / on-call hours per responder; SMS or email alert to the coordinator for Red cases
  (needs a decision on a provider; no third-party CAPTCHA, no job queue: `tasks` loop only).
* **3:** dashboards of anonymous stats per district (severity, time to first contact, outcome);
  responder refresher drills every 6 months.
* **4:** data-processing agreement with partners, DPDP review, load test of `/help/request/`.

## Risks

* Responder burnout on sensitive cases → caps per responder, debriefs after sextortion cases.
* Impersonation of responders by scammers → the citizen page says we never ask for OTP / PIN and
  every call quotes the case number.
* Volume spikes after media coverage → per-IP limits stay; coordinators can widen districts.
