#!/usr/bin/env python3
"""
Static Web Portfolio Generator for Satria Baladewa Harahap.
Reads verified facts from ../cv_system/pool.yaml + presets/*.yaml + applications/*.yaml
and visual case studies from ./portfolio_cases.yaml, then builds a high-focus dark-first
(with Light/Dark toggle), interactive Tiles Gallery + Detail Modal, icon-rich, zero-crop
HTML/CSS/JS portfolio into ./dist/ for Vercel.
"""

import datetime
import html
import os
import re
import shutil
import yaml
from PIL import Image

WEB_ROOT = os.path.dirname(os.path.abspath(__file__))
CV_ROOT = os.path.abspath(os.path.join(WEB_ROOT, "..", "cv_system"))
POOL_PATH = os.path.join(CV_ROOT, "pool.yaml")
PRESETS_DIR = os.path.join(CV_ROOT, "presets")
APPS_DIR = os.path.join(CV_ROOT, "applications")
CASES_PATH = os.path.join(WEB_ROOT, "portfolio_cases.yaml")
ASSETS_DIR = os.path.join(WEB_ROOT, "assets")
DIST_DIR = os.path.join(WEB_ROOT, "dist")


# Crisp inline SVG icon library (Lucide-style 24x24 viewBox, zero external CDN dependency)
ICONS = {
    "mail": '<path d="M4 6h16a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/><polyline points="22,8 12,13 2,8"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "github": '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>',
    "youtube": '<path d="M22.54 6.42a2.78 2.78 0 0 0-1.94-2C18.88 4 12 4 12 4s-6.88 0-8.6.46a2.78 2.78 0 0 0-1.94 2A29 29 0 0 0 1 11.75a29 29 0 0 0 .46 5.33A2.78 2.78 0 0 0 3.4 19c1.72.46 8.6.46 8.6.46s6.88 0 8.6-.46a2.78 2.78 0 0 0 1.94-2 29 29 0 0 0 .46-5.25 29 29 0 0 0-.46-5.33z"/><polygon points="9.75 15.02 15.5 11.75 9.75 8.48 9.75 15.02"/>',
    "external": '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "mappin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "briefcase": '<rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "gradcap": '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3"/><path d="M15 1v3"/><path d="M9 20v3"/><path d="M15 20v3"/><path d="M20 9h3"/><path d="M20 14h3"/><path d="M1 9h3"/><path d="M1 14h3"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "check": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "trending": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "send": '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
    "server": '<rect x="2" y="2" width="20" height="8" rx="2" ry="2"/><rect x="2" y="14" width="20" height="8" rx="2" ry="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/>',
    "zoom": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/><line x1="11" y1="8" x2="11" y2="14"/><line x1="8" y1="11" x2="14" y2="11"/>',
    "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    "arrow_right": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "close": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "play": '<polygon points="6 4 20 12 6 20 6 4"/>',
    "menu": '<line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/>',
    "chevron_down": '<polyline points="6 9 12 15 18 9"/>',
}


def icon_svg(name, size=16, cls="ic"):
    body = ICONS.get(name, ICONS["layers"])
    return (
        f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{body}</svg>'
    )


def skill_icon_for(label):
    low = label.lower()
    if any(k in low for k in ("teaching", "math", "education", "subject")):
        return "gradcap"
    if any(k in low for k in ("language", "coding")):
        return "code"
    if any(k in low for k in ("vision", "image", "detection")):
        return "eye"
    if any(k in low for k in ("llm", "agent", "ml", "deep", "ai")):
        return "cpu"
    if any(k in low for k in ("backend", "infra", "cloud", "deploy", "apple")):
        return "server"
    if any(k in low for k in ("social", "content", "marketing", "ads", "paid")):
        return "megaphone"
    if any(k in low for k in ("analytic", "data", "performance")):
        return "chart"
    return "layers"


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def esc(text):
    if text is None:
        return ""
    s = html.escape(str(text).strip())
    s = s.replace("U2-Net", "U<sup>2</sup>-Net")
    return s


def media_path(rel_path):
    return os.path.join(ASSETS_DIR, "media", rel_path)


def media_exists(rel_path):
    return os.path.isfile(media_path(rel_path))


def media_dims(rel_path):
    p = media_path(rel_path)
    if not os.path.isfile(p):
        return (0, 0)
    try:
        with Image.open(p) as im:
            return im.size
    except Exception:
        return (0, 0)


def cv_pdf_exists(filename):
    if not filename:
        return False
    return os.path.isfile(os.path.join(ASSETS_DIR, "cv", filename))


def audit_html(html_text, route_label, pool):
    clean = re.sub(r"<style.*?</style>|<script.*?</script>|<svg.*?</svg>", " ", html_text, flags=re.S)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = html.unescape(clean)
    issues = []
    for phrase in pool.get("guardrails", {}).get("forbidden_phrases", []):
        if phrase in ("—", "–"):
            if phrase in clean:
                issues.append(f"Forbidden dash ({phrase})")
        else:
            if re.search(rf"\b{re.escape(phrase)}\b", clean, flags=re.IGNORECASE):
                issues.append(f"Forbidden phrase: {phrase}")
    if "+6289696530344" in clean or "896-9653-0344" in clean:
        issues.append("Phone number leaked to public web page!")
    if issues:
        raise ValueError(f"Guardrail failure on route '{route_label}':\n  - " + "\n  - ".join(issues))


