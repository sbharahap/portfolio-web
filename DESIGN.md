# Design System — Satria Baladewa Harahap Portfolio (`sbharahap.my.id`)

Committed visual system captured for Impeccable consistency across all 10 generated portfolio routes (`/`, `/llm`, `/cv`, `/applevision`, `/mt-tech`, `/mt-commercial`, `/general`, `/marketing`, `/tutor-coding`, `/tutor-math`).

## 1. Pinned Visual Identity (Owner-Approved)
- **Theme default:** Low-Glare Warm Matte Stone Light Mode (`#E4E1DA` matte stone canvas, `#EEECE6` soft warm-parchment cards, `#E0DDD4` secondary surface, `#D6D2C8` matte media stage) with full Dark Mode parity (`#0D1117` canvas, `#151B23` surface, `#1B232E` raised) persisted via `localStorage['satria-theme-v2']`.
- **Color Hierarchy (60-30-10, WCAG AA >= 4.5:1 Verified on All Light Surfaces):**
  - **60% Neutrals:** Matte warm stone (light) or warm charcoal (dark) surfaces with 3 WCAG AA text roles (`--ink: #171A21`, `--body: #363D49`, `--muted: #4F5765` in light mode).
  - **30% Electric Sapphire Blue (`--accent`):** `#0058B8` (light, >= 5.01:1 on `#E0DDD4`) / `#38BDF8` (dark) with vivid tinted fills and subtle luminous badge glow for technical metrics, badges, links, and dates.
  - **10% Signature Vivid Magenta-Violet (`--volt`):** `linear-gradient(135deg, #9333EA 0%, #BE185D 100%)` (WCAG AA 5.38:1 to 6.04:1 white text contrast across the full gradient; `--volt-text: #9A1AA6` >= 5.03:1) reserved for primary CTAs, active filter states (with dark-tinted count pill 7.73:1 to 8.58:1), scroll progress, and luminous icon accents.
  - **Semantic Accents:** Vivid Orange-Amber (`#A33F00` light >= 4.73:1 / `#FBBF24` dark) for awards/publications/hackathons/ML; Vivid Emerald (`#00704B` light >= 4.52:1 / `#34D399` dark) for verified certifications and Computer Vision category tags, paired with luminous tints and subtle glows.
- **Typography:** `Plus Jakarta Sans` (600, 700) for headings and display figures; `Inter` (400, 500, 600) for body copy and controls; `font-variant-numeric: tabular-nums` on stat values, counts, and metric chips.

## 2. Responsive, Navigation & Modal Ergonomics
- **Compact Mobile Hero (`<= 860px`):** Horizontal portrait identity bar + compact stat strip bring the first project card dramatically higher on mobile (`390x844`), while `minmax(min(100%, ...), 1fr)` prevents horizontal overflow down to `320px`.
- **Mobile Navigation (`<= 860px`):** Accessible hamburger toggle (`#mobile-menu-toggle`) reveals `#mobile-nav-drawer` with active-section highlighting for Work, Experience, Skills, and Education alongside sticky Theme Toggle and Download CV.
- **Modal History & Accessibility:** Project modals sync with `history.pushState` / `popstate` / `hashchange` so browser Back cleanly closes the modal; keyboard `Tab` / `Shift+Tab` is trapped inside open modals and lightboxes, with immediate HTML5 video pause and focus restoration on close.
- **Information Density:** Outer project tiles show concise `card_summary`, 3 key metrics, and 4 core tools; compact `#work` header fits the top row's 3 metrics inside 1280x720 and 1366x768 laptop viewports. All 57 skills on `/` are balanced across a 3x2 grid plus a secondary `Developer Tools` strip, and the 4 National Competition certificates render in a compact 4-column desktop row (zoomable fullscreen).
- **CV Actions & Analytics:** Navbar `View CV` opens an inline browser tab preview, while Hero `Download CV (PDF)` triggers direct file download via `download`; Vercel Web Analytics (`/_vercel/insights/script.js`) tracks device distribution and route visits without cookies.
- **Social Sharing & Performance:** Dedicated `1200x630` Open Graph preview (`og_card.jpg`) and lightweight `960x540` `mira_deck_overview_thumb.jpg` (~60 KB) for grid thumbnails while keeping full 4K `mira_deck_overview.jpg` inside the modal lightbox.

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
