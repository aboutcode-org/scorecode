#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import pytest

from scorecode.models import PackageScore
from scorecode.models import ScorecardCheck


def test_package_score_to_dict():
    check = ScorecardCheck(check_name="Code-Review", check_score="9", reason="Found 9/10")
    package_score = PackageScore(scoring_tool="ossf-scorecard", score="8.3", checks=[check])

    assert package_score.to_dict() == {
        "scoring_tool": "ossf-scorecard",
        "scoring_tool_version": "",
        "score": "8.3",
        "scoring_tool_documentation_url": "",
        "score_date": None,
        "checks": [
            {
                "check_name": "Code-Review",
                "check_score": "9",
                "reason": "Found 9/10",
                "details": [],
            }
        ],
    }


def test_package_score_from_dict_ignores_unknown_keys():
    package_score = PackageScore.from_dict({"score": "8.3", "unknown": "value"})

    assert package_score == PackageScore(score="8.3")


def test_package_score_from_dict_builds_checks():
    check = ScorecardCheck(check_name="Code-Review", check_score="9", reason="Found 9/10")
    package_score = PackageScore(score="8.3", checks=[check])

    assert PackageScore.from_dict(package_score.to_dict()) == package_score


@pytest.mark.parametrize("model", [PackageScore, ScorecardCheck])
def test_models_have_no_instance_dict(model):
    assert not hasattr(model(), "__dict__")


@pytest.mark.parametrize(
    "scorecard_data",
    [
        {},
        {"score": None, "scorecard": None, "checks": None, "date": None},
        {"checks": []},
        {"checks": [{"documentation": None}]},
    ],
)
def test_package_score_from_data_incomplete_response(scorecard_data):
    package_score = PackageScore.from_data(scorecard_data)

    assert package_score.scoring_tool == "ossf-scorecard"
    assert package_score.scoring_tool_version == ""
    assert package_score.score == ""
    assert package_score.scoring_tool_documentation_url == ""
    assert package_score.score_date is None


def test_scorecard_check_from_data_incomplete_check():
    checks = ScorecardCheck.from_data(
        [
            {},
            {"name": "Fuzzing", "score": 0, "reason": None, "details": None},
            {"name": "Packaging", "score": -1, "reason": "packaging workflow not detected"},
        ]
    )

    assert checks == [
        ScorecardCheck(),
        ScorecardCheck(check_name="Fuzzing", check_score="0"),
        ScorecardCheck(
            check_name="Packaging", check_score="-1", reason="packaging workflow not detected"
        ),
    ]


@pytest.mark.parametrize(
    ("documentation_url", "expected"),
    [
        (
            "https://github.com/ossf/scorecard/blob/main/docs/checks.md#fuzzing",
            "https://github.com/ossf/scorecard/blob/main/docs/checks.md",
        ),
        ("javascript:alert(1)", ""),
        ("http://example.org/checks.md", ""),
    ],
)
def test_package_score_from_data_documentation_url(documentation_url, expected):
    scorecard_data = {"checks": [{"documentation": {"url": documentation_url}}]}
    package_score = PackageScore.from_data(scorecard_data)
    assert package_score.scoring_tool_documentation_url == expected