CSS = """
:root {
  /* Default: Low-Glare Warm Matte Stone Canvas + Vivid Luminous WCAG-AA Accents */
  --bg: #E4E1DA;
  --bg-glow: rgba(168, 85, 247, 0.055);
  --bg-glow-2: rgba(0, 88, 184, 0.045);
  --surface: #EEECE6;
  --surface-2: #E0DDD4;
  --surface-hover: #E8E5DD;
  --media-bg: #D6D2C8;
  --nav-bg: rgba(228, 225, 218, 0.92);
  --modal-backdrop: rgba(20, 22, 28, 0.56);
  --border: rgba(28, 31, 38, 0.10);
  --border-strong: rgba(28, 31, 38, 0.17);
  --ink: #171A21;
  --body: #363D49;
  --muted: #4F5765;
  /* Vivid Electric Sapphire Blue Text (>= 5.01:1 WCAG AA) + Luminous Neon Icon & Glow */
  --accent: #0058B8;
  --accent-ic: #0077FF;
  --accent-solid: #0066CC;
  --accent-hover: #004796;
  --accent-tint: rgba(0, 122, 255, 0.16);
  --accent-border: rgba(0, 118, 255, 0.50);
  --accent-glow: rgba(0, 122, 255, 0.30);
  /* Signature Vivid Magenta-Violet Accent (WCAG AA >= 5.38:1 text + Luminous Glow) */
  --volt: linear-gradient(135deg, #9333EA 0%, #BE185D 100%);
  --volt-hover: linear-gradient(135deg, #7E22CE 0%, #9D174D 100%);
  --volt-solid: #D946EF;
  --volt-ic: #C026D3;
  --volt-ink: #FFFFFF;
  --volt-text: #9A1AA6;
  --volt-tint: rgba(217, 70, 239, 0.17);
  --volt-border: rgba(217, 70, 239, 0.52);
  --volt-glow: rgba(217, 70, 239, 0.34);
  --volt-card-glow: rgba(192, 38, 211, 0.18);
  --spotlight-1: rgba(217, 70, 239, 0.10);
  --spotlight-2: rgba(0, 122, 255, 0.06);
  /* Calm warm-stone secondary buttons */
  --btn-blue-bg: #EEECE6;
  --btn-blue-border: rgba(28, 31, 38, 0.17);
  --btn-blue-ink: #171A21;
  --btn-blue-hover-bg: #E0DDD4;
  --btn-blue-hover-ink: #171A21;
  --count-bg: rgba(28, 31, 38, 0.08);
  /* Vivid Luminous Orange-Amber Text (>= 4.73:1 WCAG AA) + Luminous Icon & Glow */
  --gold: #A33F00;
  --gold-ic: #EA580C;
  --gold-tint: rgba(249, 115, 22, 0.18);
  --gold-border: rgba(249, 115, 22, 0.54);
  --gold-glow: rgba(249, 115, 22, 0.30);
  /* Vivid Luminous Emerald Green Text (>= 4.52:1 WCAG AA) + Luminous Icon & Glow */
  --emerald: #00704B;
  --emerald-ic: #059669;
  --emerald-tint: rgba(16, 185, 129, 0.18);
  --emerald-border: rgba(16, 185, 129, 0.56);
  --emerald-glow: rgba(16, 185, 129, 0.30);
  --shadow: 0 8px 22px rgba(28, 31, 38, 0.065), 0 2px 5px rgba(28, 31, 38, 0.035);
  --shadow-sm: 0 2px 6px rgba(28, 31, 38, 0.045), 0 1px 2px rgba(28, 31, 38, 0.03);
  --tile-hover-shadow: 0 10px 24px rgba(28, 31, 38, 0.09), 0 2px 12px var(--volt-card-glow);
  --focus-card-shadow: 0 10px 24px rgba(28, 31, 38, 0.075), 0 0 20px var(--volt-card-glow);
  --radius: 12px;
  --maxw: 1120px;
  /* Motion tokens */
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in: cubic-bezier(0.4, 0, 1, 1);
  --t-fast: 140ms;
  --t-med: 260ms;
  --t-slow: 520ms;
}

html[data-theme="dark"] {
  --bg: #0D1117;
  --bg-glow: rgba(168, 85, 247, 0.125);
  --bg-glow-2: rgba(236, 72, 153, 0.085);
  --surface: #151B23;
  --surface-2: #1B232E;
  --surface-hover: #1E2836;
  --media-bg: #0A0E13;
  --nav-bg: rgba(13, 17, 23, 0.86);
  --modal-backdrop: rgba(6, 9, 14, 0.84);
  --border: rgba(255, 255, 255, 0.09);
  --border-strong: rgba(255, 255, 255, 0.17);
  --ink: #F2F5F9;
  --body: #BAC5D3;
  --muted: #8998AC;
  --accent: #38BDF8;
  --accent-ic: #38BDF8;
  --accent-solid: #0EA5E9;
  --accent-hover: #38BDF8;
  --accent-tint: rgba(56, 189, 248, 0.14);
  --accent-border: rgba(56, 189, 248, 0.38);
  --accent-glow: rgba(56, 189, 248, 0.22);
  --volt: linear-gradient(135deg, #9333EA 0%, #BE185D 100%);
  --volt-hover: linear-gradient(135deg, #A855F7 0%, #DB2777 100%);
  --volt-solid: #D946EF;
  --volt-ic: #E879F9;
  --volt-ink: #FFFFFF;
  --volt-text: #E879F9;
  --volt-tint: rgba(217, 70, 239, 0.15);
  --volt-border: rgba(217, 70, 239, 0.50);
  --volt-glow: rgba(217, 70, 239, 0.34);
  --volt-card-glow: rgba(168, 85, 247, 0.15);
  --spotlight-1: rgba(217, 70, 239, 0.10);
  --spotlight-2: rgba(56, 189, 248, 0.04);
  --btn-blue-bg: #1B232E;
  --btn-blue-border: rgba(255, 255, 255, 0.17);
  --btn-blue-ink: #F2F5F9;
  --btn-blue-hover-bg: #232D3B;
  --btn-blue-hover-ink: #FFFFFF;
  --count-bg: rgba(255, 255, 255, 0.16);
  --gold: #FBBF24;
  --gold-ic: #FBBF24;
  --gold-tint: rgba(251, 191, 36, 0.18);
  --gold-border: rgba(251, 191, 36, 0.44);
  --gold-glow: rgba(251, 191, 36, 0.22);
  --emerald: #34D399;
  --emerald-ic: #34D399;
  --emerald-tint: rgba(52, 211, 153, 0.20);
  --emerald-border: rgba(52, 211, 153, 0.52);
  --emerald-glow: rgba(52, 211, 153, 0.22);
  --shadow: 0 12px 34px rgba(0, 0, 0, 0.38);
  --shadow-sm: 0 4px 16px rgba(0, 0, 0, 0.24);
  --tile-hover-shadow: 0 12px 32px rgba(0, 0, 0, 0.36), 0 0 24px var(--volt-card-glow);
  --focus-card-shadow: 0 0 38px var(--volt-card-glow), var(--shadow);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
::selection {
  background: var(--volt-tint);
  color: var(--ink);
}
:focus-visible {
  outline: 2px solid var(--volt-solid);
  outline-offset: 2px;
}
body {
  margin: 0;
  overflow-x: clip;
  background-color: var(--bg);
  background-image:
    radial-gradient(ellipse 75% 42% at 22% -5%, var(--bg-glow), transparent 65%),
    radial-gradient(ellipse 55% 36% at 88% 4%, var(--bg-glow-2), transparent 65%);
  background-attachment: fixed;
  color: var(--ink);
  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  font-size: 15.5px;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
  transition: background-color 0.2s ease, color 0.2s ease;
}
body.modal-open { overflow: hidden; }

h1, h2, h3, h4 {
  font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  color: var(--ink);
  letter-spacing: -0.02em;
  margin: 0;
}

a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.ic { flex-shrink: 0; vertical-align: middle; }

.container {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: 0 24px;
}

/* Sticky Top Navigation */
.nav {
  position: sticky;
  top: 0;
  z-index: 60;
  background: var(--nav-bg);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border);
}
.scroll-progress {
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  background: var(--volt);
  transform-origin: left center;
  transform: scaleX(0);
  pointer-events: none;
  opacity: 0.9;
}
.nav-inner {
  max-width: var(--maxw);
  margin: 0 auto;
  padding: 13px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: "Plus Jakarta Sans", sans-serif;
  font-weight: 700;
  font-size: 15.5px;
  color: var(--ink);
  text-decoration: none !important;
}
.brand-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--volt-solid);
  box-shadow: 0 0 0 4px var(--volt-tint);
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 18px;
  font-size: 14px;
  font-weight: 500;
}
.nav-links a.nav-item {
  position: relative;
  color: var(--body);
  padding: 5px 9px;
  border-radius: 7px;
  transition: color var(--t-fast) var(--ease-out), background-color var(--t-fast) var(--ease-out);
}
.nav-links a.nav-item::after {
  content: "";
  position: absolute;
  left: 9px;
  right: 9px;
  bottom: 1px;
  height: 2px;
  border-radius: 2px;
  background: var(--volt-solid);
  transform: scaleX(0);
  transform-origin: center;
  transition: transform var(--t-med) var(--ease-out);
}
.nav-links a.nav-item:hover,
.nav-links a.nav-item.active {
  color: var(--ink);
  background: var(--surface-2);
  text-decoration: none;
}
.nav-links a.nav-item.active::after {
  transform: scaleX(1);
}
.theme-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 9px;
  border: 1px solid var(--btn-blue-border);
  background: var(--btn-blue-bg);
  color: var(--btn-blue-ink);
  cursor: pointer;
  transition: background-color var(--t-fast) var(--ease-out), color var(--t-fast) var(--ease-out), transform var(--t-fast) var(--ease-out);
}
.theme-toggle:hover {
  background: var(--btn-blue-hover-bg);
  color: var(--btn-blue-hover-ink);
  transform: translateY(-1px);
}
.theme-toggle:active { transform: scale(0.94); }
.theme-toggle svg { transition: transform 240ms var(--ease-out); }
.theme-toggle.is-spinning svg { transform: rotate(180deg); }
.theme-toggle .icon-moon { display: none; }
html[data-theme="light"] .theme-toggle .icon-sun { display: none; }
html[data-theme="light"] .theme-toggle .icon-moon { display: inline-flex; }

.nav-cta {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  background: var(--volt);
  color: var(--volt-ink) !important;
  border: 1px solid var(--volt-border);
  padding: 8px 15px;
  border-radius: 9px;
  font-weight: 700;
  font-size: 13.5px;
  transition: background 0.15s ease, transform 0.15s ease, box-shadow 0.15s ease;
}
.nav-cta:hover {
  background: var(--volt-hover);
  transform: translateY(-1px);
  box-shadow: 0 6px 18px var(--volt-glow);
  text-decoration: none;
}
.mobile-menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 9px;
  border: 1px solid var(--btn-blue-border);
  background: var(--btn-blue-bg);
  color: var(--btn-blue-ink);
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color var(--t-fast) var(--ease-out), border-color var(--t-fast) var(--ease-out);
}
.mobile-menu-btn:hover {
  background: var(--btn-blue-hover-bg);
  border-color: var(--volt-border);
}
.mobile-menu-btn .ic-close { display: none; }
.mobile-menu-btn[aria-expanded="true"] .ic-menu { display: none; }
.mobile-menu-btn[aria-expanded="true"] .ic-close { display: inline-flex; }
.mobile-nav-drawer {
  display: none;
  border-top: 1px solid var(--border);
  background: var(--surface);
  padding: 10px 16px 12px;
}
.mobile-nav-drawer.open {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}
.mobile-nav-drawer a {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 9px 10px;
  border-radius: 8px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 600;
  text-decoration: none;
}
.mobile-nav-drawer a.active,
.mobile-nav-drawer a:hover {
  border-color: var(--volt-border);
  color: var(--volt-text);
  background: var(--volt-tint);
}

/* Hero Section */
.hero {
  padding: 40px 0 36px;
  border-bottom: 1px solid var(--border);
}
.hero-grid {
  display: grid;
  grid-template-columns: 1.52fr 0.78fr;
  gap: 36px;
  align-items: center;
}
.hero-grid > * { min-width: 0; }
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--volt-text);
  background: var(--volt-tint);
  border: 1px solid var(--volt-border);
  box-shadow: 0 0 16px var(--volt-card-glow);
  padding: 5px 12px;
  border-radius: 999px;
  margin-bottom: 14px;
}
.eyebrow .ic { color: var(--volt-ic); }
.hero h1 {
  font-size: clamp(28px, 4vw, 42px);
  line-height: 1.13;
  font-weight: 700;
  margin-bottom: 14px;
}
.hero-summary {
  color: var(--body);
  font-size: 15.6px;
  line-height: 1.65;
  margin: 0 0 20px;
  max-width: 60ch;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 22px;
}
.hero-social-links {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-left: 4px;
}
.social-inline {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 11px;
  border-radius: 8px;
  font-size: 13.8px;
  font-weight: 600;
  color: var(--body);
  transition: color var(--t-fast) var(--ease-out), background-color var(--t-fast) var(--ease-out);
}
.social-inline:hover {
  color: var(--ink);
  background: var(--surface-2);
  text-decoration: none;
}
/* Unmistakably clickable light-blue action buttons */
.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 17px;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  border: 1px solid var(--btn-blue-border);
  background: var(--btn-blue-bg);
  color: var(--btn-blue-ink);
  cursor: pointer;
  transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.16s ease, box-shadow 0.16s ease;
}
.btn:hover {
  background: var(--btn-blue-hover-bg);
  border-color: var(--volt-border);
  color: var(--btn-blue-hover-ink);
  transform: translateY(-1.5px);
  box-shadow: 0 6px 18px var(--volt-card-glow);
  text-decoration: none;
}
.btn:active,
.nav-cta:active,
.filter-btn:active,
.case-link:active {
  transform: scale(0.975);
}
.btn-primary {
  background: var(--volt);
  border-color: var(--volt-border);
  color: var(--volt-ink);
  font-weight: 700;
  box-shadow: 0 4px 16px var(--volt-glow);
}
.btn-primary:hover {
  background: var(--volt-hover);
  border-color: var(--volt-hover);
  color: var(--volt-ink);
  box-shadow: 0 6px 24px var(--volt-glow);
}

.stat-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  padding-top: 22px;
  border-top: 1px solid var(--border);
}
.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 14px 15px;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.18s ease, transform 0.18s ease;
}
.stat-card:hover {
  border-color: var(--volt-border);
  transform: translateY(-2px);
}
.stat-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 5px;
}
.stat-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--accent-tint);
  border: 1px solid var(--accent-border);
  color: var(--accent-ic);
  box-shadow: 0 0 16px var(--accent-glow);
}
.stat-icon.gold {
  background: var(--gold-tint);
  border-color: var(--gold-border);
  color: var(--gold-ic);
  box-shadow: 0 0 16px var(--gold-glow);
}
.stat-val {
  font-family: "Plus Jakarta Sans", sans-serif;
  font-size: 17.5px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  line-height: 1.2;
}
.stat-lbl {
  font-size: 12.5px;
  color: var(--muted);
  line-height: 1.4;
}

/* Portrait Card (Zero Cropping, Clean 2-Line Caption) */
.portrait-frame {
  background: var(--surface);
  border: 1px solid var(--volt-border);
  border-radius: 16px;
  padding: 14px;
  box-shadow: var(--focus-card-shadow);
}
.portrait-frame img {
  width: 100%;
  height: auto;
  border-radius: 11px;
  display: block;
}
.portrait-meta {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  margin-top: 12px;
  text-align: center;
}
.portrait-line {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 12.8px;
  color: var(--body);
  line-height: 1.35;
}
.portrait-line.sub {
  color: var(--muted);
  font-size: 12.4px;
}
.portrait-line .ic { color: var(--volt-text); }

/* Sections */
.section {
  padding: 52px 0;
  border-bottom: 1px solid var(--border);
  scroll-margin-top: 72px;
}
.section:last-of-type { border-bottom: none; }
.section-head {
  margin-bottom: 28px;
}
.section-kicker {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--volt-text);
  margin-bottom: 8px;
}
.section-kicker.gold { color: var(--gold); }
.section-title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}
.sec-icon-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--volt-tint);
  border: 1px solid var(--volt-border);
  color: var(--volt-ic);
  box-shadow: 0 0 18px var(--volt-card-glow);
  flex-shrink: 0;
}
.sec-icon-badge.gold {
  background: var(--gold-tint);
  border-color: var(--gold-border);
  color: var(--gold-ic);
  box-shadow: 0 0 18px var(--gold-glow);
}
.section-head h2 {
  font-size: clamp(23px, 2.9vw, 30px);
  font-weight: 700;
}
.section-head p {
  color: var(--body);
  margin: 0;
  max-width: 68ch;
}

/* Category Filter Bar (auto-shown when a page has 2+ project categories) */
.section-work {
  padding: 32px 0 50px;
}
.section-work .section-head {
  margin-bottom: 14px;
}
.section-work .section-title-row {
  margin-bottom: 0;
}
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}
.filter-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 15px;
  border-radius: 999px;
  font-size: 13.5px;
  font-weight: 600;
  border: 1px solid var(--btn-blue-border);
  background: var(--btn-blue-bg);
  color: var(--btn-blue-ink);
  cursor: pointer;
  transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.16s ease;
}
.filter-btn:hover {
  background: var(--btn-blue-hover-bg);
  border-color: var(--btn-blue-hover-bg);
  color: var(--btn-blue-hover-ink);
  transform: translateY(-1px);
}
.filter-btn.active {
  background: var(--volt);
  border-color: var(--volt-border);
  color: var(--volt-ink);
  font-weight: 700;
  box-shadow: 0 4px 16px var(--volt-glow);
}
.filter-count {
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
  opacity: 0.9;
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--count-bg);
}
.filter-btn.active .filter-count {
  background: rgba(0, 0, 0, 0.22);
  color: #FFFFFF;
  opacity: 1;
}
.project-tile.is-hidden {
  display: none !important;
}

/* Interactive Project Tiles Gallery */
.tiles-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}
.project-tile {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-sm);
  cursor: pointer;
  transition: transform var(--t-med) var(--ease-out), border-color var(--t-med) var(--ease-out), box-shadow var(--t-med) var(--ease-out);
}
.project-tile::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: 0;
  background: radial-gradient(
    420px circle at var(--mx, 50%) var(--my, 0%),
    var(--spotlight-1),
    var(--spotlight-2) 45%,
    transparent 70%
  );
  transition: opacity 280ms var(--ease-out);
}
.project-tile:hover::after { opacity: 1; }
.project-tile:hover,
.project-tile:focus-visible {
  transform: translateY(-3px);
  border-color: var(--volt-border);
  box-shadow: var(--tile-hover-shadow);
  outline: none;
}
.project-tile:active { transform: translateY(-1px) scale(0.992); }
.project-tile.filter-enter {
  animation: tileFilterIn 340ms var(--ease-out) both;
}
@keyframes tileFilterIn {
  from { opacity: 0; transform: translateY(10px) scale(0.985); }
  to { opacity: 1; transform: none; }
}
.tile-thumb {
  position: relative;
  background: var(--media-bg);
  height: 196px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px;
  border-bottom: 1px solid var(--border);
  overflow: hidden;
}
.tile-thumb img {
  width: auto;
  max-width: 100%;
  height: auto;
  max-height: 174px;
  object-fit: contain;
  border-radius: 7px;
  display: block;
  transition: transform 0.25s ease;
}
.project-tile:hover .tile-thumb img {
  transform: scale(1.025);
}
.tile-play-badge {
  position: absolute;
  bottom: 12px;
  right: 12px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 999px;
  background: var(--volt);
  color: var(--volt-ink);
  border: 1px solid var(--volt-border);
  font-size: 11.5px;
  font-weight: 700;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
}
.tile-body {
  padding: 16px 20px 18px;
  display: flex;
  flex-direction: column;
  flex: 1;
}
.tile-cat-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.tile-cat-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--accent-border);
  background: var(--accent-tint);
  color: var(--accent);
  box-shadow: 0 0 12px var(--accent-glow);
}
.tile-cat-badge .ic { color: var(--accent-ic); }
.tile-cat-badge.cat-cv {
  border-color: var(--emerald-border);
  background: var(--emerald-tint);
  color: var(--emerald);
  box-shadow: 0 0 12px var(--emerald-glow);
}
.tile-cat-badge.cat-cv .ic { color: var(--emerald-ic); }
.tile-cat-badge.cat-ml {
  border-color: var(--gold-border);
  background: var(--gold-tint);
  color: var(--gold);
  box-shadow: 0 0 12px var(--gold-glow);
}
.tile-cat-badge.cat-ml .ic { color: var(--gold-ic); }
.tile-tag {
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 6px;
}
.tile-title {
  font-size: 18.5px;
  line-height: 1.28;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 8px;
}
.tile-desc {
  font-size: 14.2px;
  color: var(--body);
  line-height: 1.55;
  margin: 0 0 14px;
}
.tile-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 12px;
}
.tile-tools {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 14px;
}
.tile-tool {
  font-size: 11.8px;
  font-weight: 500;
  color: var(--muted);
  background: var(--surface-2);
  border: 1px solid var(--border);
  padding: 2px 8px;
  border-radius: 6px;
}
.tile-tool-more {
  color: var(--volt-text);
  background: var(--volt-tint);
  border-color: var(--volt-border);
  font-weight: 600;
}
.tile-metric {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 4px 9px;
  font-size: 12px;
  color: var(--body);
}
.tile-metric strong {
  color: var(--accent);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  margin-right: 4px;
}
.tile-footer {
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
}
.tile-cta {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  border: 1px solid var(--btn-blue-border);
  background: var(--btn-blue-bg);
  color: var(--btn-blue-ink);
  transition: background-color var(--t-fast) var(--ease-out), color var(--t-fast) var(--ease-out), border-color var(--t-fast) var(--ease-out);
}
.tile-cta .ic { transition: transform var(--t-med) var(--ease-out); }
.project-tile:hover .tile-cta {
  background: var(--btn-blue-hover-bg);
  border-color: var(--volt-border);
  color: var(--btn-blue-hover-ink);
}
.project-tile:hover .tile-cta .ic { transform: translateX(3px); }

/* Project Detail Modal */
.project-modal {
  display: none;
  position: fixed;
  inset: 0;
  z-index: 200;
  background: var(--modal-backdrop);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 24px 18px;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 220ms var(--ease-out);
}
.project-modal.open {
  display: flex;
  opacity: 1;
}
.project-modal.closing {
  opacity: 0;
  transition: opacity 160ms var(--ease-in);
}
.project-modal-dialog {
  width: 100%;
  max-width: 980px;
  max-height: 90vh;
  background: var(--surface);
  border: 1px solid var(--volt-border);
  border-radius: 18px;
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.62);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transform: translateY(14px) scale(0.98);
  opacity: 0;
  transition: transform 320ms var(--ease-out), opacity 240ms var(--ease-out);
}
.project-modal.open .project-modal-dialog {
  transform: none;
  opacity: 1;
}
.project-modal.closing .project-modal-dialog {
  transform: translateY(8px) scale(0.985);
  opacity: 0;
  transition: transform 160ms var(--ease-in), opacity 140ms var(--ease-in);
}
.project-modal-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 15px 24px;
  background: var(--surface-2);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}
.project-modal-bar-title {
  font-family: "Plus Jakarta Sans", sans-serif;
  font-size: 15px;
  font-weight: 700;
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.modal-close-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 8px;
  border: 1px solid #F87171;
  background: #DC2626;
  color: #FFFFFF;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  flex-shrink: 0;
  transition: background 0.15s ease, border-color 0.15s ease, transform 0.15s ease;
}
.modal-close-btn:hover {
  background: #EF4444;
  border-color: #FCA5A5;
  color: #FFFFFF;
  transform: translateY(-1px);
}
.project-modal-scroll {
  overflow-y: auto;
  padding: 26px 28px 30px;
  -webkit-overflow-scrolling: touch;
}

/* Full Case Study Content (rendered inside Project Detail Modal) */
.case-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 12px;
}
.case-tag {
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--volt-text);
  margin-bottom: 6px;
}
.case-detail h3 {
  font-size: 23px;
  line-height: 1.26;
  font-weight: 700;
}
.case-links {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
/* Bright light-blue clickable link chips */
.case-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  padding: 7px 13px;
  border-radius: 8px;
  border: 1px solid var(--btn-blue-border);
  color: var(--btn-blue-ink);
  background: var(--btn-blue-bg);
  transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease, transform 0.15s ease;
}
.case-link:hover {
  background: var(--btn-blue-hover-bg);
  border-color: var(--btn-blue-hover-bg);
  color: var(--btn-blue-hover-ink);
  transform: translateY(-1px);
  text-decoration: none;
}

.case-oneliner {
  font-size: 15.6px;
  color: var(--ink);
  opacity: 0.94;
  margin: 0 0 18px;
  max-width: 82ch;
}
.metric-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}
.metric-pill {
  background: var(--accent-tint);
  border: 1px solid var(--accent-border);
  border-radius: 9px;
  padding: 8px 13px;
  display: inline-flex;
  align-items: baseline;
  gap: 8px;
}
.metric-pill strong {
  font-family: "Plus Jakarta Sans", sans-serif;
  font-size: 14.5px;
  color: var(--accent);
}
.metric-pill span {
  font-size: 13px;
  color: var(--body);
}
.case-par {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 22px;
  padding: 18px 20px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 11px;
}
.par-col h4 {
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--volt-text);
  margin-bottom: 6px;
}
.par-col p {
  margin: 0;
  font-size: 14px;
  color: var(--body);
  line-height: 1.58;
}

/* Split Editions inside Modal (INVELIO Offline vs Sectors Hackathon) */
.editions-stack {
  display: flex;
  flex-direction: column;
  gap: 18px;
  margin-bottom: 22px;
}
.edition-box {
  background: var(--surface-2);
  border: 1px solid var(--border-strong);
  border-radius: 13px;
  padding: 20px 22px;
}
.edition-box.edition-gold {
  border-color: var(--gold-border);
}
.edition-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 10px;
}
.edition-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--accent-tint);
  color: var(--accent);
  border: 1px solid var(--accent-border);
  margin-bottom: 7px;
}
.edition-box.edition-gold .edition-badge {
  background: var(--gold-tint);
  color: var(--gold);
  border-color: var(--gold-border);
}
.edition-box h4 {
  font-size: 17.5px;
  font-weight: 700;
  color: var(--ink);
}
.edition-desc {
  font-size: 14.3px;
  color: var(--body);
  margin: 0 0 14px;
  line-height: 1.62;
}
.edition-stack {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 16px;
}
.edition-chip {
  font-size: 12px;
  font-weight: 500;
  color: var(--ink);
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 4px 10px;
  border-radius: 7px;
}

/* Zero-Crop Media Gallery & Video */
.media-area { margin-bottom: 18px; }
.media-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: 14px;
  align-items: stretch;
}
.media-grid.two-up { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.media-grid.three-up { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.media-item {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 11px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: border-color 0.18s ease;
}
.media-item:hover { border-color: var(--volt-border); }
.media-item.media-wide { grid-column: 1 / -1; }
.media-stage {
  position: relative;
  flex: 1;
  background: var(--media-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
  min-height: 180px;
}
.media-stage.yt-stage {
  padding: 0;
  display: block;
}
.media-stage img {
  width: auto;
  max-width: 100%;
  height: auto;
  max-height: 420px;
  object-fit: contain;
  display: block;
  border-radius: 6px;
  cursor: zoom-in;
  transition: transform 0.2s ease;
}
.media-item.media-wide .media-stage img { max-height: 520px; }
.media-stage img:hover { transform: scale(1.012); }
.media-stage video {
  width: 100%;
  height: auto;
  max-height: 420px;
  object-fit: contain;
  background: #080B0F;
  border-radius: 6px;
  display: block;
}
.zoom-hint {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: rgba(13, 17, 23, 0.76);
  border: 1px solid rgba(56, 189, 248, 0.4);
  color: #BAE6FD;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.18s ease;
}
.media-item:hover .zoom-hint { opacity: 1; }
.media-cap {
  font-size: 12.5px;
  color: var(--muted);
  padding: 10px 13px;
  border-top: 1px solid var(--border);
  background: var(--surface);
  line-height: 1.45;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

/* Responsive YouTube Embeds */
.yt-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-top: 18px;
}
.yt-grid.yt-single { grid-template-columns: minmax(0, 720px); justify-content: center; }
.yt-grid.yt-three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.case-detail .yt-grid { margin-top: 0; margin-bottom: 18px; }
.yt-card {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 11px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.yt-frame {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  background: #080B0F;
}
.yt-frame iframe {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  border: 0;
}
.yt-cap {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 13px;
  font-size: 12.6px;
  color: var(--body);
  background: var(--surface);
  border-top: 1px solid var(--border);
}
.yt-cap a {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-weight: 600;
  white-space: nowrap;
  padding: 4px 9px;
  border-radius: 6px;
  background: var(--btn-blue-bg);
  border: 1px solid var(--btn-blue-border);
  color: var(--btn-blue-ink);
  font-size: 12px;
}
.yt-cap a:hover {
  background: var(--btn-blue-hover-bg);
  color: var(--btn-blue-hover-ink);
  text-decoration: none;
}

.tool-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.tool-pill {
  font-size: 12.5px;
  color: var(--body);
  background: var(--surface-2);
  border: 1px solid var(--border);
  padding: 4px 11px;
  border-radius: 999px;
}

/* Experience Timeline */
.exp-list {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-left: 24px;
}
.exp-list::before {
  content: "";
  position: absolute;
  left: 7px;
  top: 12px;
  bottom: 12px;
  width: 2px;
  background: var(--border-strong);
}
.exp-card {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 13px;
  padding: 22px 24px;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.18s ease;
}
.exp-card:hover { border-color: var(--volt-border); }
.exp-card::before {
  content: "";
  position: absolute;
  left: -22px;
  top: 26px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--volt-solid);
  border: 2px solid var(--bg);
  box-shadow: 0 0 0 3px var(--volt-tint);
}
.exp-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.exp-title { font-size: 17.5px; font-weight: 700; color: var(--ink); }
.exp-date {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--accent);
  background: var(--accent-tint);
  border: 1px solid var(--accent-border);
  padding: 3px 10px;
  border-radius: 999px;
}
.exp-org { font-size: 14px; color: var(--muted); margin-bottom: 12px; }
.exp-card ul {
  margin: 0;
  padding-left: 18px;
  color: var(--body);
  font-size: 14.6px;
}
.exp-card li { margin-bottom: 6px; }
.exp-card li:last-child { margin-bottom: 0; }

/* Skills Grid */
.skills-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: 16px;
}
.skills-grid.six-up {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}
.dev-tools-bar {
  margin-top: 14px;
  padding: 13px 18px;
  background: var(--surface);
  border: 1px dashed var(--border-strong);
  border-radius: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
}
.dev-tools-label {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
  white-space: nowrap;
}
.dev-tools-bar .tool-pill {
  font-size: 12px;
  color: var(--muted);
  padding: 3px 10px;
}
.awards-grid-4 {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}
.awards-grid-4 > * { min-width: 0; }
.award-card-compact {
  background: var(--surface);
  border: 1px solid var(--gold-border);
  border-radius: 13px;
  padding: 14px 15px 15px;
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  gap: 10px;
  transition: border-color 0.18s ease, transform 0.18s ease;
}
.award-card-compact:hover {
  transform: translateY(-2px);
}
.award-card-compact .info-head-row {
  margin-bottom: 0;
  gap: 9px;
}
.award-card-compact .info-icon {
  width: 30px;
  height: 30px;
  border-radius: 8px;
}
.award-card-compact .info-meta {
  font-size: 11.2px;
  margin-bottom: 3px;
}
.award-card-compact h3 {
  font-size: 14.2px;
  line-height: 1.3;
}
.award-thumb-stage {
  position: relative;
  margin-top: auto;
  background: var(--media-bg);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 158px;
  overflow: hidden;
}
.award-thumb-stage img {
  width: auto;
  max-width: 100%;
  height: auto;
  max-height: 142px;
  object-fit: contain;
  border-radius: 5px;
  cursor: zoom-in;
  display: block;
  transition: transform 0.2s ease;
}
.award-thumb-stage:hover img {
  transform: scale(1.02);
}
.award-thumb-stage:hover .zoom-hint {
  opacity: 1;
}
@media (max-width: 1024px) {
  .skills-grid.six-up { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .awards-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 620px) {
  .skills-grid.six-up { grid-template-columns: 1fr; }
  .awards-grid-4 { grid-template-columns: 1fr; }
}
.skill-box {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 13px;
  padding: 20px 22px;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.18s ease;
}
.skill-box:hover { border-color: var(--volt-border); }
.skill-box-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.skill-ic {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--volt-tint);
  border: 1px solid var(--volt-border);
  color: var(--volt-ic);
  box-shadow: 0 0 16px var(--volt-card-glow);
}
.skill-box h3 { font-size: 15px; font-weight: 700; color: var(--ink); }

/* Publications, Hackathon, Education & Certifications */
.two-col {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr));
  gap: 18px;
}
.two-col > *, .skills-grid > *, .tiles-grid > * { min-width: 0; }
.awards-section-compact {
  padding: 28px 0 36px;
}
.awards-collapse {
  background: var(--surface);
  border: 1px solid var(--gold-border);
  border-radius: 14px;
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}
.awards-collapse > summary {
  list-style: none;
  cursor: pointer;
  padding: 18px 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  transition: background-color var(--t-fast) var(--ease-out);
}
.awards-collapse > summary::-webkit-details-marker { display: none; }
.awards-collapse > summary:hover {
  background: var(--surface-hover);
}
.awards-summary-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.awards-summary-title {
  font-family: "Plus Jakarta Sans", sans-serif;
  font-size: 16px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.3;
}
.awards-summary-sub {
  font-size: 13px;
  color: var(--muted);
  margin-top: 2px;
}
.awards-toggle-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--gold);
  background: var(--gold-tint);
  border: 1px solid var(--gold-border);
  white-space: nowrap;
  flex-shrink: 0;
}
.awards-toggle-pill .ic {
  transition: transform 220ms var(--ease-out);
}
.awards-collapse[open] .awards-toggle-pill .ic {
  transform: rotate(180deg);
}
.awards-collapse-body {
  padding: 0 22px 22px;
  border-top: 1px solid var(--border);
  padding-top: 18px;
}
.info-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 22px 24px;
  box-shadow: var(--shadow-sm);
}
.info-card.highlight-gold { border-color: var(--gold-border); }
.info-head-row {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 10px;
}
.info-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 9px;
  background: var(--volt-tint);
  border: 1px solid var(--volt-border);
  color: var(--volt-ic);
  box-shadow: 0 0 16px var(--volt-card-glow);
  flex-shrink: 0;
  margin-top: 2px;
}
.info-icon.gold {
  background: var(--gold-tint);
  border-color: var(--gold-border);
  color: var(--gold-ic);
  box-shadow: 0 0 16px var(--gold-glow);
}
.info-card h3 { font-size: 16.8px; font-weight: 700; line-height: 1.35; }
.info-meta {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  font-size: 12.5px;
  color: var(--accent);
  font-weight: 600;
  margin-bottom: 5px;
}
.info-meta.gold { color: var(--gold); }
.info-card p { font-size: 14.4px; color: var(--body); margin: 0; line-height: 1.6; }

.sub-heading {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 17px;
  font-weight: 700;
  color: var(--ink);
  margin: 28px 0 14px;
}
.sub-heading .ic { color: var(--emerald); }

.cert-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 12px;
}
.cert-item {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 11px;
  padding: 15px 17px;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  transition: border-color 0.18s ease, transform 0.18s ease;
}
.cert-item:hover {
  border-color: var(--emerald-border);
  transform: translateY(-1px);
}
/* Bright Luminous Emerald Certification Icon Badge */
.cert-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 9px;
  background: var(--emerald-tint);
  border: 1px solid var(--emerald-border);
  color: var(--emerald-ic);
  flex-shrink: 0;
  box-shadow: 0 0 18px var(--emerald-glow);
}
.cert-body { display: flex; flex-direction: column; gap: 3px; }
.cert-item strong { font-size: 14.2px; color: var(--ink); line-height: 1.35; }
.cert-item span { font-size: 12.8px; color: var(--muted); }
.cert-item a {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-weight: 600;
  color: var(--accent);
}

/* Contact Footer */
.contact-box {
  background: var(--surface);
  border: 1px solid var(--volt-border);
  border-radius: 16px;
  padding: 34px;
  box-shadow: var(--focus-card-shadow);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 22px;
}
.contact-box h2 { font-size: 25px; margin-bottom: 6px; }
.contact-box p { margin: 0; color: var(--body); font-size: 15px; }
.footer-note {
  text-align: center;
  color: var(--muted);
  font-size: 12.5px;
  padding: 26px 0 40px;
}

/* Lightbox Modal (sits above Project Detail Modal) */
.lightbox {
  display: none;
  position: fixed;
  inset: 0;
  z-index: 300;
  background: rgba(6, 9, 14, 0.94);
  backdrop-filter: blur(8px);
  align-items: center;
  justify-content: center;
  padding: 24px;
  opacity: 0;
  transition: opacity 200ms var(--ease-out);
}
.lightbox.open {
  display: flex;
  opacity: 1;
}
.lightbox.closing {
  opacity: 0;
  transition: opacity 150ms var(--ease-in);
}
.lightbox-inner {
  max-width: 94vw;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  transform: scale(0.97);
  transition: transform 240ms var(--ease-out);
}
.lightbox.open .lightbox-inner { transform: none; }
.lightbox.closing .lightbox-inner {
  transform: scale(0.97);
  transition: transform 150ms var(--ease-in);
}
.lightbox img {
  max-width: 94vw;
  max-height: 82vh;
  width: auto;
  height: auto;
  object-fit: contain;
  border-radius: 10px;
  background: #0D1117;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
}
.lightbox-cap { color: #E2E8F0; font-size: 13.5px; text-align: center; max-width: 72ch; }
.lightbox-close {
  position: fixed;
  top: 18px;
  right: 22px;
  background: #DC2626;
  border: 1px solid #F87171;
  color: #FFFFFF;
  font-size: 13.5px;
  font-weight: 600;
  padding: 8px 15px;
  border-radius: 8px;
  cursor: pointer;
  transition: background-color var(--t-fast) var(--ease-out), border-color var(--t-fast) var(--ease-out), transform var(--t-fast) var(--ease-out);
}
.lightbox-close:hover { background: #EF4444; border-color: #FCA5A5; color: #FFFFFF; }
.lightbox-close:active { transform: scale(0.96); }

/* Rehearsed Hero Entrance & Purposeful Scroll Reveal */
.hero-anim {
  animation: heroEnter var(--t-slow) var(--ease-out) both;
}
.hero-anim-1 { animation-delay: 40ms; }
.hero-anim-2 { animation-delay: 100ms; }
.hero-anim-3 { animation-delay: 160ms; }
.hero-anim-4 { animation-delay: 220ms; }
.hero-anim-5 { animation-delay: 270ms; }
.hero-anim-portrait { animation-delay: 140ms; }
@keyframes heroEnter {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: none; }
}

.reveal {
  opacity: 1;
  transform: none;
  transition: opacity 480ms var(--ease-out), transform 480ms var(--ease-out);
}
.js-ready .reveal {
  opacity: 0;
  transform: translateY(14px);
}
.js-ready .reveal.in-view {
  opacity: 1;
  transform: none;
}
.exp-card::before {
  transition: transform 380ms var(--ease-out), box-shadow 380ms var(--ease-out);
}
.js-ready .exp-card:not(.in-view)::before {
  transform: scale(0.5);
  box-shadow: 0 0 0 0 var(--volt-tint);
}
.js-ready .exp-card.in-view::before {
  transform: scale(1);
}

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .hero-anim,
  .project-tile.filter-enter {
    animation: none !important;
  }
  .js-ready .reveal,
  .js-ready .exp-card:not(.in-view)::before {
    opacity: 1 !important;
    transform: none !important;
  }
  .project-tile::after { display: none; }
  .project-tile:hover,
  .stat-card:hover,
  .btn:hover,
  .nav-cta:hover,
  .filter-btn:hover,
  .cert-item:hover {
    transform: none !important;
  }
  .project-tile:hover .tile-thumb img,
  .project-tile:hover .tile-cta .ic,
  .theme-toggle.is-spinning svg {
    transform: none !important;
  }
  .project-modal-dialog,
  .lightbox-inner {
    transform: none !important;
  }
}

@media (max-width: 860px) {
  .hero { padding: 24px 0 26px; }
  .hero-grid { grid-template-columns: 1fr; gap: 18px; }
  .eyebrow { margin-bottom: 10px; font-size: 11px; }
  .hero h1 { font-size: clamp(25px, 7.2vw, 32px); margin-bottom: 10px; }
  .hero-summary { font-size: 14.5px; line-height: 1.58; margin-bottom: 16px; }
  .actions { gap: 8px; margin-bottom: 16px; }
  .hero-social-links { margin-left: 0; }
  .stat-row { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; padding-top: 14px; }
  .stat-card { padding: 10px 10px; }
  .stat-head { gap: 6px; margin-bottom: 3px; }
  .stat-icon { width: 22px; height: 22px; border-radius: 6px; }
  .stat-icon svg { width: 12px; height: 12px; }
  .stat-val { font-size: 13.5px; }
  .stat-lbl { font-size: 11px; line-height: 1.3; }
  .portrait-frame {
    max-width: 100%;
    padding: 10px 12px;
    border-radius: 13px;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .portrait-frame img {
    width: 68px;
    height: 68px;
    object-fit: cover;
    object-position: center 22%;
    border-radius: 10px;
    flex-shrink: 0;
  }
  .portrait-meta {
    margin-top: 0;
    align-items: flex-start;
    text-align: left;
    gap: 3px;
  }
  .portrait-line { justify-content: flex-start; font-size: 12.2px; }
  .portrait-line.sub { font-size: 11.6px; }
  .section { padding: 40px 0; }
  .section-head { margin-bottom: 20px; }
  .tiles-grid { grid-template-columns: 1fr; }
  .tile-thumb { height: 190px; }
  .tile-thumb img { max-height: 168px; }
  .case-par { grid-template-columns: 1fr; }
  .yt-grid, .yt-grid.yt-three { grid-template-columns: 1fr; }
  .media-grid.two-up, .media-grid.three-up { grid-template-columns: 1fr; }
  .nav-links .hide-sm { display: none; }
  .mobile-menu-btn { display: inline-flex; }
  .awards-collapse > summary { flex-wrap: wrap; padding: 15px 16px; }
  .awards-collapse-body { padding: 14px 16px 16px; }
  .project-modal { padding: 10px; }
  .project-modal-scroll { padding: 18px; }
  .edition-box { padding: 16px; }
  .contact-box { padding: 22px; }
}
@media (max-width: 520px) {
  .stat-row { grid-template-columns: 1fr; gap: 8px; }
  .stat-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 9px 12px;
  }
  .stat-head { margin-bottom: 0; flex-shrink: 0; }
  .stat-lbl { text-align: right; font-size: 11.5px; }
}
@media (max-width: 440px) {
  .container { padding: 0 16px; }
  .nav-inner { padding: 10px 14px; gap: 8px; }
  .brand { font-size: 13.5px; gap: 7px; min-width: 0; }
  .brand span:last-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .nav-links { gap: 7px; flex-shrink: 0; }
  .nav-cta { padding: 7px 10px; font-size: 12px; }
  .nav-cta span { display: inline; }
  .theme-toggle, .mobile-menu-btn { width: 34px; height: 34px; }
  .exp-list { padding-left: 18px; }
  .exp-card { padding: 16px 16px; }
  .exp-card::before { left: -16px; }
  .info-card { padding: 16px 16px; }
  .skill-box { padding: 16px 16px; }
  .tile-body { padding: 16px 16px 18px; }
  .filter-btn { padding: 7px 11px; font-size: 12.5px; }
}
@media (max-width: 350px) {
  .nav-cta span { display: none; }
  .nav-cta { padding: 7px 9px; }
  .btn { padding: 9px 13px; font-size: 13px; }
}
""".strip()

