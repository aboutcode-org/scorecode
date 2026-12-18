#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

from collections import namedtuple
from urllib.parse import urlparse

import requests

from scorecode import OSSF_SCORECARD_API_URL
from scorecode.models import PackageScore

# Timeout in seconds of the requests to the repository hosts and the Scorecard API.
REQUEST_TIMEOUT = 10

RepoData = namedtuple("RepoData", ["platform", "org", "repo"])


def fetch_scorecard(platform, org, repo):
    """
    Return a `PackageScore` with the OpenSSF Scorecard data of a repository.
    For https://github.com/aboutcode-org/scorecode, the platform is "github.com",
    the org is "aboutcode-org" and the repo is "scorecode".
    Raise a `requests.HTTPError` on an error response.
    """
    url = f"{OSSF_SCORECARD_API_URL}/projects/{platform}/{org}/{repo}"
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return PackageScore.from_data(response.json())


def is_available():
    """Return True if the Scorecard API is available."""
    try:
        response = requests.get(OSSF_SCORECARD_API_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException:
        return False

    return True


def fetch_scorecard_info(package):
    """
    Return a `PackageScore` for the repository of the ``package`` `vcs_url`,
    or None when that URL is not a supported repository or has no Scorecard data.
    """
    url = package.vcs_url
    if url:
        repo_data = extract_repo_info(url, check_url_existence=True)
        if repo_data:
            try:
                return fetch_scorecard(
                    platform=repo_data.platform, org=repo_data.org, repo=repo_data.repo
                )
            except requests.HTTPError as error:
                # The Scorecard API only scores a subset of the repositories.
                if error.response.status_code != requests.codes.not_found:
                    raise


def extract_repo_info(url, check_url_existence=False):
    """Extract platform, org, and repo from a given GitHub or GitLab URL."""
    parsed_url = urlparse(url)
    hostname = parsed_url.hostname

    if not hostname:
        return None

    if "github.com" in hostname:
        platform = "github.com"
    elif "gitlab.com" in hostname:
        platform = "gitlab.com"
    else:
        return None

    path_parts = parsed_url.path.strip("/").split("/")

    if len(path_parts) < 2:
        return None

    org, repo = path_parts

    repo_url = f"https://{hostname}/{org}/{repo}"

    if check_url_existence:
        try:
            response = requests.head(repo_url, timeout=REQUEST_TIMEOUT)
            if not response.ok:
                return None
        except requests.RequestException:
            return None

    return RepoData(platform=platform, org=org, repo=repo)
