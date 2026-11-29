# Ultimate presentation versus the public Core demo

Internal release check, 30 November 2026. The available local file is `VentureTwin_Ultimate_FINAL_8_Slides.pptx` in Downloads. It has eight slides, including an unfinished proposed-demo checklist on slide 8. It still contains team placeholders, so it is not proven to be byte-identical to the locked upload. The user reports that the upload contains team names and the demo link and cannot be replaced. **Do not edit or resubmit the deck.**

Classification here means **Working**: implemented and verified on the public URL; **Partial**: meaningful code/UI but narrower than the deck; **Planned**: absent or lacking independent verification. The public release `298ff882aa009f2f0cc59c6b1a255e46bb636669` passed the public route, asset, synthetic-run and session-isolation checker as the audit baseline. Recheck `/health`, assets and the judge flow after each new deployment; a GitHub push alone is not live verification.

| Deck claim | Status | Code / public demonstration | Judge interpretation risk | Small safe response |
| --- | --- | --- | --- | --- |
| AI idea and customer validation | Partial | Studio interpretation and customer funnel in `static/app.js`; offline hypotheses and optional provider in `app/`. Numeric demand remains founder entered. | AI may sound like independent demand research. | State hypotheses and source basis at entry and in results. |
| Financial forecasts, costs, pricing and break-even | Working | `simulation.py` financial kernel and Financial Twin. One order-based INR business; simplified same-month settlement. | Industry-specific accounting may be inferred. | Keep scope and settlement note visible. |
| Market and competitor intelligence | Partial | Market Battlefield founder-supplied evidence and optional OpenStreetMap context in `market_evidence.py`. No verified market share or dynamic rival model. | Competitor activity may sound live and predictive. | Label records as context and shocks as assumptions. |
| Monte Carlo and scenario comparison | Working | Seeded 10,000-path Core simulation in `simulation.py`; War Room P10/P50/P90 and shortfall frequency. | Shortfall frequency could be read as real-world probability. | Keep model-conditional label adjacent to metric. |
| Operational constraints and supplier timing | Partial | Main model caps orders by staff/equipment/stock. Advanced Core Lab has a separate operations simulation in `operations_simulation.py` and `working_capital.py`. | Deck describes one connected operations/finance twin. | Explicitly identify the Advanced Lab as a separate experimental model. |
| Dynamic supplier, queue and rival agents; industry archetypes | Planned | No verified public integrated agent/queue system or industry switch. The Core case is `order_based`. | High, especially if slide 8's checklist is in the uploaded copy. | Do not add inert selectors; list these as Ultimate roadmap. |
| Adversarial attack and failure autopsy | Working, with bounded search | War Room calls attack/autopsy endpoints and displays source-stage deltas. Search is grid-bounded and causes are model mechanisms. | "Worst" can imply global optimality or empirical causality. | Use bounded/hypothetical wording. |
| Strategy rescue and optimization | Partial | Costed pre-launch interventions and paired samples in `app/`; Advanced Lab has an independent operational rescue frontier. | Full robust portfolio/multi-site optimization is not present. | Demonstrate tested intervention comparison; disclose finite candidate set. |
| Evidence-driven learning | Partial | `evidence.py` supports explicit CSV pilot revision, prior run preservation and before/after forecast; sample CSV is synthetic. | Real customer learning may be inferred from sample data. | Mark synthetic sample and provenance at the import step. |
| Out-of-sample backtesting and calibrated 80% bands | Planned | No held-out real-sales evaluation. Slide 6 calls 80% a target, not an achieved result. | A skim may turn target into claimed accuracy. | App must state no empirical calibration or accuracy claim. |
| Versioned, reproducible decision evidence | Working for internal replay | `proof.py` hashes a model receipt and recomputes it; Decision Proof UI exports and verifies. Source authenticity is not cryptographically established. | "Proof" may imply real-world validation. | Keep internal-reproducibility disclaimer next to receipt. |

## Highest-risk gaps

1. Slide 3/4/8 can imply that industry adapters, autonomous operations and calibration already run in a unified twin. The main public UI needs an immediate Core-versus-Ultimate scope statement.
2. The deck's generic proposed wording and absent verified screenshots cannot be repaired. The first screen must show the actual differentiator and launch a real calculation in one click.
3. Judges need visible transitions through forecast, attack, rescue, evidence and proof; a results-level next-step cue avoids relying on documentation.

No measured real-world success, forecast accuracy, market demand or commercial benchmark is claimed by this document. The synthetic benchmark verifies model arithmetic and reproducibility only.
