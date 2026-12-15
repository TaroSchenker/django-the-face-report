from __future__ import annotations

from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render

from .dataset import (
    all_shapes,
    classify_answers,
    classify_key,
    get_dataset_summary,
    get_questions,
    get_shape,
)


def _wants_json(request: HttpRequest) -> bool:
    if request.GET.get("format", "").strip().lower() == "json":
        return True
    accept = request.headers.get("Accept", "")
    return "application/json" in accept and "text/html" not in accept


def _parse_classification_request(request: HttpRequest):
    key = request.GET.get("key")
    if key is not None and key.strip() != "":
        return classify_key(key)

    required = ("face_length", "forehead", "jaw_width", "jawline")
    if not all(param in request.GET for param in required):
        return None

    return classify_answers(
        face_length=request.GET["face_length"],
        forehead=request.GET["forehead"],
        jaw_width=request.GET["jaw_width"],
        jawline=request.GET["jawline"],
    )


def style_finder_view(request: HttpRequest) -> HttpResponse:
    """HTML widget view for the 4-question offline face shape style finder."""
    result = None
    error = None
    try:
        result = _parse_classification_request(request)
    except ValueError as exc:
        error = str(exc)

    context = {
        "questions": get_questions(),
        "shapes": all_shapes(),
        "result": result,
        "error": error,
        "selected": result.answers if result else {},
    }
    return render(request, "the_face_report/style_finder.html", context)


def shape_list_view(request: HttpRequest) -> HttpResponse:
    """List all 6 face shapes as HTML or JSON."""
    shapes = all_shapes()
    if _wants_json(request):
        return JsonResponse(
            {
                "count": len(shapes),
                "shapes": [shape.to_dict() for shape in shapes],
            }
        )
    return render(request, "the_face_report/shape_list.html", {"shapes": shapes})


def shape_detail_view(request: HttpRequest, slug: str) -> HttpResponse:
    """Single face shape guide view (HTML or JSON); returns 404 on unknown slug."""
    shape = get_shape(slug)
    if shape is None or shape.shape != slug.strip().lower():
        if _wants_json(request):
            return JsonResponse(
                {
                    "error": "shape_not_found",
                    "valid_shapes": [s.shape for s in all_shapes()],
                },
                status=404,
            )
        raise Http404("Face shape not found")

    if _wants_json(request):
        return JsonResponse(shape.to_dict())
    return render(request, "the_face_report/shape_guide.html", {"shape": shape})


def classify_view(request: HttpRequest) -> HttpResponse:
    """Deterministic 81-path face shape classifier JSON endpoint."""
    try:
        result = _parse_classification_request(request)
    except ValueError as exc:
        return JsonResponse({"error": "invalid_answers", "detail": str(exc)}, status=400)

    if result is None:
        return JsonResponse(
            {
                "error": "missing_answers",
                "detail": "Provide either ?key=0000..2222 or all 4 parameters: face_length, forehead, jaw_width, jawline (each 0, 1, or 2).",
            },
            status=400,
        )

    return JsonResponse(result.to_dict())


def stats_view(request: HttpRequest) -> HttpResponse:
    """2.05M-analysis Aug-Oct 2026 distribution and symmetry score bands (HTML or JSON)."""
    summary = get_dataset_summary()
    if _wants_json(request):
        return JsonResponse(summary)
    return render(request, "the_face_report/shape_stats.html", {"stats": summary})
