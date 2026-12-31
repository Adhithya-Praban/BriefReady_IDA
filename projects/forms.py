from django import forms
from .models import Project


class ProjectForm(forms.ModelForm):

    original_request = forms.CharField(
        widget=forms.Textarea,
        required=True
    )

    class Meta:
        model = Project

        fields = [
            "name",
            "client_name",
            "currency",
            "original_request",
        ]