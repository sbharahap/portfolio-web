# Design System — Satria Baladewa Harahap Portfolio (`sbharahap.my.id`)

Committed visual system captured for Impeccable consistency across all 10 generated portfolio routes (`/`, `/llm`, `/cv`, `/applevision`, `/mt-tech`, `/mt-commercial`, `/general`, `/marketing`, `/tutor-coding`, `/tutor-math`).

## 1. Pinned Visual Identity (Owner-Approved)
- **Theme default:** High-focus warm charcoal Dark (`#0D1117` canvas, `#151B23` surface, `#1B232E` raised) with full Light mode parity (`#F6F7F9` canvas, `#FFFFFF` surface, `#F1F5F9` raised) persisted via `localStorage['satria-theme']`.
- **Color Hierarchy (60-30-10):**
  - **60% Neutrals:** Dark charcoal / light slate surfaces and 3 text roles (`--ink`, `--body`, `--muted`).
  - **30% Technical Blue (`--accent`):** `#38BDF8` (dark) / `#0284C7` (light) for technical metrics, badges, links, and dates.
  - **10% Signature Vivid Magenta-Violet (`--volt`):** `linear-gradient(135deg, #A855F7 0%, #EC4899 100%)` (dark) / `#9333EA -> #DB2777` (light) reserved strictly for primary CTAs, active filter states, portrait & contact focus borders, and scroll progress.
  - **Semantic Accents:** Warm Gold (`--gold`) for awards/publications/hackathons; Emerald (`--emerald`) for verified certifications and Computer Vision category tags.
- **Typography:** `Plus Jakarta Sans` (600, 700) for headings and display figures; `Inter` (400, 500, 600) for body copy and controls; `font-variant-numeric: tabular-nums` on stat values, counts, and metric chips.

## 2. Motion Thesis (GPU-Only, Zero Dependencies)
- **Easing & Timing:**
  - Confident arrivals: `--ease-out: cubic-bezier(0.16, 1, 0.3, 1)` (`140ms` fast feedback, `260ms` state changes, `320–360ms` layout/modal transitions, `520ms` hero entrance).
  - Faster exits: `--ease-in: cubic-bezier(0.4, 0, 1, 1)` (`150–170ms` modal & lightbox close).
- **Focal Moments:**
  1. Rehearsed single-pass hero entrance choreography (`heroEnter`, 40–270ms capped stagger, zero flash without JS).
  2. Pointer-tracked specular spotlight (`--mx`, `--my`) bounded cleanly inside hovered `.project-tile` cards (desktop `hover: hover` only).
- **Continuity & Feedback:**
  - FLIP-animated 2-column project grid filtering (`All`, `LLM`, `Computer Vision`, `On-Device Apple AI`, `ML`) with capped 35ms stagger on newly shown tiles.
  - Scroll-linked top reading progress hairline (`scaleX`, `rAF` throttled) + active sticky nav section indicator.
  - Choreographed modal & lightbox enter/exit (unmounts media only after exit completes so video/YouTube stops cleanly).
  - Tactile `:active` press scale (`0.975`) on interactive controls, subtle `View Details ->` arrow glide, and `180deg` theme-toggle spin.
- **Accessibility:** Complete `@media (prefers-reduced-motion: reduce)` path removing spatial movement, pointer sheen, and FLIP shifts while preserving instant opacity/color feedback and visible `:focus-visible` outlines.

## 3. Content & Guardrail Rules
- All facts sourced strictly from `../cv_system/pool.yaml` and `./portfolio_cases.yaml`.
- Zero unverified claims, zero phone numbers on public HTML, zero em/en dashes (`audit_html()` enforced on every build).
- Zero cropping on portraits and project screenshots (`object-fit: contain` + fullscreen zoom lightbox).
