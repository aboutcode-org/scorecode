=========
ScoreCode
=========

ScoreCode fetches the `OpenSSF Scorecard <https://scorecard.dev/>`_ data of GitHub and
GitLab repositories from the Scorecard API, and provides abstract Django models to store
this data.

Installation
------------

.. code-block:: bash

    pip install scorecode

Usage
-----

Fetch the Scorecard data of a repository:

.. code-block:: python

    from scorecode.ossf_scorecard import fetch_scorecard

    package_score = fetch_scorecard(platform="github.com", org="nexB", repo="scancode-toolkit")

    print(package_score.score, package_score.score_date)
    for check in package_score.checks:
        print(check.check_name, check.check_score, check.reason)

``fetch_scorecard`` raises a ``ValueError`` for an unsupported platform, owner or
repository name, and a ``requests.HTTPError`` when the API has no data for the repository.

Fetch the Scorecard data of a package from its ``vcs_url`` attribute.
``fetch_scorecard_info`` returns None when the URL is not a GitHub or GitLab repository,
or when the API has no data for the repository:

.. code-block:: python

    from scorecode.ossf_scorecard import fetch_scorecard_info
    from scorecode.ossf_scorecard import is_available

    if is_available():
        package_score = fetch_scorecard_info(package)

Store the data in Django models: ``PackageScoreMixin`` and ``ScorecardChecksMixin`` in
``scorecode.contrib.django.models`` are abstract models providing the score and check
fields. Django is an optional dependency of ScoreCode, installed with the ``django``
extra:

.. code-block:: bash

    pip install "scorecode[django]"

Testing
-------

Create the virtualenv with the development dependencies, then run the tests and the
code checks:

.. code-block:: bash

    make dev
    make test
    make check
