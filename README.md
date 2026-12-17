# ProArc

A modern, multi-page static website for Proarc — architecture, engineering and project management consultants in Ajman, UAE.

## Pages

| Page | File |
|---|---|
| Home | `index.html` |
| Work (filterable, searchable) | `projects.html` |
| Project details (44 pages) | `projects/<slug>.html` |
| Services | `services.html` |
| About | `about.html` |
| Contact | `contact.html` |

## Structure

```
css/styles.css         shared styles
js/main.js             header, mobile menu, reveal animations, lightbox
js/projects-data.js    project catalogue (generated)
data/projects.json     source of truth for all projects
build.py               generates projects/*.html and js/projects-data.js
images/                logo, client logos, project photography
```

## Run locally

```bash
python3 -m http.server 8081
# open http://localhost:8081
```

## Editing projects

Edit `data/projects.json`, then regenerate the detail pages:

```bash
python3 build.py
```

The project pages reuse the header and footer from `index.html`, so change them there and rebuild.

## To do

- Connect the contact form to a backend (Formspree, email service or server) — see `TODO` in `contact.html`.
- Photography, logos and copy belong to Proarc; confirm approval before publishing.
