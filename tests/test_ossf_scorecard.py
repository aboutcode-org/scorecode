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

import pytest
import requests

from scorecode import OSSF_SCORECARD_API_URL
from scorecode.ossf_scorecard import REQUEST_TIMEOUT
from scorecode.ossf_scorecard import extract_repo_info
from scorecode.ossf_scorecard import fetch_scorecard
from scorecode.ossf_scorecard import fetch_scorecard_info
from scorecode.ossf_scorecard import is_available

TEST_DATA_DIR = Path(__file__).parent / "data"


def test_fetch_scorecard():
    response_location = TEST_DATA_DIR / "ossf-scorecard-response.json"
    scorecard_data = json.loads(response_location.read_text())

    with mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get:
        mock_get.return_value.json.return_value = scorecard_data
        package_score = fetch_scorecard("github.com", "ossf", "scorecard")

    mock_get.assert_called_once_with(
        f"{OSSF_SCORECARD_API_URL}/projects/github.com/ossf/scorecard",
        timeout=REQUEST_TIMEOUT,
    )
    assert package_score.scoring_tool == "ossf-scorecard"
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
    with mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get:
        is_available()
    mock_get.assert_called_once_with(OSSF_SCORECARD_API_URL, timeout=REQUEST_TIMEOUT)


def test_extract_repo_info_existence_check_drops_userinfo_and_port():
    url = "https://attacker.test@github.com:8443/ossf/scorecard"
    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        extract_repo_info(url, check_url_existence=True)
    mock_head.assert_called_once_with("https://github.com/ossf/scorecard", timeout=REQUEST_TIMEOUT)


def test_extract_repo_info_existence_check_timeout():
    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        extract_repo_info("https://github.com/ossf/scorecard", check_url_existence=True)
    mock_head.assert_called_once_with("https://github.com/ossf/scorecard", timeout=REQUEST_TIMEOUT)


def test_fetch_scorecard_raises_on_error_response():
    with mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get:
        mock_get.return_value.raise_for_status.side_effect = requests.HTTPError("404")
        with pytest.raises(requests.HTTPError):
            fetch_scorecard("github.com", "ossf", "missing")


def test_is_available():
    with mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get:
        assert is_available() is True

        mock_get.return_value.raise_for_status.side_effect = requests.HTTPError("503")
        assert is_available() is False

        mock_get.side_effect = requests.ConnectionError
        assert is_available() is False


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://github.com/ossf/scorecard", ("github.com", "ossf", "scorecard")),
        ("https://gitlab.com/gitlab-org/gitlab/", ("gitlab.com", "gitlab-org", "gitlab")),
        ("https://www.github.com/ossf/scorecard", ("github.com", "ossf", "scorecard")),
        ("git+https://github.com/ossf/scorecard.git", ("github.com", "ossf", "scorecard")),
        ("ssh://git@github.com/ossf/scorecard", ("github.com", "ossf", "scorecard")),
        ("git://gitlab.com/gitlab-org/gitlab", ("gitlab.com", "gitlab-org", "gitlab")),
        ("git+git://github.com/ossf/scorecard", ("github.com", "ossf", "scorecard")),
        ("https://example.org/ossf/scorecard", None),
        ("https://github.com/ossf", None),
        ("not a URL", None),
    ],
)
def test_extract_repo_info(url, expected):
    assert extract_repo_info(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com.attacker.test/ossf/scorecard",
        "https://notgithub.com/ossf/scorecard",
        "https://attacker-github.com/ossf/scorecard",
        "https://gist.github.com/ossf/scorecard",
        "https://gitlab.com.example.org/gitlab-org/gitlab",
        "https://example.org\\@github.com/ossf/scorecard",
        "javascript://github.com/ossf/scorecard?%0Aalert(1)",
        "file://github.com/ossf/scorecard",
        "ftp://github.com/ossf/scorecard",
        "https://[github.com/ossf/scorecard",
        "https://github.com\u2100/ossf/scorecard",
        "https://github.com@attacker.test/ossf/scorecard",
        "https://www.www.github.com/ossf/scorecard",
    ],
)
def test_extract_repo_info_rejects_unsupported_urls(url):
    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        assert extract_repo_info(url, check_url_existence=True) is None
    mock_head.assert_not_called()


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/ossf/scorecard/tree/main",
        "https://gitlab.com/group/subgroup/project",
        "https://github.com/../scorecard",
        "https://github.com/ossf/..",
        "https://github.com/ossf/.git",
        "https://github.com/ossf/...git",
        "https://github.com/ossf/score%2Fcard",
        "https://github.com/ossf/score card",
    ],
)
def test_extract_repo_info_rejects_unsupported_paths(url):
    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        assert extract_repo_info(url, check_url_existence=True) is None
    mock_head.assert_not_called()


def test_extract_repo_info_missing_repository():
    url = "https://github.com/ossf/scorecard"

    with mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head:
        mock_head.return_value.ok = False
        assert extract_repo_info(url, check_url_existence=True) is None

        mock_head.side_effect = requests.ConnectionError
        assert extract_repo_info(url, check_url_existence=True) is None


@pytest.mark.parametrize(
    ("platform", "org", "repo"),
    [
        ("example.org", "ossf", "scorecard"),
        ("github.com", "..", "scorecard"),
        ("github.com", "ossf", ".."),
        ("github.com", "ossf", "score/card"),
        ("github.com", "ossf", "score?card"),
    ],
)
def test_fetch_scorecard_rejects_unsupported_repository(platform, org, repo):
    with (
        mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get,
        pytest.raises(ValueError, match="Unsupported repository"),
    ):
        fetch_scorecard(platform, org, repo)
    mock_get.assert_not_called()


def test_fetch_scorecard_info():
    package = mock.Mock(vcs_url="https://github.com/ossf/scorecard")

    with (
        mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head,
        mock.patch("scorecode.ossf_scorecard.fetch_scorecard") as mock_fetch,
    ):
        mock_head.return_value.ok = True
        assert fetch_scorecard_info(package) == mock_fetch.return_value

    mock_fetch.assert_called_once_with(platform="github.com", org="ossf", repo="scorecard")


def make_response(status_code):
    response = requests.Response()
    response.status_code = status_code
    return response


def test_fetch_scorecard_info_unscored_repository():
    package = mock.Mock(vcs_url="https://github.com/aboutcode-org/scorecode")

    with (
        mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head,
        mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get,
    ):
        mock_head.return_value.ok = True
        mock_get.return_value = make_response(404)
        assert fetch_scorecard_info(package) is None


def test_fetch_scorecard_info_raises_on_error_response():
    package = mock.Mock(vcs_url="https://github.com/ossf/scorecard")

    with (
        mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head,
        mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get,
    ):
        mock_head.return_value.ok = True
        mock_get.return_value = make_response(503)
        with pytest.raises(requests.HTTPError):
            fetch_scorecard_info(package)


@pytest.mark.parametrize(
    "vcs_url",
    [
        "",
        "https://example.org/ossf/scorecard",
        "https://[github.com/ossf/scorecard",
        "https://github.com.attacker.test/ossf/scorecard",
    ],
)
def test_fetch_scorecard_info_unsupported_vcs_url(vcs_url):
    package = mock.Mock(vcs_url=vcs_url)

    with (
        mock.patch("scorecode.ossf_scorecard.requests.head") as mock_head,
        mock.patch("scorecode.ossf_scorecard.requests.get") as mock_get,
    ):
        assert fetch_scorecard_info(package) is None

    mock_head.assert_not_called()
    mock_get.assert_not_called()
