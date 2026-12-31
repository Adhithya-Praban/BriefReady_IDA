from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from core.views import home, register
from projects.views import dashboard, create_project


urlpatterns = [

    path("admin/", admin.site.urls),

    path("", home, name="home"),

    path("register/", register, name="register"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="core/form.html",
            extra_context={
                "heading": "Welcome back",
                "button_text": "Login",
            },
        ),
        name="login",
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    path("dashboard/", dashboard, name="dashboard"),

    path("projects/create/", create_project, name="create_project"),

    path("projects/", include("requirements.urls")),

]