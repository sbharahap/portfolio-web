# Build static HTML/CSS/JS with a Python generator targeting Vercel

We generate the static `dist/` site with a zero-dependency Python script (`build_site.py`, reading `cv_system/pool.yaml` and `portfolio_cases.yaml`) and deploy to Vercel with `cleanUrls: true` in `vercel.json`. Avoiding Node/React framework overhead keeps builds under a second, enforces the exact same verified-skill and `/humanizer` guardrails as `build_cv.py`, and supports unlimited static path routes (including optional `/p/<slug>` pages for priority applications) without subdomains or server costs.
