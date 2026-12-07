#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import pytest

from scorecode.utils import remove_fragment


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://github.com/ossf/scorecard#readme", "https://github.com/ossf/scorecard"),
        ("https://github.com/ossf/scorecard", "https://github.com/ossf/scorecard"),
        ("", None),
        (None, None),
    ],
)
def test_remove_fragment(url, expected):
    assert remove_fragment(url) == expected
