#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import field
from dataclasses import fields

from scorecode import OSSF_SCORECARD_SCORING_TOOL
from scorecode.utils import remove_fragment


def to_string(value):
    """Return ``value`` as a string, or an empty string when it is None."""
    if value is None:
        return ""
    return str(value)


def get_documentation_url(checks_data):
    """
    Return the documentation URL of the first check, without its fragment.
    Only HTTPS URLs are returned, as consumers may render this URL as a link.
    """
    if not checks_data:
        return ""
    documentation = checks_data[0].get("documentation") or {}
    url = remove_fragment(documentation.get("url"))
    if not url.startswith("https://"):
        return ""
    return url


class ModelMixin:
    # Without it, the instances of the slots dataclasses still get a `__dict__`.
    __slots__ = ()

    def to_dict(self):
        """Return a mapping of primitive Python types."""
        return asdict(self)

    @classmethod
    def from_dict(cls, mapping):
        """
        Return an object built from ``kwargs`` mapping. Always ignore unknown
        attributes provided in ``kwargs`` that do not exist as declared attributes
        in the ``cls`` class.
        """
        known_attr = {model_field.name for model_field in fields(cls)}
        kwargs = {k: v for k, v in mapping.items() if k in known_attr}
        return cls(**kwargs)


@dataclass(slots=True)
class ScorecardCheck(ModelMixin):
    # For example: Code-Review or CII-Best-Practices
    check_name: str = ""
    check_score: str = ""
    # For example: Found 9/10 approved changesets
    reason: str = ""
    details: list[str] = field(default_factory=list)

    @classmethod
    def from_data(cls, check_data):
        """Return a list of check objects for a package."""
        return [
            cls(
                check_name=check.get("name") or "",
                check_score=to_string(check.get("score")),
                reason=check.get("reason") or "",
                details=check.get("details") or [],
            )
            for check in check_data
        ]


@dataclass(slots=True)
class PackageScore(ModelMixin):
    """Class for storing scorecard data related to packages."""

    scoring_tool: str = ""
    scoring_tool_version: str = ""
    score: str = ""
    scoring_tool_documentation_url: str = ""
    # ISO 8601 date string
    score_date: str | None = None
    checks: list[ScorecardCheck] = field(default_factory=list, repr=False)

    @classmethod
    def from_dict(cls, mapping):
        """Return an object built from ``mapping``, with its checks as `ScorecardCheck`."""
        checks = [ScorecardCheck.from_dict(check) for check in mapping.get("checks") or []]
        # The zero argument super() fails in a slots dataclass on Python 3.12.
        return super(PackageScore, cls).from_dict({**mapping, "checks": checks})

    @classmethod
    def from_data(cls, scorecard_data):
        """Return PackageScore object created from a `scorecard_data` mapping."""
        checks_data = scorecard_data.get("checks") or []
        scorecard = scorecard_data.get("scorecard") or {}

        return cls(
            scoring_tool=OSSF_SCORECARD_SCORING_TOOL,
            scoring_tool_version=scorecard.get("version") or "",
            score=to_string(scorecard_data.get("score")),
            scoring_tool_documentation_url=get_documentation_url(checks_data),
            score_date=scorecard_data.get("date"),
            checks=ScorecardCheck.from_data(checks_data),
        )
