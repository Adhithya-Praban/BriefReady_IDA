from django.db import models
from django.conf import settings

from projects.models import Project


class AnalysisRun(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="analysis_runs"
    )

    source_text = models.TextField()

    mode = models.CharField(
        max_length=10,
        default="ai"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.project.name} - Analysis {self.pk}"


class Finding(models.Model):

    class Kind(models.TextChoices):

        EXPLICIT = "explicit", "Explicit"
        UNCLEAR = "unclear", "Unclear"
        MISSING = "missing", "Missing"
        EXCLUDED = "excluded", "Excluded"


    class ReviewState(models.TextChoices):

        PENDING = "pending", "Pending review"
        ACCEPTED = "accepted", "Accepted finding"
        REJECTED = "rejected", "Rejected"
        DEFERRED = "deferred", "Deferred"


    run = models.ForeignKey(
        AnalysisRun,
        on_delete=models.CASCADE,
        related_name="findings"
    )

    kind = models.CharField(
        max_length=20,
        choices=Kind.choices
    )

    text = models.TextField()

    quote = models.TextField(blank=True)

    source_start = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    source_end = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    question = models.TextField(blank=True)

    origin = models.CharField(
        max_length=10,
        default="ai"
    )

    review_state = models.CharField(
        max_length=20,
        choices=ReviewState.choices,
        default=ReviewState.PENDING
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.text
