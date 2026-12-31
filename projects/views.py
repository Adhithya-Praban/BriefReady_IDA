from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import Project
from .forms import ProjectForm


@login_required
def dashboard(request):

    projects = Project.objects.filter(
        owner=request.user
    ).order_by("-updated_at")

    return render(request, "projects/dashboard.html", {
        "projects": projects,
    })


@login_required
def create_project(request):

    if request.method == "POST":

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)
            project.owner = request.user
            project.save()

            return redirect("dashboard")

    else:
        form = ProjectForm()

    return render(request, "core/form.html", {
        "form": form,
        "heading": "Create a project",
        "button_text": "Create project",
    })