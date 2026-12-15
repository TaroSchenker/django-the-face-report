from django.urls import path

from . import views

app_name = "the_face_report"

urlpatterns = [
    path("", views.style_finder_view, name="style-finder"),
    path("shapes/", views.shape_list_view, name="shape-list"),
    path("shapes/<slug:slug>/", views.shape_detail_view, name="shape-detail"),
    path("classify/", views.classify_view, name="classify"),
    path("stats/", views.stats_view, name="stats"),
]