SITE_JS = """
(function() {
  var reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 1. Theme toggle (defaults to anti-glare light mode, persists user choice, subtle spin feedback)
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem('satria-theme-v2'); } catch (e) {}
  if (saved === 'light' || saved === 'dark') {
    root.setAttribute('data-theme', saved);
  }
  var toggleBtn = document.getElementById('theme-toggle');
  if (toggleBtn) {
    toggleBtn.addEventListener('click', function() {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('satria-theme-v2', next); } catch (e) {}
      if (!reducedMotion) {
        toggleBtn.classList.add('is-spinning');
        setTimeout(function() { toggleBtn.classList.remove('is-spinning'); }, 260);
      }
    });
  }

  // 1b. Mobile navigation drawer toggle
  var mobileMenuBtn = document.getElementById('mobile-menu-toggle');
  var mobileDrawer = document.getElementById('mobile-nav-drawer');
  function closeMobileMenu() {
    if (!mobileMenuBtn || !mobileDrawer) return;
    mobileMenuBtn.setAttribute('aria-expanded', 'false');
    mobileDrawer.classList.remove('open');
  }
  if (mobileMenuBtn && mobileDrawer) {
    mobileMenuBtn.addEventListener('click', function() {
      var isOpen = mobileDrawer.classList.toggle('open');
      mobileMenuBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
    mobileDrawer.querySelectorAll('a[href^="#"]').forEach(function(link) {
      link.addEventListener('click', closeMobileMenu);
    });
    document.addEventListener('click', function(e) {
      if (mobileDrawer.classList.contains('open') && !mobileDrawer.contains(e.target) && !mobileMenuBtn.contains(e.target)) {
        closeMobileMenu();
      }
    });
  }

  // 2. Top Reading Progress Hairline + Active Nav Section Spy (rAF throttled)
  var progBar = document.getElementById('scroll-progress');
  var navItems = Array.prototype.slice.call(document.querySelectorAll('.nav-item[href^="#"], .mobile-nav-drawer a[href^="#"]'));
  var trackedIds = [];
  navItems.forEach(function(a) {
    var href = a.getAttribute('href');
    if (trackedIds.indexOf(href) === -1) trackedIds.push(href);
  });
  var trackedSections = trackedIds.map(function(href) {
    var sec = document.querySelector(href);
    return sec ? { href: href, el: sec } : null;
  }).filter(Boolean);
  var scrollTicking = false;
  function updateScrollState() {
    scrollTicking = false;
    var docH = document.documentElement.scrollHeight - window.innerHeight;
    if (progBar && docH > 0) {
      var pct = Math.min(1, Math.max(0, window.scrollY / docH));
      progBar.style.transform = 'scaleX(' + pct.toFixed(4) + ')';
    }
    if (trackedSections.length) {
      var y = window.scrollY + 130;
      var activeHref = null;
      for (var i = 0; i < trackedSections.length; i++) {
        if (trackedSections[i].el.offsetTop <= y) activeHref = trackedSections[i].href;
      }
      navItems.forEach(function(a) { a.classList.toggle('active', a.getAttribute('href') === activeHref); });
    }
  }
  window.addEventListener('scroll', function() {
    if (!scrollTicking) {
      scrollTicking = true;
      requestAnimationFrame(updateScrollState);
    }
  }, { passive: true });
  updateScrollState();

  // 3. Pointer-tracked subtle specular spotlight on project tiles
  if (!reducedMotion && window.matchMedia && window.matchMedia('(hover: hover)').matches) {
    document.querySelectorAll('.project-tile').forEach(function(tile) {
      tile.addEventListener('pointermove', function(e) {
        var r = tile.getBoundingClientRect();
        tile.style.setProperty('--mx', (e.clientX - r.left).toFixed(1) + 'px');
        tile.style.setProperty('--my', (e.clientY - r.top).toFixed(1) + 'px');
      });
    });
  }

  // 4. Lightbox zoom with smooth enter + exit (works on page & modal images)
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lightbox-img');
  var lbCap = document.getElementById('lightbox-cap');
  var lbTimer = null;
  function bindZoom(scope) {
    if (!lb) return;
    (scope || document).querySelectorAll('[data-zoom]').forEach(function(img) {
      if (img.dataset.zoomBound) return;
      img.dataset.zoomBound = '1';
      img.addEventListener('click', function(e) {
        e.stopPropagation();
        if (lbTimer) { clearTimeout(lbTimer); lbTimer = null; }
        lb.classList.remove('closing');
        lbImg.src = img.getAttribute('src');
        lbImg.alt = img.getAttribute('alt') || '';
        lbCap.textContent = img.getAttribute('data-caption') || '';
        lb.style.display = 'flex';
        void lb.offsetWidth;
        lb.classList.add('open');
      });
    });
  }
  function closeLb() {
    if (!lb || !lb.classList.contains('open')) return;
    if (reducedMotion) {
      lb.classList.remove('open', 'closing');
      lb.style.display = 'none';
      return;
    }
    lb.classList.add('closing');
    lb.classList.remove('open');
    lbTimer = setTimeout(function() {
      lb.classList.remove('closing');
      lb.style.display = 'none';
      lbTimer = null;
    }, 160);
  }
  if (lb) {
    bindZoom(document);
    document.getElementById('lightbox-close').addEventListener('click', closeLb);
    lb.addEventListener('click', function(e) { if (e.target === lb) closeLb(); });
  }

  // 5. Interactive Project Detail Modal with Back-button history sync, focus trap & restoration
  var pModal = document.getElementById('project-modal');
  var pDialog = pModal ? pModal.querySelector('.project-modal-dialog') : null;
  var pBody = document.getElementById('project-modal-body');
  var pTitle = document.getElementById('project-modal-title');
  var pScroll = document.getElementById('project-modal-scroll');
  var closeModalBtn = document.getElementById('project-modal-close');
  var modalTimer = null;
  var lastFocusedEl = null;
  var activeModalCaseId = null;
  var modalPushedHistory = false;
  function openProjectModal(caseId, titleText, syncHash) {
    var tpl = document.getElementById('tpl-' + caseId);
    if (!tpl || !pModal || !pBody) return;
    if (modalTimer) { clearTimeout(modalTimer); modalTimer = null; }
    closeMobileMenu();
    if (!pModal.classList.contains('open')) {
      lastFocusedEl = document.activeElement;
    }
    activeModalCaseId = caseId;
    pModal.classList.remove('closing');
    pBody.innerHTML = '';
    pBody.appendChild(tpl.content.cloneNode(true));
    if (pTitle) pTitle.textContent = titleText || 'Project Details';
    pModal.style.display = 'flex';
    document.body.classList.add('modal-open');
    if (pScroll) pScroll.scrollTop = 0;
    bindZoom(pBody);
    void pModal.offsetWidth;
    pModal.classList.add('open');
    if (closeModalBtn) closeModalBtn.focus({ preventScroll: true });
    if (syncHash !== false && caseId.indexOf('case-') === 0 && window.history && history.pushState) {
      var targetHash = '#project-' + caseId.slice(5);
      if (window.location.hash !== targetHash) {
        history.pushState({ modalCase: caseId }, '', targetHash);
        modalPushedHistory = true;
      }
    } else if (syncHash === false) {
      modalPushedHistory = false;
    }
  }
  function closeProjectModal(fromHistory) {
    if (!pModal || !pBody || !pModal.classList.contains('open')) return;
    if (!fromHistory && modalPushedHistory && window.history) {
      modalPushedHistory = false;
      history.back();
      return;
    }
    modalPushedHistory = false;
    activeModalCaseId = null;
    // Immediately pause any HTML5 video so audio never lingers during close animation
    pBody.querySelectorAll('video').forEach(function(v) { try { v.pause(); } catch (e) {} });
    if (!fromHistory && window.location.hash.indexOf('#project-') === 0 && window.history && history.replaceState) {
      history.replaceState(null, '', window.location.pathname + window.location.search);
    }
    var restoreFocus = function() {
      if (lastFocusedEl && typeof lastFocusedEl.focus === 'function') {
        lastFocusedEl.focus({ preventScroll: true });
      }
      lastFocusedEl = null;
    };
    if (reducedMotion) {
      pModal.classList.remove('open', 'closing');
      pModal.style.display = 'none';
      document.body.classList.remove('modal-open');
      pBody.innerHTML = '';
      restoreFocus();
      return;
    }
    pModal.classList.add('closing');
    pModal.classList.remove('open');
    modalTimer = setTimeout(function() {
      pModal.classList.remove('closing');
      pModal.style.display = 'none';
      document.body.classList.remove('modal-open');
      pBody.innerHTML = '';
      modalTimer = null;
      restoreFocus();
    }, 170);
  }
  function syncModalWithHash() {
    var h = window.location.hash || '';
    if (h.indexOf('#project-') === 0) {
      var slug = h.slice('#project-'.length).replace(/[^a-zA-Z0-9_-]/g, '');
      if (!slug) return;
      var cid = 'case-' + slug;
      if (pModal && pModal.classList.contains('open') && activeModalCaseId === cid) return;
      var tile = document.querySelector('[data-open-modal="' + cid + '"]');
      if (!tile) return;
      var workSec = document.getElementById('work');
      if (workSec) workSec.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth', block: 'start' });
      openProjectModal(cid, tile.getAttribute('data-modal-title') || '', false);
    } else if (pModal && pModal.classList.contains('open')) {
      closeProjectModal(true);
    }
  }
  window.addEventListener('hashchange', syncModalWithHash);
  window.addEventListener('popstate', syncModalWithHash);
  syncModalWithHash();
  document.querySelectorAll('[data-open-modal]').forEach(function(tile) {
    var cid = tile.getAttribute('data-open-modal');
    var ttl = tile.getAttribute('data-modal-title') || '';
    tile.addEventListener('click', function() { openProjectModal(cid, ttl, true); });
    tile.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        openProjectModal(cid, ttl, true);
      }
    });
  });
  if (closeModalBtn) closeModalBtn.addEventListener('click', function() { closeProjectModal(false); });
  if (pModal) {
    pModal.addEventListener('click', function(e) { if (e.target === pModal) closeProjectModal(false); });
  }

  function getFocusable(container) {
    if (!container) return [];
    var sel = 'a[href], button:not([disabled]), iframe, video[controls], summary, [tabindex]:not([tabindex="-1"])';
    return Array.prototype.slice.call(container.querySelectorAll(sel)).filter(function(el) {
      return el.offsetParent !== null;
    });
  }

  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
      if (lb && lb.classList.contains('open')) {
        closeLb();
      } else if (pModal && pModal.classList.contains('open')) {
        closeProjectModal(false);
      } else if (mobileDrawer && mobileDrawer.classList.contains('open')) {
        closeMobileMenu();
        if (mobileMenuBtn) mobileMenuBtn.focus();
      }
    } else if (e.key === 'Tab') {
      if (lb && lb.classList.contains('open')) {
        e.preventDefault();
        var lbClose = document.getElementById('lightbox-close');
        if (lbClose) lbClose.focus();
      } else if (pModal && pModal.classList.contains('open') && pDialog) {
        var focusables = getFocusable(pDialog);
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (e.shiftKey) {
          if (document.activeElement === first || !pDialog.contains(document.activeElement)) {
            e.preventDefault();
            last.focus();
          }
        } else {
          if (document.activeElement === last || !pDialog.contains(document.activeElement)) {
            e.preventDefault();
            first.focus();
          }
        }
      }
    }
  });

  var yrEl = document.getElementById('copyright-year');
  if (yrEl) yrEl.textContent = String(new Date().getFullYear());

  // 6. FLIP-Animated Category Filter Bar for Project Tiles
  var filterBtns = document.querySelectorAll('[data-filter]');
  if (filterBtns.length) {
    var tiles = Array.prototype.slice.call(document.querySelectorAll('.project-tile[data-categories]'));
    filterBtns.forEach(function(btn) {
      btn.addEventListener('click', function() {
        var cat = btn.getAttribute('data-filter');
        filterBtns.forEach(function(b) {
          var isAct = b === btn;
          b.classList.toggle('active', isAct);
          b.setAttribute('aria-pressed', isAct ? 'true' : 'false');
        });

        // FIRST: record rects of currently visible tiles
        var firstRects = new Map();
        if (!reducedMotion) {
          tiles.forEach(function(t) {
            if (!t.classList.contains('is-hidden')) {
              firstRects.set(t, t.getBoundingClientRect());
            }
          });
        }

        // Toggle visibility
        var newlyShown = [];
        tiles.forEach(function(tile) {
          var cats = (tile.getAttribute('data-categories') || '').split(' ');
          var show = (cat === 'all') || (cats.indexOf(cat) !== -1);
          var wasHidden = tile.classList.contains('is-hidden');
          tile.classList.remove('filter-enter');
          tile.style.animationDelay = '';
          tile.classList.toggle('is-hidden', !show);
          if (show) {
            tile.classList.add('in-view');
            if (wasHidden) newlyShown.push(tile);
          }
        });

        if (reducedMotion) return;

        // LAST + INVERT + PLAY for surviving tiles (race-safe per-tile timer)
        tiles.forEach(function(tile) {
          if (tile._flipTimer) { clearTimeout(tile._flipTimer); tile._flipTimer = null; }
          if (tile.classList.contains('is-hidden') || !firstRects.has(tile)) return;
          var first = firstRects.get(tile);
          var last = tile.getBoundingClientRect();
          var dx = first.left - last.left;
          var dy = first.top - last.top;
          if (Math.abs(dx) > 1 || Math.abs(dy) > 1) {
            tile.style.transition = 'none';
            tile.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
            tile.getBoundingClientRect();
            tile.style.transition = 'transform 360ms cubic-bezier(0.16, 1, 0.3, 1)';
            tile.style.transform = '';
            tile._flipTimer = setTimeout(function() {
              tile.style.transition = '';
              tile._flipTimer = null;
            }, 380);
          }
        });

        // Gentle staggered arrival for newly visible tiles (capped stagger)
        newlyShown.forEach(function(tile, idx) {
          tile.style.animationDelay = Math.min(idx * 35, 175) + 'ms';
          tile.classList.add('filter-enter');
        });
      });
    });
  }

  // 7. Purposeful Scroll Reveal with capped sibling stagger
  if ('IntersectionObserver' in window && !reducedMotion) {
    document.body.classList.add('js-ready');
    var obs = new IntersectionObserver(function(entries) {
      var batchIdx = 0;
      entries.forEach(function(en) {
        if (en.isIntersecting) {
          var delay = Math.min(batchIdx * 45, 180);
          batchIdx++;
          en.target.style.transitionDelay = delay + 'ms';
          en.target.classList.add('in-view');
          setTimeout(function(el) { el.style.transitionDelay = ''; }, 560 + delay, en.target);
          obs.unobserve(en.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -30px 0px' });
    document.querySelectorAll('.reveal').forEach(function(el) { obs.observe(el); });
  }
})();
""".strip()


