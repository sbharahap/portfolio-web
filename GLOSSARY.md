# Portfolio Web

A static multi-route web portfolio that presents Satria's verified work in role-specific views for recruiters and hiring managers without mixing unrelated career tracks.

## Language

**Track Page**:
An unlisted static route dedicated to one career track (`/`, `/llm`, `/cv`, `/mt-tech`, `/mt-commercial`, `/general`, `/marketing`) with no navbar links to other tracks.
_Avoid_: Tab, mode, filter view

**Tailored Page**:
A per-application static route (`/p/<company-slug>`) generated from a small YAML override to match a single job description.
_Avoid_: Custom site, landing page

**Case Study**:
A structured visual breakdown of a project or work highlight (`problem`, `approach`, `outcome`, plus optional screenshots or video) defined in `portfolio_cases.yaml`.
_Avoid_: Card, write-up, post

**Media Slot**:
A configured image or video path on a Case Study that renders real media when the file exists and falls back cleanly to a structured diagram/metric layout when media has not been added yet.
_Avoid_: Placeholder, mock image
