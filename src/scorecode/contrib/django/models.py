#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#


from datetime import UTC
from datetime import datetime

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from scorecode import OSSF_SCORECARD_SCORING_TOOL


class PackageScoreMixin(models.Model):
    """Abstract Model for saving OSSF scorecard data."""

    class ScoringTool(models.TextChoices):
        OSSF = OSSF_SCORECARD_SCORING_TOOL
        OTHERS = "others"

    scoring_tool = models.CharField(
        max_length=100,
        choices=ScoringTool.choices,
        blank=True,
        help_text=_(
            "Source of the score or other scoring metrics. "
            "For example: ossf-scorecard for OpenSSF Scorecard data."
        ),
    )

    scoring_tool_version = models.CharField(
        max_length=50,
        blank=True,
        help_text=_(
            "Version of the scoring tool used to score the package. "
            "For example: v5.6.0 for OpenSSF Scorecard."
        ),
    )

    score = models.CharField(
        max_length=50,
        blank=True,
        help_text=_("Score of the package which is scanned"),
    )

    scoring_tool_documentation_url = models.URLField(
        max_length=1024,
        blank=True,
        help_text=_("Documentation URL of the scoring tool used"),
    )

    score_date = models.DateTimeField(
        blank=True,
        null=True,
        editable=False,
        help_text=_("Date when the scoring was calculated on the package"),
    )

    class Meta:
        abstract = True

    @classmethod
    def parse_score_date(cls, date_str, formats=None):
        """
        Parse a date string into a timezone-aware datetime object,
        or return None if parsing fails. Dates are UTC, as in the Scorecard API.
        """
        if not formats:
            formats = ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%SZ"]

        if date_str:
            for fmt in formats:
                try:
                    naive_datetime = datetime.strptime(date_str, fmt)
                    return timezone.make_aware(naive_datetime, UTC)
                except ValueError:
                    continue

        return None


class ScorecardChecksMixin(models.Model):
    """Abstract Model for saving the checks of OSSF scorecard data."""

    check_name = models.CharField(
        max_length=100,
        blank=True,
        help_text=_(
            "Name of a check performed on the package to compute its score. "
            "For example: Code-Review or CII-Best-Practices."
        ),
    )

    check_score = models.CharField(
        max_length=50,
        blank=True,
        help_text=_("Score of the check for the package. For example: 9 for Code-Review."),
    )

    reason = models.CharField(
        max_length=300,
        blank=True,
        help_text=_(
            "Reason for the score of the check. "
            "For example: Found 9/10 approved changesets, score normalized to 9."
        ),
    )

    details = models.JSONField(
        default=list,
        blank=True,
        help_text=_("A list of details/errors regarding the score"),
    )

    class Meta:
        abstract = True
