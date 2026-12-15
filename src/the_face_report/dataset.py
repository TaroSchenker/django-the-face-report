from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any

SHAPE_ORDER: tuple[str, ...] = ("oval", "round", "square", "heart", "diamond", "oblong")
KEY_PATTERN = re.compile(r"^[0-2]{4}$")

DATASET_METADATA: dict[str, Any] = {
    "period_start_utc": "2026-08-01",
    "period_end_utc": "2026-10-31",
    "range_label": "1 August to 31 October 2026",
    "total_analyses": 2048842,
    "total_symmetry_analyses": 2015960,
    "engine_version": "2026-07-22-symmetry-v3-face-shape-v2",
    "extracted_utc": "2026-11-12",
    "license": "CC-BY-4.0",
    "doi": "10.5281/zenodo.24868025",
    "doi_url": "https://doi.org/10.5281/zenodo.24868025",
    "source_url": "https://thefacereport.com/guides/face-shape-statistics",
    "face_shape_csv_url": "https://thefacereport.com/data/face-shape-statistics-2026-08-01-to-2026-10-31-v1.csv",
    "symmetry_csv_url": "https://thefacereport.com/data/symmetry-score-bands-2026-08-01-to-2026-10-31-v1.csv",
    "note": (
        "Shares are of face shape analyses run on The Face Report, not of people: "
        "someone who ran the tool twice is counted twice, and the people who use "
        "the site are not a sample of any population."
    ),
}

FACE_SHAPE_STATS: tuple[dict[str, Any], ...] = (
    {
        "shape": "oval",
        "label": "Oval",
        "analyses": 1003805,
        "share_percent": 49.0,
        "analyses_august": 233629,
        "analyses_september": 351258,
        "analyses_october": 418918,
    },
    {
        "shape": "oblong",
        "label": "Oblong",
        "analyses": 296546,
        "share_percent": 14.5,
        "analyses_august": 70060,
        "analyses_september": 102285,
        "analyses_october": 124201,
    },
    {
        "shape": "square",
        "label": "Square",
        "analyses": 291996,
        "share_percent": 14.3,
        "analyses_august": 70787,
        "analyses_september": 106004,
        "analyses_october": 115205,
    },
    {
        "shape": "round",
        "label": "Round",
        "analyses": 203369,
        "share_percent": 9.9,
        "analyses_august": 49573,
        "analyses_september": 71790,
        "analyses_october": 82006,
    },
    {
        "shape": "heart",
        "label": "Heart",
        "analyses": 142197,
        "share_percent": 6.9,
        "analyses_august": 34207,
        "analyses_september": 48794,
        "analyses_october": 59196,
    },
    {
        "shape": "diamond",
        "label": "Diamond",
        "analyses": 110929,
        "share_percent": 5.4,
        "analyses_august": 27039,
        "analyses_september": 39920,
        "analyses_october": 43970,
    },
)

SYMMETRY_SCORE_BANDS: tuple[dict[str, Any], ...] = (
    {"band": "Below 50", "analyses": 268260, "share_percent": 13.3},
    {"band": "50 to 59", "analyses": 157349, "share_percent": 7.8},
    {"band": "60 to 69", "analyses": 273769, "share_percent": 13.6},
    {"band": "70 to 79", "analyses": 467439, "share_percent": 23.2},
    {"band": "80 to 89", "analyses": 650936, "share_percent": 32.3},
    {"band": "90 to 94", "analyses": 189333, "share_percent": 9.4},
    {"band": "95 to 100", "analyses": 8874, "share_percent": 0.4},
)

_STATS_BY_SHAPE: dict[str, dict[str, Any]] = {row["shape"]: row for row in FACE_SHAPE_STATS}


def _guide_urls(slug: str) -> dict[str, str]:
    return {
        "eyewear": f"https://thefacereport.com/guides/glasses-for-{slug}-face",
        "hairstyles": f"https://thefacereport.com/guides/{slug}-face-hairstyles",
        "beards": "https://thefacereport.com/guides/beard-styles-face-shape",
        "tool": "https://thefacereport.com/tools/face-shape",
    }


@dataclass(frozen=True)
class ShapeGuide:
    shape: str
    label: str
    description: str
    eyewear: dict[str, Any]
    hairstyles: dict[str, Any]
    beards: dict[str, Any]
    share_percent: float
    analyses: int
    guides: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "shape": self.shape,
            "label": self.label,
            "description": self.description,
            "share": {
                "percent": self.share_percent,
                "analyses": self.analyses,
            },
            "guides": dict(self.guides),
            "eyewear": self.eyewear,
            "hairstyles": self.hairstyles,
            "beards": self.beards,
        }


