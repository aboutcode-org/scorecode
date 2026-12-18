#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import re
from collections import namedtuple
from urllib.parse import urlparse

import requests

from scorecode import OSSF_SCORECARD_API_URL
from scorecode.models import PackageScore

# Timeout in seconds of the requests to the repository hosts and the Scorecard API.
REQUEST_TIMEOUT = 10

RepoData = namedtuple("RepoData", ["platform", "org", "repo"])

# The platforms scored by the OpenSSF Scorecard API. Only these exact hosts, with an
# optional "www." prefix, are scored: a host such as "github.com.example.org" is
# another origin and must not receive the scores of a scored repository.
SCORED_PLATFORMS = {"github.com", "gitlab.com"}

# The URL schemes of a repository, as found in package manifests.
REPOSITORY_URL_SCHEMES = {
    "http",
    "https",
    "git",
    "ssh",
    "git+git",
    "git+http",
    "git+https",
    "git+ssh",
}

# Owner and repository names are inserted as path segments in the requested URLs:
# any other character could change the requested path.
REPOSITORY_NAME_PATTERN = re.compile(r"[A-Za-z0-9_.-]+")


def is_repository_name(name):
    """Return True if ``name`` is an owner or repository name, and not a dot segment."""
    return bool(REPOSITORY_NAME_PATTERN.fullmatch(name)) and name not in (".", "..")


def is_scored_repository(platform, org, repo):
    """Return True if ``platform`` is scored and ``org`` and ``repo`` are valid names."""
    return platform in SCORED_PLATFORMS and is_repository_name(org) and is_repository_name(repo)


def fetch_scorecard(platform, org, repo):
    """
    Return a `PackageScore` with the OpenSSF Scorecard data of a repository.
    For https://github.com/aboutcode-org/scorecode, the platform is "github.com",
    the org is "aboutcode-org" and the repo is "scorecode".
    Raise a `ValueError` for an unsupported repository, and a `requests.HTTPError`
    on an error response.
    """
    if not is_scored_repository(platform, org, repo):
        raise ValueError(f"Unsupported repository: {platform}/{org}/{repo}")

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
    # Browsers read a backslash as a path separator, and `urlparse` as part of the
    # userinfo: "https://example.org\@github.com/org/repo" points to example.org.
    if "\\" in url:
        return None

    try:
        parsed_url = urlparse(url)
    except ValueError:
        return None
    hostname = parsed_url.hostname

    if not hostname or parsed_url.scheme not in REPOSITORY_URL_SCHEMES:
        return None

    path_parts = parsed_url.path.strip("/").split("/")
    if len(path_parts) != 2:
        return None

    platform = hostname.removeprefix("www.")
    org, repo = path_parts
    # Package manifests often reference the clone URL of the repository.
    repo = repo.removesuffix(".git")
    if not is_scored_repository(platform, org, repo):
        return None

    if check_url_existence:
        try:
            response = requests.head(f"https://{platform}/{org}/{repo}", timeout=REQUEST_TIMEOUT)
        except requests.RequestException:
            return None
        if not response.ok:
            return None

    return RepoData(platform=platform, org=org, repo=repo)
