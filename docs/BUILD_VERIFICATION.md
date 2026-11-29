# Core Alpha 0.2.0 — Build Verification Log

**Status:** tested developer alpha, not full PS-FIN-02 completion. All numeric demo values are synthetic; no empirical calibration or customer demand validation is claimed.

## Tests performed in authoring container

- `cd services/api && python -m pytest -q` — **29 passing backend unit/integration tests**.
- `python scripts/benchmark_core.py` — **6/6 independent synthetic checks**, including baseline arithmetic, demand shock, seeded replay, zero paired delta, adversarial bounds and percentile ordering.
- `node --check services/api/app/static/app.js && node --check services/api/app/static/advanced.js && node --check services/api/app/static/advanced_extra.js` — JavaScript syntax check passed.
- Earlier Core 0.1.0 browser smoke was verified. Retest of the original browser suite in this session exceeded the execution timeout; **not counted as newly passing**.
- New `/advanced` screen has syntax/static route validation but **not yet a passing real Chromium interaction test**.
- `python -m compileall -q services/api/app services/api/tests` — passed.

### Tested illustrative case

| Quantity | Expected |
|---|---:|
| Capital | INR 400,000 |
| Setup expense | INR 250,000 |
| Starting cash after setup | INR 150,000 |
| Daily demand | 60 orders |
| Operating days | 26/month |
| Unit selling price | INR 120 |
| Unit variable cost | INR 50 |
| Monthly fixed cost | INR 80,000 |
| Monthly marketing | INR 15,000 |
| Baseline month-1 operating profit | INR 14,200 |
| Operating break-even | 53 whole daily orders |
| 25% sustained demand shock monthly profit | INR -13,100 |
| First negative cash month during sustained 25% shock | Month 12 |

## Environment limitations / unverified elements

- Browser networking policy prevented direct Chromium navigation to localhost. The smoke test used the same HTML, CSS and JavaScript with real FastAPI `TestClient` calls bridged into Chromium, not static simulated answers. Verify network access and CORS manually on Windows.
- The optional Next.js/TypeScript frontend is authored but its dependencies were not downloaded; npm build and TypeScript checks have **not** passed. The tested primary frontend is the dependency-free FastAPI-served UI.
- Live OSM competitor lookup and external LLM gateway are optional and **not verified against providers**; offline rule-based idea drafting works.
- Benchmarks measure internal arithmetic/reproducibility; **no empirical startup prediction accuracy, competitor product comparison, or investor outcome study** exists.
- Multi-user authentication, rate limiting, threat modeling, accessibility audit and production hosting have **not** been completed.
- GitHub repository was not created or pushed by the Chat authoring session. The package includes local Git history and safe push scripts.
