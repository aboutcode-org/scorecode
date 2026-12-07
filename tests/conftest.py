#
# Copyright (c) nexB Inc. and others. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

import django
from django.conf import settings


def pytest_configure():
    """Configure Django to import the ``scorecode.contrib.django`` models."""
    settings.configure(USE_TZ=True, TIME_ZONE="UTC")
    django.setup()
