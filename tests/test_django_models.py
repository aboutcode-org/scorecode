#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

from datetime import UTC
from datetime import datetime

from django.utils import timezone

import pytest

from scorecode.contrib.django.models import PackageScoreMixin
from scorecode.contrib.django.models import ScorecardChecksMixin
from scorecode.models import PackageScore


@pytest.mark.parametrize(
    ("date_string", "expected"),
    [
        ("2025-07-24T18:50:16Z", datetime(2025, 7, 24, 18, 50, 16, tzinfo=UTC)),
        ("2025-07-24", datetime(2025, 7, 24, tzinfo=UTC)),
        ("24/07/2025", None),
        ("", None),
        (None, None),
    ],
)
def test_parse_score_date(date_string, expected):
    assert PackageScoreMixin.parse_score_date(date_string) == expected


def test_parse_score_date_ignores_current_timezone():
    with timezone.override("Europe/Paris"):
        parsed_date = PackageScoreMixin.parse_score_date("2025-07-24T18:50:16Z")
    assert parsed_date == datetime(2025, 7, 24, 18, 50, 16, tzinfo=UTC)


def test_parse_score_date_custom_formats():
    parsed_date = PackageScoreMixin.parse_score_date("24/07/2025", formats=["%d/%m/%Y"])
    assert parsed_date == datetime(2025, 7, 24, tzinfo=UTC)


@pytest.mark.parametrize("mixin", [PackageScoreMixin, ScorecardChecksMixin])
def test_mixins_are_abstract(mixin):
    assert mixin._meta.abstract is True


def test_package_score_scoring_tool_is_a_mixin_choice():
    scoring_tool = PackageScore.from_data({}).scoring_tool
    assert scoring_tool == PackageScoreMixin.ScoringTool.OSSF
