# Changelog

## 1.0.0 (2026-12-15)

- Initial release of `django-the-face-report`.
- Bundled offline 4-question (81-path) face shape classifier and full eyewear, women's/men's hairstyle, and beard style guides for all 6 shapes (`oval`, `round`, `square`, `heart`, `diamond`, `oblong`).
- Added bundled CC-BY 4.0 reference statistics from 2,048,842 face shape analyses and 2,015,960 symmetry score band analyses (Aug–Oct 2026, Zenodo DOI `10.5281/zenodo.24868025`).
- Added Django template tags (`tfr_style_finder`, `tfr_shape_guide`, `tfr_shape_stats`) and plug-in URLconf (`the_face_report.urls`) with HTML and JSON views.
