# Satria Baladewa Harahap — Modular Web Portfolio

Static, multi-route web portfolio built from a single verified data store (`../cv_system/pool.yaml`) plus visual case studies (`portfolio_cases.yaml`), ready for free static hosting on **Vercel**.

## Unlisted Track Routes

Each career track has its own clean URL with **no cross-track switcher** in the navigation bar:

| Route | Purpose |
|---|---|
| `/` | Default landing — **AI Engineer (Full: LLM + Computer Vision)** |
| `/llm` | AI Engineer — **LLM, RAG & Agentic AI** |
| `/cv` | AI/ML Engineer — **Computer Vision** |
| `/mt-tech` | Management Trainee — **Technology & Operations** (<1 yr full-time) |
| `/mt-commercial` | Management Trainee — **Commercial & Marketing** (<2 yrs full-time) |
| `/general` | General — **All experiences** |
| `/marketing` | **Social Media Specialist & Digital Marketer** |
| `/p/<slug>` | Optional tailored page for priority companies (generated when an override in `../cv_system/applications/` defines `portfolio_slug:`) |

## Build Locally

```bash
python3 /Users/satriabaladewaharahap/Desktop/Portfolio/portfolio_web/build_site.py
```

Preview locally:
```bash
python3 -m http.server 8080 --directory /Users/satriabaladewaharahap/Desktop/Portfolio/portfolio_web/dist
```

## Adding Screenshots / Videos Later (0 Code Edits)

Drop images into `portfolio_web/assets/media/` using these filenames and re-run `python3 build_site.py`:
- **JOBELL:** `jobell_mac.png`, `jobell_ios.png`
- **MIRA AI:** `mira_ai_1.png`, `mira_ai_2.png`
- **INVELIO:** `invelio_1.png`, `invelio_2.png`
- **VIREEL:** `vireel_1.png`, `vireel_2.png`
- **Bitorex:** `bitorex_1.png`, `bitorex_2.png`
- **Lentera Alam:** `lentera_1.png`

## Adding Downloadable CV PDFs

Export your Overleaf PDFs and place them into `portfolio_web/assets/cv/` using the filenames in `portfolio_cases.yaml` (e.g. `Satria_AI_Engineer_Computer_Vision.pdf`). The **Download CV (PDF)** button appears automatically on any route whose PDF exists.

## Deploy to Vercel (Free)

1. Push `portfolio_web/` (or just `portfolio_web/dist/` + `vercel.json`) to a GitHub repo, or run `npx vercel --prod` inside `portfolio_web/`.
2. In Vercel project settings, set **Output Directory** to `dist` (already configured in `vercel.json`).