def render_media_gallery(media_list, video_obj, asset_prefix, max_img_h=None, youtube_inline=None):
    blocks = []
    if video_obj and media_exists(video_obj["file"]):
        poster_attr = (
            f' poster="{asset_prefix}media/{html.escape(video_obj["poster"])}"'
            if video_obj.get("poster") and media_exists(video_obj["poster"])
            else ""
        )
        blocks.append(
            '<div class="media-item">'
            '<div class="media-stage">'
            f'<video controls playsinline preload="metadata"{poster_attr}>'
            f'<source src="{asset_prefix}media/{html.escape(video_obj["file"])}" type="video/mp4">'
            '</video>'
            '</div>'
            f'<div class="media-cap"><span>{esc(video_obj.get("caption", "Live demo"))}</span></div>'
            '</div>'
        )

    if youtube_inline:
        vid_id = html.escape(youtube_inline["id"])
        v_title = esc(youtube_inline["title"])
        v_url = html.escape(youtube_inline["url"])
        start_param = f"&start={int(youtube_inline['start'])}" if youtube_inline.get("start") else ""
        blocks.append(
            '<div class="media-item">'
            '  <div class="media-stage yt-stage">'
            '    <div class="yt-frame">'
            f'      <iframe src="https://www.youtube-nocookie.com/embed/{vid_id}?rel=0{start_param}" '
            f'        title="{v_title}" loading="lazy" '
            '        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
            '        allowfullscreen></iframe>'
            '    </div>'
            '  </div>'
            f'  <div class="media-cap"><span>{v_title}</span>'
            f'    <a class="case-link" style="padding:3px 8px;font-size:11.5px;" href="{v_url}" target="_blank" rel="noopener">{icon_svg("youtube", 13)}<span>YouTube</span></a>'
            '  </div>'
            '</div>'
        )

    for m in media_list or []:
        if not media_exists(m["file"]):
            continue
        w, h = media_dims(m["file"])
        ratio = (w / h) if (w and h) else 1.5
        is_wide = bool(m.get("wide")) or ratio >= 2.2
        wide_cls = " media-wide" if is_wide else ""
        dim_attrs = f' width="{w}" height="{h}"' if (w and h) else ""
        style_attr = f' style="max-height:{max_img_h}px;"' if max_img_h and not is_wide else ""
        cap = esc(m.get("caption", ""))
        blocks.append(
            f'<div class="media-item{wide_cls}">'
            '<div class="media-stage">'
            f'<img src="{asset_prefix}media/{html.escape(m["file"])}" alt="{cap}"{dim_attrs}{style_attr} data-zoom="1" data-caption="{cap}" loading="lazy">'
            f'<span class="zoom-hint" aria-hidden="true">{icon_svg("zoom", 14)}</span>'
            '</div>'
            f'<div class="media-cap"><span>{cap}</span></div>'
            '</div>'
        )

    if not blocks:
        return ""

    non_wide_count = sum(1 for b in blocks if "media-wide" not in b)
    grid_cls = "media-grid"
    if non_wide_count in (2, 4):
        grid_cls += " two-up"
    elif non_wide_count == 3:
        grid_cls += " three-up"
    return f'<div class="media-area"><div class="{grid_cls}">{"".join(blocks)}</div></div>'


