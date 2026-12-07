# SPDX-License-Identifier: Apache-2.0
#
# Copyright (c) nexB Inc. and others. All rights reserved.
# See http://www.apache.org/licenses/LICENSE-2.0 for the license text.
# See https://github.com/aboutcode-org/scorecode for support or download.
# See https://aboutcode.org for more information about nexB OSS projects.
#

PYTHON_EXE?=python3
VENV=.venv

dev:
	@echo "-> Create the virtualenv and install the development dependencies"
	${PYTHON_EXE} -m venv ${VENV}
	${VENV}/bin/pip install --editable ".[dev]"

fix:
	@echo "-> Run Ruff format"
	${VENV}/bin/ruff format
	@echo "-> Run Ruff linter"
	${VENV}/bin/ruff check --fix

valid: fix

check:
	@echo "-> Run Ruff linter validation"
	${VENV}/bin/ruff check
	@echo "-> Run Ruff format validation"
	${VENV}/bin/ruff format --check

test:
	@echo "-> Run the test suite"
	${VENV}/bin/pytest

clean:
	@echo "-> Remove the virtualenv and the build files"
	rm -rf .venv/ .*_cache/ src/*.egg-info/ build/ dist/

.PHONY: dev fix valid check test clean