@dataclass(frozen=True)
class ClassificationResult:
    key: str
    answers: dict[str, int]
    primary: ShapeGuide
    secondary: ShapeGuide | None
    matched_slugs: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "answers": dict(self.answers),
            "matched_shapes": list(self.matched_slugs),
            "primary": self.primary.to_dict(),
            "secondary": self.secondary.to_dict() if self.secondary else None,
        }


@lru_cache(maxsize=1)
def _load_raw_data() -> dict[str, Any]:
    data_file = resources.files("the_face_report").joinpath("data/style-finder-data.json")
    return json.loads(data_file.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _shape_map() -> dict[str, ShapeGuide]:
    raw = _load_raw_data()
    styles = raw["styles"]
    result: dict[str, ShapeGuide] = {}
    for slug in raw["shapeOrder"]:
        entry = styles[slug]
        stat = _STATS_BY_SHAPE[slug]
        result[slug] = ShapeGuide(
            shape=slug,
            label=entry["label"],
            description=entry["description"],
            eyewear=entry["eyewear"],
            hairstyles=entry["hairstyles"],
            beards=entry["beards"],
            share_percent=stat["share_percent"],
            analyses=stat["analyses"],
            guides=_guide_urls(slug),
        )
    return result


def all_shapes() -> list[ShapeGuide]:
    """Return all 6 face shape guides in canonical order."""
    shapes = _shape_map()
    return [shapes[slug] for slug in SHAPE_ORDER]


def get_shape(slug: str) -> ShapeGuide | None:
    """Return a ShapeGuide by slug (case-insensitive) or None if not found."""
    if not isinstance(slug, str):
        return None
    clean = slug.strip().lower()
    return _shape_map().get(clean)


def get_questions() -> list[dict[str, Any]]:
    """Return the 4 proportion questions and their 3 indexed options."""
    return list(_load_raw_data()["questions"])


def _validate_option(name: str, value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer 0, 1, or 2")
    try:
        num = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer 0, 1, or 2") from exc
    if num not in (0, 1, 2):
        raise ValueError(f"{name} must be 0, 1, or 2 (got {num})")
    return num


def classify_key(key: str) -> ClassificationResult:
    """Classify a 4-character answer key ('0000'..'2222') using the 81-path table."""
    if not isinstance(key, str) or not KEY_PATTERN.match(key.strip()):
        raise ValueError("key must be a 4-digit string with digits 0, 1, or 2 (e.g. '1110')")
    clean = key.strip()
    return classify_answers(
        face_length=int(clean[0]),
        forehead=int(clean[1]),
        jaw_width=int(clean[2]),
        jawline=int(clean[3]),
    )


def classify_answers(
    face_length: int,
    forehead: int,
    jaw_width: int,
    jawline: int,
) -> ClassificationResult:
    """Classify the 4 proportion answers (each 0, 1, or 2) into primary/secondary shapes."""
    fl = _validate_option("face_length", face_length)
    fh = _validate_option("forehead", forehead)
    jw = _validate_option("jaw_width", jaw_width)
    jl = _validate_option("jawline", jawline)

    key = f"{fl}{fh}{jw}{jl}"
    outcomes = _load_raw_data()["outcomes"]
    matched = tuple(outcomes[key])
    shapes = _shape_map()
    primary = shapes[matched[0]]
    secondary = shapes[matched[1]] if len(matched) > 1 else None

    return ClassificationResult(
        key=key,
        answers={
            "face_length": fl,
            "forehead": fh,
            "jaw_width": jw,
            "jawline": jl,
        },
        primary=primary,
        secondary=secondary,
        matched_slugs=matched,
    )


def get_shape_stats() -> list[dict[str, Any]]:
    """Return the 6 face shape benchmark rows (Aug-Oct 2026, 2,048,842 analyses)."""
    return [dict(row) for row in FACE_SHAPE_STATS]


def get_symmetry_bands() -> list[dict[str, Any]]:
    """Return the 7 symmetry score band rows (Aug-Oct 2026, 2,015,960 analyses)."""
    return [dict(row) for row in SYMMETRY_SCORE_BANDS]


def get_dataset_summary() -> dict[str, Any]:
    """Return complete statistical benchmark payload with CC-BY 4.0 metadata."""
    return {
        **DATASET_METADATA,
        "shapes": get_shape_stats(),
        "symmetry_bands": get_symmetry_bands(),
    }