def render_link_chip(l):
    ic_name = l.get("icon")
    if not ic_name:
        url = l.get("url", "").lower()
        if "github.com" in url:
            ic_name = "github"
        elif "youtu" in url:
            ic_name = "youtube"
        else:
            ic_name = "external"
    return (
        f'<a class="case-link" href="{html.escape(l["url"])}" target="_blank" rel="noopener">'
        f'{icon_svg(ic_name, 14)}<span>{esc(l["label"])}</span></a>'
    )


def render_youtube_grid(yt_list):
    if not yt_list:
        return ""
    yt_cards = []
    for yt in yt_list:
        vid_id = html.escape(yt["id"])
        v_title = esc(yt["title"])
        v_url = html.escape(yt["url"])
        start_param = f"&start={int(yt['start'])}" if yt.get("start") else ""
        yt_cards.append(
            f'<div class="yt-card">'
            f'  <div class="yt-frame">'
            f'    <iframe src="https://www.youtube-nocookie.com/embed/{vid_id}?rel=0{start_param}" '
            f'      title="{v_title}" loading="lazy" '
            f'      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
            f'      allowfullscreen></iframe>'
            f'  </div>'
            f'  <div class="yt-cap">'
            f'    <span>{v_title}</span>'
            f'    <a href="{v_url}" target="_blank" rel="noopener">{icon_svg("youtube", 13)}<span>YouTube</span></a>'
            f'  </div>'
            f'</div>'
        )
    grid_cls = "yt-grid"
    if len(yt_cards) == 1:
        grid_cls += " yt-single"
    elif len(yt_cards) == 3:
        grid_cls += " yt-three"
    return f'<div class="{grid_cls}">{"".join(yt_cards)}</div>'


