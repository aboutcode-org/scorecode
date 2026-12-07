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

from scorecode.utils import remove_fragment


class ModelMixin:
    def to_dict(self, **kwargs):
        """
        Return a mapping of primitive Python types.
        """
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
    check_name: str | None = None
    check_score: str | None = None
    # For example: Found 9/10 approved changesets
    reason: str | None = None
    details: list[str] | None = field(default_factory=list)

    @classmethod
    def from_data(cls, check_data):
        """
        Return a list of check objects for a package.
        """
        checks = []

        for check in check_data:
            data = {
                "check_name": check.get("name"),
                "check_score": str(check.get("score")),
                "reason": check.get("reason", None),
                "details": check.get("details", None),
            }
            checks.append(cls(**data))

        return checks


@dataclass(slots=True)
class PackageScore(ModelMixin):
    """
    Class for storing scorecard data related to packages.
    """

    scoring_tool: str | None = None
    scoring_tool_version: str | None = None
    score: str | None = None
    scoring_tool_documentation_url: str | None = None
    # ISO 8601 date string
    score_date: str | None = None
    checks: list[ScorecardCheck] = field(default_factory=list, repr=False)

    @classmethod
    def from_data(cls, scorecard_data):
        """
        Return PackageScore object created from a `scorecard_data` mapping.
        """
        data = {
            "score": str(scorecard_data.get("score")),
            "scoring_tool_version": scorecard_data.get("scorecard").get("version"),
            "scoring_tool_documentation_url": remove_fragment(
                scorecard_data.get("checks")[0].get("documentation").get("url")
            ),
            # This needs to be a constant variable
            "scoring_tool": "ossf_scorecard",
            "score_date": scorecard_data.get("date", None),
            "checks": ScorecardCheck.from_data(scorecard_data.get("checks", [])),
        }

        return cls(**data)
