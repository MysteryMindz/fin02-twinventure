# Founder Assumptions Wizard — Core C02

**Goal:** A judge can configure an order-based startup with guided, bounded, editable input steps and immediately see real Python financial results.

**Branch:** feat/demo-qa (isolated Git worktree). Main remains untouched while Render is being provisioned.

**Scope:** Frontend Startup Studio (three stages: capital/costs, demand/price, staffing/stock/marketing). Values from existing BusinessCase, no duplicate numerical engine, no invented market research. Show validation and preserve entered values. On completion clear stale forecasts, set founder_estimate provenance on genuine edits and navigate to the Financial Twin.

**Test-driven steps:**
1. Add an optional real-Chrome integration test that fails because the Wizard does not exist.
2. Implement the minimum UI, change handlers and state transitions.
3. Confirm test passes for valid inputs, rejects impossible selling price without changing the case, and displays actual updated financial outputs.
4. Run Node syntax and complete backend pytest; review any changed assumptions and browser errors.
5. Commit feature branch. Do not merge or push main until Render is confirmed.

**Review focus:** invalid numeric entries, stale case after changes, source type mislabeled synthetic, changing tabs, mobile viewport overflow.