def render_case_tile_and_template(cid, cases_map, asset_prefix):
    c = cases_map[cid]

    # 1. Build compact clickable Tile Card
    thumb_html = ""
    has_video = bool(c.get("video") or c.get("youtube_videos") or any(ed.get("video") or ed.get("youtube_inline") for ed in c.get("editions", [])))
    if c.get("thumb") and media_exists(c["thumb"]):
        w, h = media_dims(c["thumb"])
        dim_attrs = f' width="{w}" height="{h}"' if (w and h) else ""
        play_badge = f'<span class="tile-play-badge">{icon_svg("play", 11)}<span>Includes Demo</span></span>' if has_video else ""
        thumb_html = (
            f'<div class="tile-thumb">'
            f'  <img src="{asset_prefix}media/{html.escape(c["thumb"])}" alt="{esc(c["title"])}"{dim_attrs} loading="lazy">'
            f'  {play_badge}'
            f'</div>'
        )
    elif c.get("thumb_yt"):
        yt_id = html.escape(c["thumb_yt"])
        thumb_html = (
            f'<div class="tile-thumb">'
            f'  <img src="https://i.ytimg.com/vi/{yt_id}/hqdefault.jpg" alt="{esc(c["title"])}" loading="lazy">'
            f'  <span class="tile-play-badge">{icon_svg("youtube", 12)}<span>Live Video Demos</span></span>'
            f'</div>'
        )

    tile_metrics = "".join(
        f'<span class="tile-metric"><strong>{esc(m["value"])}</strong>{esc(m["label"])}</span>'
        for m in c.get("metrics", [])[:3]
    )
    all_tools = c.get("tools", [])
    shown_tools = c.get("card_tools") or all_tools[:4]
    extra_tool_count = max(0, len(all_tools) - len(shown_tools))
    tile_tool_pills = "".join(f'<span class="tile-tool">{esc(t)}</span>' for t in shown_tools[:4])
    if extra_tool_count > 0:
        tile_tool_pills += f'<span class="tile-tool tile-tool-more">+{extra_tool_count} more</span>'
    tile_tools_html = f'<div class="tile-tools">{tile_tool_pills}</div>' if tile_tool_pills else ""
    tile_desc_text = c.get("card_summary") or c["one_liner"]

    cat_key = c.get("category", "")
    cat_label = c.get("category_label", "")
    cat_badge_html = ""
    if cat_label:
        cat_ic = "cpu" if cat_key == "llm" else ("eye" if cat_key == "cv" else "chart")
        cat_cls = f" cat-{html.escape(cat_key)}" if cat_key in ("llm", "cv", "ml") else ""
        cat_badge_html = f'<div class="tile-cat-row"><span class="tile-cat-badge{cat_cls}">{icon_svg(cat_ic, 12)}<span>{esc(cat_label)}</span></span></div>'

    all_cat_keys = []
    if cat_key:
        all_cat_keys.append(cat_key)
    for ec in c.get("extra_categories", []) or []:
        if ec.get("key") and ec["key"] not in all_cat_keys:
            all_cat_keys.append(ec["key"])
    cat_attr = f' data-categories="{html.escape(" ".join(all_cat_keys))}"' if all_cat_keys else ""

    tile_html = f"""
    <article class="project-tile reveal" role="button" tabindex="0"{cat_attr} data-open-modal="case-{html.escape(cid)}" data-modal-title="{esc(c["title"])}">
      {thumb_html}
      <div class="tile-body">
        {cat_badge_html}
        <div class="tile-tag">{esc(c["tag"])}</div>
        <h3 class="tile-title">{esc(c["title"])}</h3>
        <p class="tile-desc">{esc(tile_desc_text)}</p>
        <div class="tile-metrics">{tile_metrics}</div>
        {tile_tools_html}
        <div class="tile-footer">
          <span class="tile-cta"><span>View case study</span>{icon_svg("arrow_right", 14)}</span>
        </div>
      </div>
    </article>
    """

    # 2. Build full Case Study inside <template> (mounted cleanly on modal open)
    links_html = ""
    if c.get("links"):
        l_parts = [render_link_chip(l) for l in c["links"]]
        links_html = f'<div class="case-links">{"".join(l_parts)}</div>'

    metrics_html = "".join(
        f'<div class="metric-pill"><strong>{esc(m["value"])}</strong><span>{esc(m["label"])}</span></div>'
        for m in c.get("metrics", [])
    )

    editions_html = ""
    if c.get("editions"):
        ed_cards = []
        for idx, ed in enumerate(c["editions"]):
            gold_cls = " edition-gold" if idx == 1 else ""
            repo_btn = ""
            if ed.get("repo_url"):
                repo_btn = render_link_chip({"label": ed.get("repo_label", "GitHub"), "url": ed["repo_url"], "icon": "github"})
            chips = "".join(f'<span class="edition-chip">{esc(s)}</span>' for s in ed.get("stack", []))
            ed_media = render_media_gallery(
                ed.get("media"),
                ed.get("video"),
                asset_prefix,
                max_img_h=380,
                youtube_inline=ed.get("youtube_inline"),
            )
            badge_ic = "trophy" if idx == 1 else "cpu"
            ed_cards.append(
                f'<div class="edition-box{gold_cls}">'
                f'  <div class="edition-head">'
                f'    <div>'
                f'      <div class="edition-badge">{icon_svg(badge_ic, 13)}<span>{esc(ed["badge"])}</span></div>'
                f'      <h4>{esc(ed["title"])}</h4>'
                f'    </div>'
                f'    {repo_btn}'
                f'  </div>'
                f'  <p class="edition-desc">{esc(ed["summary"])}</p>'
                f'  <div class="edition-stack">{chips}</div>'
                f'  {ed_media}'
                f'</div>'
            )
        editions_html = f'<div class="editions-stack">{"".join(ed_cards)}</div>'

    yt_html = render_youtube_grid(c.get("youtube_videos"))
    visual_html = render_media_gallery(c.get("media"), c.get("video"), asset_prefix)
    tools_html = "".join(f'<span class="tool-pill">{esc(t)}</span>' for t in c.get("tools", []))
    approach_lbl = esc(c.get("approach_label", "How I Teach" if cid.startswith("tutor_") else "What I Built"))

    tpl_html = f"""
    <template id="tpl-case-{html.escape(cid)}">
      <div class="case-detail">
        <div class="case-top">
          <div>
            <div class="case-tag">{esc(c["tag"])}</div>
            <h3>{esc(c["title"])}</h3>
          </div>
          {links_html}
        </div>
        <p class="case-oneliner">{esc(c["one_liner"])}</p>
        <div class="metric-strip">{metrics_html}</div>
        <div class="case-par">
          <div class="par-col"><h4>Problem</h4><p>{esc(c["problem"])}</p></div>
          <div class="par-col"><h4>{approach_lbl}</h4><p>{esc(c["approach"])}</p></div>
          <div class="par-col"><h4>Outcome</h4><p>{esc(c["outcome"])}</p></div>
        </div>
        {editions_html}
        {yt_html}
        {visual_html}
        <div class="tool-row">{tools_html}</div>
      </div>
    </template>
    """

    return tile_html, tpl_html


