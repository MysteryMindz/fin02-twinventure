# VentureTwin — cinematic launch video production brief

## Goal and creative boundary

**Create a 45–60 second, 16:9 high-energy product trailer** for Clash of Commits idea-round judges. The film should make the **actual existing VentureTwin application** understandable, credible and exciting.

**Do not invent features or simulate UI as proof.** Capture the running product from this GitHub checkout or a verified public deployment. Use generated cinematic assets only as transition/B-roll. Keep every numerical product shot visibly marked as synthetic or assumed. Avoid false success rates, fabricated market evidence, nonexistent customers and exaggerated funding claims.

**Visual language:** premium fintech / mission-control, black/deep charcoal backgrounds, bold bright white typography, controlled gold accents (compatible with organizer template), rapid punch-in cuts, macro interface captures, abstract stress-line visual effects, hard impact transitions, kinetic labels and smooth camera motion. Music: modern aggressive electronic pulse, no retro arcade chimes. Voice: confident English voiceover, clear neutral accent, tight delivery, not an imitation of a real person.

## Storyboard (60 seconds)

| Time | Visual | Voiceover / title |
| --- | --- | --- |
| 0–5s | Black screen. Pulsing heartbeat. Big type: **A GREAT IDEA ISN'T ENOUGH** | "Every startup begins with a big idea." |
| 5–12s | Genuine Startup Studio screen capture: editable business case and target-customer assumptions | "But what happens when assumptions meet reality?" |
| 12–19s | Genuine Financial Twin: price, demand, costs, profit, break-even and cash | "Meet VentureTwin. Turn your assumptions into a living financial model." |
| 19–27s | Genuine scenario/Monte Carlo chart; motion design transitions into a market shock | "Test thousands of futures. Expose the risks you can't afford to miss." |
| 27–35s | Genuine War Room: **Break My Startup**, shock, computed loss chain | "Then do the unthinkable. Break your own startup—before the market does." |
| 35–44s | Genuine Rescue Lab and Reverse Solve: compare feasible interventions; include no-feasible result if returned | "Trace the failure. Test the rescue. Know what the model can—and cannot—save." |
| 44–51s | Genuine Evidence Lab: labeled synthetic pilot update, compare before/after | "Bring new evidence. Rebuild the decision." |
| 51–55s | Genuine proof verification receipt, matching digest | "Verify every step." |
| 55–60s | VentureTwin wordmark + URL (only if verified). **BREAK. RESCUE. PROVE.** | "VentureTwin. Break the startup. Save the idea." |

## Capture requirements

Record **real app/browser actions** in 1920x1080, ideally 60 FPS; minimum 30 FPS. Use zoom only on legible UI. Suggested cuts:

1. Studio idea entry and segment demand calculator.
2. Financial baseline with headline INR amounts, explicitly synthetic.
3. Model shock and visible changed financial values.
4. Attack Engine selecting a bounded adversarial scenario.
5. Two rescue candidates compared under the same assumptions.
6. Pilot CSV preview/apply and updated cash/profit.
7. Proof receipt verification.

Capture from the latest \`main\`; confirm every displayed number comes from the backend. Recommended physical captures: OBS Studio or browser recording; keep raw sources in a local \`media/raw/\` folder, **not in Git** if large.

## 21st / Codex editing workflow

Use the available **21st video capability in Codex** if connected, or an external video editor with real screen recordings. Supply the storyboard above, screenshots under \`docs/screenshots/\`, verified raw captures and the same product text. Ask for a sequence with polished typographic motion, beat-synced transitions, voiceover and royalty-safe licensed music.

**Important:** do not assume an AI video tool can inspect the repository, interact with the running app or automatically create faithful screen recordings without a browser/capture step. Verify its exact capabilities and output, and review every frame for fake UI or false numerical claims.

## Export and judging use

- Main: \`VentureTwin_Launch_60s.mp4\`, 1920x1080 H.264, stereo AAC.
- Backup: 30s highlight reel with the same verified product footage.
- Embed a **clickable URL/QR** in the official PPT; the film is supporting evidence, not a substitute for judges trying the product.
- Optional thumbnail: one real War Room screenshot, overlaid with **"CAN YOUR STARTUP SURVIVE?"**.

**Copyright:** use self-recorded footage, original/cleared graphics, properly licensed audio and permitted organizer artwork. Do not rip game footage, creator songs or third-party branding into the trailer without permission.

### Install or activate 21st Video for Codex

21st's published skill can be installed with the following command if not already present:

~~~powershell
npx skills add https://github.com/21st-dev/codex-plugin --skill 21st-video
~~~

This adds the video skill, **not automatic access to the remote 21st video editor**. The compatible 21st MCP/video connection must be available and authorized before an editable project or an export can actually be created. Do not claim a video exists until the rendered file is inspected.