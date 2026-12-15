from __future__ import annotations

from django import template

from ..dataset import (
    all_shapes,
    classify_key,
    get_dataset_summary,
    get_questions,
    get_shape,
)

register = template.Library()


@register.inclusion_tag("the_face_report/style_finder.html")
def tfr_style_finder(key: str | None = None, action_url: str = ""):
    """Render the offline 4-question face shape style finder widget."""
    result = None
    error = None
    if key:
        try:
            result = classify_key(str(key))
        except ValueError as exc:
            error = str(exc)
    return {
        "questions": get_questions(),
        "shapes": all_shapes(),
        "result": result,
        "error": error,
        "selected": result.answers if result else {},
        "action_url": action_url,
    }


@register.inclusion_tag("the_face_report/shape_guide.html")
def tfr_shape_guide(shape_slug: str):
    """Render eyewear, hairstyle, and beard style guidance for a given face shape slug."""
    return {"shape": get_shape(str(shape_slug))}


@register.inclusion_tag("the_face_report/shape_stats.html")
def tfr_shape_stats():
    """Render the 2,048,842-analysis Aug-Oct 2026 face shape distribution benchmark."""
    return {"stats": get_dataset_summary()}
