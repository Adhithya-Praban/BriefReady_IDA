from django import forms

from .models import Finding


class ManualFindingForm(forms.Form):

    kind = forms.ChoiceField(
        choices=Finding.Kind.choices
    )

    text = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={"rows": 3})
    )

    quote = forms.CharField(
        required=False,
        strip=False,
        max_length=10000,
        widget=forms.Textarea(attrs={"rows": 2})
    )

    question = forms.CharField(
        required=False,
        max_length=1000
    )