def render_page(page_cfg, pool, cases_doc, asset_prefix):
    cases_map = cases_doc["cases"]
    prof = pool["profile"]
    preset = page_cfg["preset_data"]
    summary_text = page_cfg.get("custom_summary") or pool["summaries"][preset["summary_key"]]

    cv_pdf = page_cfg.get("cv_pdf", "")
    cv_btn_hero = ""
    cv_btn_contact = ""
    if cv_pdf_exists(cv_pdf):
        cv_href = f"{asset_prefix}cv/{html.escape(cv_pdf)}"
        cv_dl_name = html.escape(cv_pdf)
        cv_btn_nav = f'<a class="nav-cta" href="{cv_href}" target="_blank" rel="noopener">{icon_svg("eye", 14)}<span>View CV</span></a>'
        cv_btn_hero = f'<a class="btn btn-primary" href="{cv_href}" download="{cv_dl_name}">{icon_svg("download", 16)}<span>Download CV (PDF)</span></a>'
        cv_btn_contact = f'<a class="btn" href="{cv_href}" download="{cv_dl_name}">{icon_svg("download", 15)}<span>Download CV</span></a>'
    else:
        cv_btn_nav = f'<a class="nav-cta" href="#contact">{icon_svg("mail", 14)}<span>Contact</span></a>'

    stat_cards = []
    for s in page_cfg.get("stats", []):
        ic_name = s.get("icon", "layers")
        gold_cls = " gold" if ic_name in ("award", "trophy") else ""
        stat_cards.append(
            f'<div class="stat-card">'
            f'  <div class="stat-head">'
            f'    <span class="stat-icon{gold_cls}">{icon_svg(ic_name, 15)}</span>'
            f'    <div class="stat-val">{esc(s["value"])}</div>'
            f'  </div>'
            f'  <div class="stat-lbl">{esc(s["label"])}</div>'
            f'</div>'
        )
    stats_html = "".join(stat_cards)

    tile_parts = []
    tpl_parts = []
    cat_order = []
    primary_cats = set()
    cat_labels = {}
    cat_counts = {}
    case_ids_list = page_cfg.get("cases", [])
    for cid in case_ids_list:
        t_html, d_html = render_case_tile_and_template(cid, cases_map, asset_prefix)
        tile_parts.append(t_html)
        tpl_parts.append(d_html)
        ck = cases_map[cid].get("category")
        cl = cases_map[cid].get("category_label")
        if ck and cl:
            primary_cats.add(ck)
            if ck not in cat_counts:
                cat_order.append(ck)
                cat_labels[ck] = cl
                cat_counts[ck] = 0
            cat_counts[ck] += 1
        for ec in cases_map[cid].get("extra_categories", []) or []:
            eck = ec.get("key")
            ecl = ec.get("label")
            if eck and ecl:
                if eck not in cat_counts:
                    cat_order.append(eck)
                    cat_labels[eck] = ecl
                    cat_counts[eck] = 0
                cat_counts[eck] += 1
    preferred_cats = ["llm", "cv", "apple_ai", "ml"]
    cat_order = [k for k in preferred_cats if k in cat_counts] + [k for k in cat_order if k not in preferred_cats]
    tiles_html = "".join(tile_parts)

    other_cases_html = ""
    other_ids_list = page_cfg.get("other_cases", [])
    if other_ids_list:
        other_tiles = []
        for cid in other_ids_list:
            t_html, d_html = render_case_tile_and_template(cid, cases_map, asset_prefix)
            other_tiles.append(t_html)
            tpl_parts.append(d_html)
        other_heading = page_cfg.get("other_work_heading", "Other portfolio projects")
        other_intro = page_cfg.get("other_work_intro", "")
        other_intro_html = f'<p class="other-work-intro" style="color:var(--muted);margin:6px 0 22px;max-width:680px;font-size:15px;">{esc(other_intro)}</p>' if other_intro else ""
        other_cases_html = (
            f'<div style="margin-top:44px;">'
            f'  <h3 class="sub-heading" style="margin-top:0;margin-bottom:4px;">{icon_svg("folder", 18)}<span>{esc(other_heading)}</span></h3>'
            f'  {other_intro_html}'
            f'  <div class="tiles-grid">{"".join(other_tiles)}</div>'
            f'</div>'
        )

    templates_html = "".join(tpl_parts)

    filter_bar_html = ""
    if len(primary_cats) >= 2 and not other_ids_list:
        f_btns = [
            f'<button type="button" class="filter-btn active" data-filter="all" aria-pressed="true">'
            f'<span>All Projects</span><span class="filter-count">{len(case_ids_list)}</span></button>'
        ]
        for ck in cat_order:
            f_btns.append(
                f'<button type="button" class="filter-btn" data-filter="{html.escape(ck)}" aria-pressed="false">'
                f'<span>{esc(cat_labels[ck])}</span><span class="filter-count">{cat_counts[ck]}</span></button>'
            )
        filter_bar_html = f'<div class="filter-bar" role="group" aria-label="Filter projects by category">{"".join(f_btns)}</div>'

    exp_refs = list(preset.get("experiences", []))
    if not exp_refs:
        exp_refs = list(preset.get("primary_experiences", [])) + list(preset.get("additional_experiences", []))

    exp_cards = []
    for ref in exp_refs:
        e = pool["experiences"][ref["id"]]
        bullets = "".join(f"<li>{esc(b)}</li>" for b in e["lenses"][ref["lens"]])
        exp_cards.append(
            f'<div class="exp-card reveal">'
            f'<div class="exp-head"><div class="exp-title">{esc(e["title"])}</div><div class="exp-date">{esc(e["dates"])}</div></div>'
            f'<div class="exp-org">{esc(e["organization"])}</div>'
            f'<ul>{bullets}</ul>'
            f'</div>'
        )

    skills_source = page_cfg.get("web_skills") or preset.get("skill_groups", [])
    skills_grid_cls = "skills-grid six-up" if len(skills_source) == 6 else "skills-grid"
    skill_boxes = []
    for grp in skills_source:
        pills = "".join(f'<span class="tool-pill">{esc(i)}</span>' for i in grp["items"])
        ic_name = skill_icon_for(grp["label"])
        skill_boxes.append(
            f'<div class="skill-box reveal">'
            f'  <div class="skill-box-head"><span class="skill-ic">{icon_svg(ic_name, 16)}</span><h3>{esc(grp["label"])}</h3></div>'
            f'  <div class="tool-row">{pills}</div>'
            f'</div>'
        )
    dev_tools_list = page_cfg.get("dev_tools") or []
    dev_tools_html = ""
    if dev_tools_list:
        dt_pills = "".join(f'<span class="tool-pill">{esc(i)}</span>' for i in dev_tools_list)
        dev_tools_html = (
            f'<div class="dev-tools-bar reveal">'
            f'  <span class="dev-tools-label">{icon_svg("code", 14)}<span>Developer Tools</span></span>'
            f'  <div class="tool-row">{dt_pills}</div>'
            f'</div>'
        )

    # Publications + Best Presenter + Sectors AI Hackathon section
    pubs_section = ""
    pub_cards = []
    pub_media_map = cases_doc.get("publication_media", {})
    if page_cfg.get("show_publications") and preset.get("publications"):
        for pid in preset["publications"]:
            pub = pool["publications"][pid]
            is_best = "best presenter" in pub["header"].lower()
            ic_name = "award" if is_best else "book"
            gold_cls = " gold" if is_best else ""
            card_gold = " highlight-gold" if is_best else ""
            link_html = (
                f' <a class="case-link" style="padding:3px 9px;font-size:12px;" href="{html.escape(pub["link"])}" target="_blank" rel="noopener">'
                f'{esc(pub["link_label"].strip("()"))} {icon_svg("external", 12)}</a>'
                if pub.get("link")
                else ""
            )
            p_gal = render_media_gallery(pub_media_map.get(pid, []), None, asset_prefix, max_img_h=260)
            p_gal_wrap = f'<div style="margin-top:16px;">{p_gal}</div>' if p_gal else ""
            pub_cards.append(
                f'<div class="info-card{card_gold} reveal">'
                f'  <div class="info-head-row">'
                f'    <span class="info-icon{gold_cls}">{icon_svg(ic_name, 18)}</span>'
                f'    <div>'
                f'      <div class="info-meta{gold_cls}">{esc(pub["header"])} &middot; {esc(pub["dates"])}{link_html}</div>'
                f'      <h3>{esc(pub["title"])}</h3>'
                f'    </div>'
                f'  </div>'
                f'  <p>{esc(pub["details"])}</p>'
                f'  {p_gal_wrap}'
                f'</div>'
            )

    hack_html = ""
    if page_cfg.get("show_hackathon") and cases_doc.get("hackathon_card"):
        hc = cases_doc["hackathon_card"]
        h_links = "".join(render_link_chip(l) for l in hc.get("links", []))
        yt_html = render_youtube_grid(hc.get("youtube_videos", []))
        hack_html = (
            f'<div class="info-card highlight-gold reveal" style="margin-top:{20 if pub_cards else 0}px;">'
            f'  <div class="case-top" style="margin-bottom:10px;">'
            f'    <div class="info-head-row" style="margin-bottom:0;">'
            f'      <span class="info-icon gold">{icon_svg("trophy", 18)}</span>'
            f'      <div>'
            f'        <div class="info-meta gold">{esc(hc["badge"])}</div>'
            f'        <h3>{esc(hc["title"])}</h3>'
            f'      </div>'
            f'    </div>'
            f'    <div class="case-links">{h_links}</div>'
            f'  </div>'
            f'  <p>{esc(hc["description"])}</p>'
            f'  {yt_html}'
            f'</div>'
        )

    awards_html = ""
    aw_key = page_cfg.get("awards_key") or ("awards_gallery" if page_cfg.get("show_awards") else None)
    if aw_key and cases_doc.get(aw_key):
        ag = cases_doc[aw_key]
        aw_items = ag.get("items", [])
        use_compact_4 = len(aw_items) == 4
        aw_cards = []
        for item in aw_items:
            if use_compact_4 and media_exists(item["file"]):
                w, h = media_dims(item["file"])
                dim_attrs = f' width="{w}" height="{h}"' if (w and h) else ""
                cap = esc(item["caption"])
                aw_cards.append(
                    f'<div class="award-card-compact reveal">'
                    f'  <div class="info-head-row">'
                    f'    <span class="info-icon gold" style="margin-top:0;">{icon_svg("award", 15)}</span>'
                    f'    <div>'
                    f'      <div class="info-meta gold">{esc(item["meta"])}</div>'
                    f'      <h3>{esc(item["title"])}</h3>'
                    f'    </div>'
                    f'  </div>'
                    f'  <div class="award-thumb-stage">'
                    f'    <img src="{asset_prefix}media/{html.escape(item["file"])}" alt="{cap}"{dim_attrs} data-zoom="1" data-caption="{cap}" loading="lazy">'
                    f'    <span class="zoom-hint" aria-hidden="true">{icon_svg("zoom", 14)}</span>'
                    f'  </div>'
                    f'</div>'
                )
            else:
                img_block = render_media_gallery(
                    [{"file": item["file"], "caption": item["caption"]}],
                    None,
                    asset_prefix,
                    max_img_h=280,
                )
                aw_cards.append(
                    f'<div class="info-card highlight-gold reveal">'
                    f'  <div class="info-head-row">'
                    f'    <span class="info-icon gold">{icon_svg("award", 18)}</span>'
                    f'    <div>'
                    f'      <div class="info-meta gold">{esc(item["meta"])}</div>'
                    f'      <h3>{esc(item["title"])}</h3>'
                    f'    </div>'
                    f'  </div>'
                    f'  <div style="margin-top:12px;">{img_block}</div>'
                    f'</div>'
                )
        aw_grid_cls = "awards-grid-4" if use_compact_4 else "two-col"
        awards_html = f"""
        <section id="awards" class="section">
          <div class="container">
            <div class="section-head">
              <div class="section-kicker gold">{icon_svg("award", 14)}<span>{esc(ag["kicker"])}</span></div>
              <div class="section-title-row">
                <span class="sec-icon-badge gold">{icon_svg("trophy", 19)}</span>
                <h2>{esc(ag["title"])}</h2>
              </div>
              <p>{esc(ag["intro"])}</p>
            </div>
            <div class="{aw_grid_cls}">{"".join(aw_cards)}</div>
          </div>
        </section>
        """

    if pub_cards or hack_html:
        sec_kicker = "Research &amp; Competition" if (pub_cards and hack_html) else ("Research" if pub_cards else "Competition")
        sec_title = (
            "Publications &amp; Hackathon"
            if (pub_cards and hack_html)
            else ("Publications" if pub_cards else "AI Hackathon")
        )
        sec_ic = "award" if pub_cards else "trophy"
        grid_part = f'<div class="two-col">{"".join(pub_cards)}</div>' if pub_cards else ""
        pubs_section = f"""
        <section id="publications" class="section">
          <div class="container">
            <div class="section-head">
              <div class="section-kicker gold">{icon_svg(sec_ic, 14)}<span>{sec_kicker}</span></div>
              <div class="section-title-row">
                <span class="sec-icon-badge gold">{icon_svg(sec_ic, 19)}</span>
                <h2>{sec_title}</h2>
              </div>
            </div>
            {grid_part}
            {hack_html}
          </div>
        </section>
        """

    # Education + Certifications
    edu_cards = []
    for eid in preset.get("education", {}).get("items", []):
        ed = pool["education"][eid]
        edu_cards.append(
            f'<div class="info-card reveal">'
            f'  <div class="info-head-row" style="margin-bottom:4px;">'
            f'    <span class="info-icon">{icon_svg("gradcap", 18)}</span>'
            f'    <div>'
            f'      <div class="info-meta">{esc(ed["dates"])}</div>'
            f'      <h3>{esc(ed["degree"])}</h3>'
            f'    </div>'
            f'  </div>'
            f'  <p style="padding-left:48px;">{esc(ed["institution"])}</p>'
            f'</div>'
        )

    cert_ids = preset.get("certifications") or preset.get("certifications_inline") or []
    certs_html = ""
    if page_cfg.get("show_certifications", True) and cert_ids:
        c_items = []
        for cid in cert_ids:
            c = pool["certifications"][cid]
            c_items.append(
                f'<li class="cert-item reveal">'
                f'  <span class="cert-badge">{icon_svg("award", 18)}</span>'
                f'  <div class="cert-body">'
                f'    <strong>{esc(c["name"])}</strong>'
                f'    <span>{esc(c["issuer"])} &middot; '
                f'      <a href="{html.escape(c["link"])}" target="_blank" rel="noopener">Verify {icon_svg("external", 11)}</a>'
                f'    </span>'
                f'  </div>'
                f'</li>'
            )
        certs_html = (
            f'<h3 class="sub-heading">{icon_svg("check", 18)}<span>Verified Certifications</span></h3>'
            f'<ul class="cert-list">{"".join(c_items)}</ul>'
        )

    email_btn_cls = "btn" if cv_btn_hero else "btn btn-primary"
    pw, ph = media_dims("satria_portrait.jpg")
    p_dims = f' width="{pw}" height="{ph}"' if (pw and ph) else ""
    cur_year = datetime.date.today().year

    work_intro_html = f'<p style="margin-top:6px;">{esc(page_cfg["work_intro"])}</p>' if page_cfg.get("work_intro") else ""

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(prof["name"])} | {esc(page_cfg["role_badge"])}</title>
  <meta name="description" content="{esc(summary_text)}">
  <meta property="og:title" content="{esc(prof["name"])} | {esc(page_cfg["role_badge"])}">
  <meta property="og:description" content="{esc(summary_text)}">
  <meta property="og:image" content="https://sbharahap.my.id/assets/media/og_card.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(prof["name"])} | {esc(page_cfg["role_badge"])}">
  <meta name="twitter:description" content="{esc(summary_text)}">
  <meta name="twitter:image" content="https://sbharahap.my.id/assets/media/og_card.jpg">
  <meta name="theme-color" content="#E4E1DA">
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%239333EA'/%3E%3Cstop offset='1' stop-color='%23EC4899'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='16' fill='url(%23g)'/%3E%3Ctext x='50%25' y='54%25' text-anchor='middle' dominant-baseline='middle' font-family='system-ui,sans-serif' font-weight='700' font-size='34' fill='%23fff'%3ES%3C/text%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700&display=swap" rel="stylesheet">
  <script>try{{var t=localStorage.getItem('satria-theme-v2');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}</script>
  <style>{CSS}</style>
</head>
<body>
  <header class="nav">
    <div class="nav-inner">
      <a class="brand" href="#top"><span class="brand-dot" aria-hidden="true"></span><span>{esc(prof["name"])}</span></a>
      <nav class="nav-links" aria-label="Page sections">
        <a class="nav-item hide-sm" href="#work">Work</a>
        <a class="nav-item hide-sm" href="#experience">Experience</a>
        <a class="nav-item hide-sm" href="#skills">Skills</a>
        <a class="nav-item hide-sm" href="#education">Education</a>
        <button id="theme-toggle" class="theme-toggle" type="button" title="Switch light or dark theme" aria-label="Switch light or dark theme">
          <span class="icon-sun">{icon_svg("sun", 16)}</span>
          <span class="icon-moon">{icon_svg("moon", 16)}</span>
        </button>
        {cv_btn_nav}
        <button id="mobile-menu-toggle" class="mobile-menu-btn" type="button" aria-expanded="false" aria-controls="mobile-nav-drawer" aria-label="Toggle section navigation">
          <span class="ic-menu">{icon_svg("menu", 17)}</span>
          <span class="ic-close">{icon_svg("close", 17)}</span>
        </button>
      </nav>
    </div>
    <nav id="mobile-nav-drawer" class="mobile-nav-drawer" aria-label="Mobile section navigation">
      <a href="#work">Work</a>
      <a href="#experience">Experience</a>
      <a href="#skills">Skills</a>
      <a href="#education">Education</a>
    </nav>
    <div id="scroll-progress" class="scroll-progress" aria-hidden="true"></div>
  </header>

  <main id="top">
    <section class="hero">
      <div class="container">
        <div class="hero-grid">
          <div>
            <div class="eyebrow hero-anim hero-anim-1">{icon_svg("cpu", 13)}<span>{esc(page_cfg["role_badge"])}</span></div>
            <h1 class="hero-anim hero-anim-2">{esc(page_cfg["headline"])}</h1>
            <p class="hero-summary hero-anim hero-anim-3">{esc(summary_text)}</p>
            <div class="actions hero-anim hero-anim-4">
              {cv_btn_hero}
              <a class="{email_btn_cls}" href="mailto:{html.escape(prof["email"])}">{icon_svg("mail", 16)}<span>Email Me</span></a>
              <a class="btn" href="{html.escape(prof["linkedin"])}" target="_blank" rel="noopener">{icon_svg("linkedin", 16)}<span>LinkedIn</span></a>
              <a class="btn" href="{html.escape(prof["github"])}" target="_blank" rel="noopener">{icon_svg("github", 16)}<span>GitHub</span></a>
            </div>
            <div class="stat-row hero-anim hero-anim-5">{stats_html}</div>
          </div>
          <div class="portrait-frame hero-anim hero-anim-portrait">
            <img src="{asset_prefix}media/satria_portrait.jpg" alt="Satria Baladewa Harahap"{p_dims}>
            <div class="portrait-meta">
              <div class="portrait-line">{icon_svg("mappin", 14)}<span>Sidoarjo / Surabaya, Indonesia</span></div>
              <div class="portrait-line sub">{icon_svg("gradcap", 14)}<span>Bachelor of Computer Science, UNESA</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="work" class="section section-work">
      <div class="container">
        <div class="section-head">
          <div class="section-title-row">
            <span class="sec-icon-badge">{icon_svg("layers", 19)}</span>
            <h2>{esc(page_cfg["work_heading"])}</h2>
          </div>
          {work_intro_html}
        </div>
        {filter_bar_html}
        <div class="tiles-grid">{tiles_html}</div>
        {other_cases_html}
        {templates_html}
      </div>
    </section>

    <section id="experience" class="section">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">{icon_svg("briefcase", 14)}<span>Background</span></div>
          <div class="section-title-row">
            <span class="sec-icon-badge">{icon_svg("briefcase", 19)}</span>
            <h2>Work experience</h2>
          </div>
        </div>
        <div class="exp-list">{"".join(exp_cards)}</div>
      </div>
    </section>

    {pubs_section}

    <section id="skills" class="section">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">{icon_svg("code", 14)}<span>Capabilities</span></div>
          <div class="section-title-row">
            <span class="sec-icon-badge">{icon_svg("cpu", 19)}</span>
            <h2>Skills &amp; tools</h2>
          </div>
        </div>
        <div class="{skills_grid_cls}">{"".join(skill_boxes)}</div>
        {dev_tools_html}
      </div>
    </section>

    <section id="education" class="section">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">{icon_svg("gradcap", 14)}<span>Credentials</span></div>
          <div class="section-title-row">
            <span class="sec-icon-badge">{icon_svg("gradcap", 19)}</span>
            <h2>Education &amp; certifications</h2>
          </div>
        </div>
        <div class="two-col">{"".join(edu_cards)}</div>
        {certs_html}
      </div>
    </section>

    {awards_html}

    <section id="contact" class="section">
      <div class="container">
        <div class="contact-box reveal">
          <div>
            <h2>Get in touch</h2>
            <p>Based in Sidoarjo / Surabaya, East Java. Open to full-time, remote, and hybrid roles.</p>
          </div>
          <div class="actions" style="margin-bottom:0;">
            <a class="btn btn-primary" href="mailto:{html.escape(prof["email"])}">{icon_svg("send", 15)}<span>{esc(prof["email"])}</span></a>
            {cv_btn_contact}
            <a class="btn" href="{html.escape(prof["linkedin"])}" target="_blank" rel="noopener">{icon_svg("linkedin", 15)}<span>LinkedIn</span></a>
            <a class="btn" href="{html.escape(prof["github"])}" target="_blank" rel="noopener">{icon_svg("github", 15)}<span>GitHub</span></a>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer-note">
    <div class="container">&copy; <span id="copyright-year">{cur_year}</span> {esc(prof["name"])}</div>
  </footer>

  <!-- Project Detail Modal -->
  <div id="project-modal" class="project-modal" role="dialog" aria-modal="true" aria-labelledby="project-modal-title">
    <div class="project-modal-dialog">
      <div class="project-modal-bar">
        <div id="project-modal-title" class="project-modal-bar-title">Project Details</div>
        <button id="project-modal-close" class="modal-close-btn" type="button">{icon_svg("close", 15)}<span>Close (Esc)</span></button>
      </div>
      <div id="project-modal-scroll" class="project-modal-scroll">
        <div id="project-modal-body"></div>
      </div>
    </div>
  </div>

  <!-- Fullscreen Image Lightbox -->
  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="Image preview">
    <button id="lightbox-close" class="lightbox-close" type="button">Close (Esc)</button>
    <div class="lightbox-inner">
      <img id="lightbox-img" src="" alt="">
      <div id="lightbox-cap" class="lightbox-cap"></div>
    </div>
  </div>

  <script>{SITE_JS}</script>
  <script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
  <script defer src="/_vercel/insights/script.js"></script>
</body>
</html>
"""


def write_route(route, html_content):
    if not route:
        out_path = os.path.join(DIST_DIR, "index.html")
    else:
        out_dir = os.path.join(DIST_DIR, route)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return out_path


def main():
    pool = load_yaml(POOL_PATH)
    cases_doc = load_yaml(CASES_PATH)
    cases_map = cases_doc["cases"]

    if os.path.exists(DIST_DIR):
        shutil.rmtree(DIST_DIR)
    os.makedirs(DIST_DIR, exist_ok=True)

    shutil.copytree(ASSETS_DIR, os.path.join(DIST_DIR, "assets"))

    built = []
    # 1. Build Track Pages
    for tid, tcfg in cases_doc["tracks"].items():
        preset = load_yaml(os.path.join(PRESETS_DIR, f"{tcfg['preset']}.yaml"))
        route = tcfg["route"]
        depth = 0 if not route else len(route.strip("/").split("/"))
        asset_prefix = ("../" * depth) + "assets/"
        page_cfg = dict(tcfg)
        page_cfg["preset_data"] = preset
        html_out = render_page(page_cfg, pool, cases_doc, asset_prefix)
        audit_html(html_out, f"/{route}", pool)
        write_route(route, html_out)
        built.append(f"/{route}" if route else "/")

    # 2. Build optional per-company Tailored Pages (/p/<slug> or /<portfolio_route>)
    if os.path.isdir(APPS_DIR):
        for fn in sorted(os.listdir(APPS_DIR)):
            if not fn.endswith(".yaml") or fn.startswith("_"):
                continue
            ov = load_yaml(os.path.join(APPS_DIR, fn))
            custom_route = ov.get("portfolio_route")
            slug = ov.get("portfolio_slug")
            if not custom_route and not slug:
                continue
            base_preset = load_yaml(os.path.join(PRESETS_DIR, f"{ov['preset']}.yaml"))
            merged = dict(base_preset)
            for k in ("skill_groups", "experiences", "projects", "publications", "certifications"):
                if k in ov:
                    merged[k] = ov[k]
            route = custom_route.strip("/") if custom_route else f"p/{slug}"
            depth = len(route.split("/"))
            asset_prefix = ("../" * depth) + "assets/"
            case_ids = [p["id"] for p in merged.get("projects", []) if p["id"] in cases_map]
            all_ai_case_ids = list(cases_doc["tracks"]["full"].get("cases", []))
            other_case_ids = [cid for cid in all_ai_case_ids if cid not in case_ids and cid in cases_map]
            page_cfg = {
                "route": route,
                "preset_data": merged,
                "role_badge": ov.get("portfolio_role_label", "AI Engineer · Computer Vision & LLM"),
                "headline": "Building on-device computer vision and AI apps for iOS, iPadOS, and macOS.",
                "custom_summary": ov.get("summary"),
                "cv_pdf": ov.get("portfolio_cv_pdf", ""),
                "work_heading": "Selected Apple, vision & media projects",
                "work_intro": "Projects focused on Swift, SwiftUI, AVFoundation, Core AI, Core ML, Apple Vision, and on-device media processing.",
                "other_work_heading": "Other Portfolio Projects",
                "other_work_intro": "Additional AI, RAG, computer vision, and machine learning projects across cloud AWS, local Ollama, and industrial deployments.",
                "other_cases": other_case_ids,
                "stats": [
                    {"value": "2+ Years", "label": "AI/ML experience across full-time & internship roles", "icon": "briefcase"},
                    {"value": "10 AI Projects", "label": "Production deployments, R&D, and native Apple apps", "icon": "layers"},
                    {"value": "Best Final Project", "label": "#1 at Apple Developer Academy @ UC 2024 (1 of 3 in Indonesia)", "icon": "award"},
                ],
                "cases": case_ids,
                "show_publications": True,
                "show_hackathon": True,
                "awards_key": "awards_gallery_math",
                "show_certifications": True,
            }
            html_out = render_page(page_cfg, pool, cases_doc, asset_prefix)
            audit_html(html_out, f"/{route}", pool)
            write_route(route, html_out)
            built.append(f"/{route}")

    print(f"[OK] Built {len(built)} static routes into {DIST_DIR}:")
    for r in built:
        print(f"  - {r}")


if __name__ == "__main__":
    main()
