from django.urls import path

from . import views


app_name = "requirements"


urlpatterns = [

    path(
        "<int:project_id>/analysis/",
        views.analysis,
        name="analysis"
    ),

    path(
        "<int:project_id>/analysis/<int:run_id>/",
        views.analysis,
        name="history"
    ),

    path(
        "<int:project_id>/findings/<int:finding_id>/review/",
        views.review,
        name="review"
    ),

]