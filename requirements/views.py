from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required

from django.views.decorators.http import (
    require_POST,
    require_http_methods
)

from django.http import HttpResponseBadRequest
from django.db import transaction
from django.utils import timezone

from projects.models import Project

from .models import AnalysisRun, Finding
from .forms import ManualFindingForm

from .services import (
    analyse_request,
    validate_findings,
    source_hash,
    AnalysisError
)


@login_required
@require_http_methods(["GET", "POST"])
def analysis(request, project_id, run_id=None):

    project = get_object_or_404(
        Project,
        pk=project_id,
        owner=request.user
    )

    source = project.original_request

    runs = project.analysis_runs.order_by("-id")

    if run_id is not None:

        run = get_object_or_404(
            runs,
            pk=run_id
        )

    else:
        run = runs.first()

    error = None
    manual_form = ManualFindingForm()

    if request.method == "POST":

        action = request.POST.get("action")

        if action in ("analyse", "manual"):

            try:

                if request.POST.get("source_hash") != source_hash(source):

                    raise AnalysisError(
                        "The source has changed. "
                        "Review it again before continuing."
                    )

                if not source.strip() or len(source) > 10000:

                    raise AnalysisError(
                        "Enter a valid client request "
                        "of up to 10,000 characters."
                    )

                findings = []

                if action == "analyse":

                    if request.POST.get("consent") != "yes":

                        raise AnalysisError(
                            "Confirm external AI processing first."
                        )

                    findings = analyse_request(source)

                with transaction.atomic():

                    new_run = AnalysisRun.objects.create(
                        project=project,
                        source_text=source,
                        mode="ai" if action == "analyse" else "manual"
                    )

                    Finding.objects.bulk_create([
                        Finding(
                            run=new_run,
                            origin="ai",
                            **item
                        )
                        for item in findings
                    ])

                return redirect(
                    "requirements:history",
                    project_id=project.pk,
                    run_id=new_run.pk
                )

            except AnalysisError as exc:
                error = str(exc)

        elif action == "add":

            if run is None:
                return HttpResponseBadRequest(
                    "Start an analysis first."
                )

            manual_form = ManualFindingForm(
                request.POST
            )

            if manual_form.is_valid():

                try:

                    items = validate_findings(
                        {
                            "findings": [
                                manual_form.cleaned_data
                            ]
                        },
                        run.source_text
                    )

                    Finding.objects.create(
                        run=run,
                        origin="manual",
                        **items[0]
                    )

                    return redirect(
                        "requirements:history",
                        project_id=project.pk,
                        run_id=run.pk
                    )

                except AnalysisError as exc:

                    manual_form.add_error(
                        None,
                        str(exc)
                    )

        else:

            return HttpResponseBadRequest(
                "Unknown action."
            )

    return render(
        request,
        "requirements/analysis.html",
        {
            "project": project,
            "run": run,
            "runs": runs,
            "error": error,
            "manual_form": manual_form,
            "source_hash": source_hash(source)
        }
    )


@login_required
@require_POST
def review(request, project_id, finding_id):

    finding = get_object_or_404(
        Finding,
        pk=finding_id,
        run__project_id=project_id,
        run__project__owner=request.user
    )

    decision = request.POST.get("decision")

    if decision not in (
        "accepted",
        "rejected",
        "deferred"
    ):

        return HttpResponseBadRequest(
            "Invalid review decision."
        )

    finding.review_state = decision
    finding.reviewed_by = request.user
    finding.reviewed_at = timezone.now()

    finding.save()

    return redirect(
        "requirements:history",
        project_id=project_id,
        run_id=finding.run_id
    )
