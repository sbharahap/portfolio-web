# Design System — Satria Baladewa Harahap Portfolio (`sbharahap.my.id`)

Committed visual system captured for Impeccable consistency across all 10 generated portfolio routes (`/`, `/llm`, `/cv`, `/applevision`, `/mt-tech`, `/mt-commercial`, `/general`, `/marketing`, `/tutor-coding`, `/tutor-math`).

## 1. Pinned Visual Identity (Owner-Approved)
- **Theme default:** Low-Glare Warm Matte Stone Light Mode (`#E4E1DA` matte stone canvas, `#EEECE6` soft warm-parchment cards, `#DDD9D0` secondary surface, `#D6D2C8` matte media stage — eliminates white Retina screen glare while keeping cards bright and legible) with full Dark Mode parity (`#0D1117` canvas, `#151B23` surface, `#1B232E` raised) persisted via `localStorage['satria-theme-v2']`.
- **Color Hierarchy (60-30-10):**
  - **60% Neutrals:** Matte warm stone (light) or warm charcoal (dark) surfaces with 3 WCAG AA text roles (`--ink: #1C1F26`, `--body: #3E4552`, `--muted: #555D6B` in light mode).
  - **30% Technical Blue (`--accent`):** `#035E91` (light) / `#38BDF8` (dark) with subtle 10% tinted fills for technical metrics, badges, links, and dates.
  - **10% Signature Magenta-Violet (`--volt`):** `linear-gradient(135deg, #8328BF 0%, #C41E6B 100%)` (light) / `#A855F7 -> #EC4899` (dark) reserved for primary CTAs, active filter states, scroll progress, and calm 32% opacity portrait/contact focus borders.
  - **Semantic Accents:** Mineral Gold (`#9A4506` light / `#FBBF24` dark) for awards/publications/hackathons; Mineral Emerald (`#046A4D` light / `#34D399` dark) for verified certifications and Computer Vision category tags.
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
