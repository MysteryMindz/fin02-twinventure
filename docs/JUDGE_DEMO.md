# Judge-Controlled VentureTwin Demo (Core Alpha)

**Never call synthetic numbers real market findings.** Run the backend using `scripts/start.ps1` (Windows). Open http://127.0.0.1:8000/. The entire working experience uses Python numerical endpoints, not hardcoded dashboard data.

## 4-minute sequence

| Time | Action | Observable evidence |
|---|---|---|
| 0:00–0:30 | Startup Studio: enter an order-based idea and location; ask for hypotheses | Customer assumptions and unanswered validation questions; no invented customer counts |
| 0:30–1:15 | Financial Twin: adjust all major financial values; run model | Revenue, operating profit, break-even daily orders, cash trajectory, favorable/base/downside scenarios and pricing table |
| 1:15–1:45 | War Room: manipulate demand, pricing, marketing, supplier price, competitor pressure and capital | Recomputed cash P10/P50/P90, modeled shortfall frequency, capacity limits |
| 1:45–2:25 | Press **Break My Startup** and open Autopsy | Bounded selected shock, first shortfall, source assumptions and formula chain |
| 2:25–3:05 | Press **Find Rescue Strategy** then Reverse Solve | Paired cash deltas and constrained strategy ranking, including honest no-feasible-rescue case |
| 3:05–3:40 | Evidence Lab: preview SYNTHETIC CSV and accept a new version | Genuine numerical recomputation and old/new modeled closing cash |
| 3:40–4:00 | Decision Proof: generate/verify receipt and export report | Hashed, replayable model evidence (not proof of business success) |

## Offline sample numbers

Synthetic kiosk with 60 daily orders, 26 days, ₹120 selling price, ₹50 variable cost, ₹95k fixed+marketing; operating profit ₹14,200/month; break-even 53 whole orders/day. Under 25% persistent demand drop: −₹13,100/month, cash below zero in month 12 (with ₹1.5 lakh remaining after setup). This is deliberately easy for a judge to hand-check.

## Judge challenge

Ask the judge to choose a demand drop, supply-cost shock, price, or available capital. If the bounded optimizer cannot save the business, show that result and explain why; no fake rescue. Verify unchanged seed/sample size replay and the price elasticity assumption.

## Demo backup

- The app runs without the LLM provider, PostgreSQL, Node or live map data.
- OpenAPI at `/docs` is available if the UI encounters trouble.
- Screenshots in `docs/screenshots/` are genuine browser renders, but **not** proof of real market outcome calibration.
- If an API call fails, show the error and rerun with the synthetic fixture rather than fabricating output.
