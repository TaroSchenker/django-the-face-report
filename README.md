# django-the-face-report

Reusable Django 4.2 / 5.x application bundling [The Face Report](https://thefacereport.com/)'s offline 4-question (81-path) face shape style finder, eyewear/haircut/beard style guides for all 6 face shapes (`oval`, `round`, `square`, `heart`, `diamond`, `oblong`), template tags, plug-in views and JSON endpoints, and the CC-BY 4.0 2.05M-analysis reference dataset.

Zero external dependencies beyond Django. Works 100% offline with bundled first-party data and zero database migrations required.

- **Homepage:** [thefacereport.com](https://thefacereport.com/)
- **Developer Docs:** [thefacereport.com/developers](https://thefacereport.com/developers)
- **Statistics Benchmark:** [thefacereport.com/guides/face-shape-statistics](https://thefacereport.com/guides/face-shape-statistics) (DOI [`10.5281/zenodo.24868025`](https://doi.org/10.5281/zenodo.24868025))
- **License:** MIT (code); CC-BY 4.0 (bundled statistical dataset)

## Installation

```bash
pip install django-the-face-report
```

Add `the_face_report` to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "the_face_report",
]
```

Optionally mount the built-in views and JSON endpoints in your project `urls.py`:

```python
from django.urls import include, path

urlpatterns = [
    path("face-shape/", include("the_face_report.urls")),
]
```

## Template tags

```html
{% load the_face_report %}

{# Interactive server-rendered 4-question proportion style finder widget #}
{% tfr_style_finder %}

{# Eyewear, hairstyle, and beard style guide for a specific face shape #}
{% tfr_shape_guide "oval" %}

{# 2,048,842-analysis Aug-Oct 2026 face shape distribution benchmark #}
{% tfr_shape_stats %}
```

## Views & JSON endpoints

When mounted at `/face-shape/`:

- `GET /face-shape/` — Server-rendered HTML style finder widget (accepts optional `?face_length=1&forehead=1&jaw_width=1&jawline=0` or `?key=1110` to display immediate matched guidance).
- `GET /face-shape/shapes/` — All 6 face shapes overview (`?format=json` or `Accept: application/json` returns structured JSON).
- `GET /face-shape/shapes/<slug>/` — Single face shape detail view (`oval`, `round`, `square`, `heart`, `diamond`, `oblong`); returns HTTP 404 for unknown slugs (`?format=json` for JSON).
- `GET /face-shape/classify/` — Deterministic 81-path JSON classifier (`?face_length=1&forehead=1&jaw_width=1&jawline=0` or `?key=1110`; returns HTTP 400 on invalid parameters).
- `GET /face-shape/stats/` — 2,048,842-analysis face shape distribution and 2,015,960-analysis symmetry score bands (`?format=json` for JSON).

## Python API

```python
from the_face_report import (
    all_shapes,
    classify_answers,
    get_dataset_summary,
    get_shape,
)

result = classify_answers(face_length=1, forehead=1, jaw_width=1, jawline=0)
print(result.primary.label)           # "Oval"
print(result.primary.eyewear["best"]) # ["Rectangular", "Aviator", "Cat-eye", "Round"]

oval = get_shape("oval")
print(oval.guides["eyewear"])         # "https://thefacereport.com/guides/glasses-for-oval-face"

stats = get_dataset_summary()
print(stats["total_analyses"])        # 2048842
```

## Scope & factual note

Style recommendations are cosmetic proportion guidelines for eyewear, haircuts, and beard styling—not clinical, medical, or biometric assessments. Statistical shares reflect analyses run on The Face Report from 1 August to 31 October 2026 (repeat runs are counted separately; site visitors are not a general demographic sample).
