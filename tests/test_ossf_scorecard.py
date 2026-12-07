#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import json
from pathlib import Path
from unittest import mock

from scorecode import OSSF_SCORECARD_API_URL
from scorecode.models import PackageScore
from scorecode.models import ScorecardCheck
from scorecode.ossf_scorecard import REQUEST_TIMEOUT
from scorecode.ossf_scorecard import extract_repo_info
from scorecode.ossf_scorecard import fetch_scorecard
from scorecode.ossf_scorecard import is_available

TEST_DATA_DIR = Path(__file__).parent / "data"


def test_fetch_scorecard():
    response_location = TEST_DATA_DIR / "ossf-scorecard-response.json"
    scorecard_data = json.loads(response_location.read_text())

    with mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get:
        mock_get.return_value.ok = True
        mock_get.return_value.json.return_value = scorecard_data
        package_score = fetch_scorecard("github.com", "ossf", "scorecard")

    mock_get.assert_called_once_with(
        f"{OSSF_SCORECARD_API_URL}/projects/github.com/ossf/scorecard",
        timeout=REQUEST_TIMEOUT,
    )
    assert package_score.scoring_tool == "ossf_scorecard"
    assert package_score.scoring_tool_version == "v5.6.0"
    assert package_score.score == "8.3"
    assert package_score.score_date == "2026-11-13T23:08:45Z"
    assert package_score.scoring_tool_documentation_url == (
        "https://github.com/ossf/scorecard/blob/"
        "61e84743356275f6ffca23b1b2f2cb945e19eb96/docs/checks.md"
    )
    assert len(package_score.checks) == 18
    first_check = package_score.checks[0]
    assert first_check.check_name == "Dangerous-Workflow"
    assert first_check.check_score == "10"
    assert first_check.reason == "no dangerous workflow patterns detected"


def test_is_available_timeout():
    with mock.patch("scorecode.ossf_scorecard.requests.Session") as mock_session:
        is_available()
    mock_session.return_value.get.assert_called_once_with(
        OSSF_SCORECARD_API_URL, timeout=REQUEST_TIMEOUT
    )


def test_extract_repo_info_existence_check_timeout():
    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        extract_repo_info("https://github.com/ossf/scorecard", check_url_existence=True)
    mock_head.assert_called_once_with("https://github.com/ossf/scorecard", timeout=REQUEST_TIMEOUT)


def test_package_score_to_dict():
    check = ScorecardCheck(check_name="Code-Review", check_score="9", reason="Found 9/10")
    package_score = PackageScore(scoring_tool="ossf_scorecard", score="8.3", checks=[check])

    assert package_score.to_dict() == {
        "scoring_tool": "ossf_scorecard",
        "scoring_tool_version": None,
        "score": "8.3",
        "scoring_tool_documentation_url": None,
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
