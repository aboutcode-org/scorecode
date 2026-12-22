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
	${VENV}/Scripts/pip install --editable ".[dev]"

fix:
	@echo "-> Run Ruff format"
	${VENV}/Scripts/ruff format
	@echo "-> Run Ruff linter"
	${VENV}/Scripts/ruff check --fix

valid: fix

check:
	@echo "-> Run Ruff linter validation"
	${VENV}/Scripts/ruff check
	@echo "-> Run Ruff format validation"
	${VENV}/Scripts/ruff format --check

test:
	@echo "-> Run the test suite"
	${VENV}/Scripts/pytest

clean:
	@echo "-> Remove the virtualenv and the build files"
	rm -rf .venv/ .*_cache/ src/*.egg-info/ build/ dist/

.PHONY: dev fix valid check test clean
