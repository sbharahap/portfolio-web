# Satria Baladewa Harahap Portfolio (`sbharahap.my.id`)

Static, multi-route web portfolio generated from a single source of truth (`../cv_system/pool.yaml` plus `portfolio_cases.yaml`) and deployed to Vercel from `dist/`.

Live site: [https://sbharahap.my.id](https://sbharahap.my.id)

## How it works

Each career track is compiled into its own standalone HTML page with matching CV PDF downloads, verified metrics, zero-crop screenshots, video demos, and automated guardrail checks (`audit_html`) that block unverified claims or private contact info from reaching public pages.

```mermaid
flowchart LR
    POOL["cv_system/pool.yaml + presets/*.yaml"] --> BUILD["build_site.py"]
    CASES["portfolio_cases.yaml + assets/"] --> BUILD
    APPS["cv_system/applications/*.yaml"] --> BUILD
    BUILD --> AUDIT["audit_html() Guardrail Checks"]
    AUDIT --> DIST["dist/ (10 Static Routes)"]
    DIST --> VERCEL["Vercel (sbharahap.my.id)"]
```

## Live routes

| Route | Target role / track |
| :--- | :--- |
| `/` | AI Engineer (Full: LLM, RAG & Computer Vision) |
| `/applevision` | AI Engineer (Apple Frameworks, On-Device Vision & Media) |
| `/llm` | AI Engineer (LLM, RAG & Agentic AI) |
| `/cv` | AI/ML Engineer (Computer Vision) |
| `/mt-tech` | Management Trainee (Technology & Operations) |
| `/mt-commercial` | Management Trainee (Commercial & Marketing) |
| `/general` | General Technology Product & Digital Growth |
| `/marketing` | Social Media Specialist & Digital Marketer |
| `/tutor-coding` | Coding & AI Tutor (Junior & Senior High School) |
| `/tutor-math` | Mathematics Tutor (Junior & Senior High School, UTBK) |

## Features

- Warm matte stone light mode default with dark mode toggle (`localStorage`)
- Multi-category project filtering (`All`, `LLM`, `Computer Vision`, `On-Device Apple AI`, `Machine Learning`) with FLIP transitions
- Project detail modal with fullscreen image lightbox and local MP4 / YouTube demos
- Complete `@media (prefers-reduced-motion: reduce)` support and zero external JS dependencies

## Build locally

```bash
python3 build_site.py
python3 -m http.server 8080 --directory dist
```

## Deploy

Push `dist/` and `vercel.json` to `main`. Vercel serves `dist/` directly as configured in `vercel.json`.
