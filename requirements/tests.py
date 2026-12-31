import json

from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from projects.models import Project

from .models import AnalysisRun, Finding
from .services import (
    validate_findings,
    source_hash,
    AnalysisError
)


class RequirementTests(TestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="owner",
            password="TestPassword123!"
        )

        self.other = User.objects.create_user(
            username="other",
            password="TestPassword456!"
        )

        self.project = Project.objects.create(
            owner=self.user,
            name="Test project",
            original_request="Build a website. No payments."
        )

        self.url = reverse(
            "requirements:analysis",
            args=[self.project.pk]
        )

    def test_valid_quote(self):

        result = validate_findings(
            {
                "findings": [{
                    "kind": "excluded",
                    "text": "Payments",
                    "quote": "No payments",
                    "question": ""
                }]
            },
            self.project.original_request
        )

        self.assertEqual(len(result), 1)


    def test_invented_quote_is_rejected(self):

        with self.assertRaises(AnalysisError):

            validate_findings(
                {
                    "findings": [{
                        "kind": "explicit",
                        "text": "Mobile app",
                        "quote": "Build a mobile app",
                        "question": ""
                    }]
                },
                self.project.original_request
            )


    def test_other_user_cannot_access_project(self):

        self.client.force_login(self.other)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            404
        )


    @patch("requirements.services.call_gemini")
    def test_no_ai_call_without_consent(self, mock_ai):

        self.client.force_login(self.user)

        self.client.post(
            self.url,
            {
                "action": "analyse",
                "source_hash": source_hash(
                    self.project.original_request
                )
            }
        )

        mock_ai.assert_not_called()


    @patch("requirements.services.call_gemini")
    def test_analysis_saves_pending_findings(self, mock_ai):

        mock_ai.return_value = json.dumps({
            "findings": [{
                "kind": "explicit",
                "text": "Website",
                "quote": "Build a website",
                "question": ""
            }]
        })

        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "action": "analyse",
                "consent": "yes",
                "source_hash": source_hash(
                    self.project.original_request
                )
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(AnalysisRun.objects.count(), 1)
        self.assertEqual(Finding.objects.count(), 1)

        self.assertEqual(
            Finding.objects.first().review_state,
            "pending"
        )