from django.db import models
from django.conf import settings


class Project(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects"
    )

    name = models.CharField(max_length=200)
    client_name = models.CharField(max_length=200, blank=True)
    original_request = models.TextField(blank=True)
    currency = models.CharField(max_length=3, default="INR")
    status = models.CharField(max_length=30, default="Draft")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name