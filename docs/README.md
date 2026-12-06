# Docs

Start with [strategy.md](strategy.md): the project on one page. Everything else sits in a folder by what it is for.

| Folder | What's inside | Who it's for |
|---|---|---|
| [strategy.md](strategy.md) | The project on one page: goal, desk rule, architecture, timeline, points, risks, metrics, roles | Team |
| [guide/](guide/README.md) | The build guide, parts 1–14: from an empty table to a measured, presented project | Team and anyone building one |
| [wiring/](wiring/README.md) | Every wire of the node and the gateway: step-by-step diagrams (SVG, PNG), the breadboard layout, the scripts that draw them. The public website's Wiring page reads `wiring/svg/` | Team |
| [desk-setup/](desk-setup/README.md) | Where the parts stand on the desk, the node tower and the prism sign: interactive figures, PNGs, the A4 drawing sheet, the print pack (`print/`: QR desk cards, camera notice) | Team |
| [team/](team/README.md) | Working documents: grading, definition of done, build plan, problem board, equipment and budget, purchase orders, checkpoint video, report draft | Team |
| [proposal/](proposal/proposal.pdf) | The proposal, Thai-English (XeLaTeX), updated 18 Nov 2026 from the one submitted on 30 Oct | Course |

Kept out of Git, local only: `course-brief/` (the course's brief) and `receipts/` (purchase receipts).

Elsewhere in the repo: the live dashboard is [`../dashboard/`](../dashboard/), the report's numbers come from
[`../cloud/metrics.sql`](../cloud/metrics.sql), test logs are in [`../logs/`](../logs/README.md), the AI model's
report is [`../ml/report.md`](../ml/report.md), and the final talk (Thai deck and EN/TH script) is in [`../presentation/`](../presentation).

The public website (`site/`, live at https://ghost-desk-monitor-site.vercel.app) covers what outsiders need: the overview, how it works, the AI, the hardware, the prototyping (the physical build) and the wiring. The live dashboard is at https://ghost-desk-monitor.vercel.app.
Anything about grades, owners, deadlines, problems or money stays here.
