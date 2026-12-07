# Release instructions for `scorecode`

## Automated release workflow

- Create a new `release-x.x.x` branch
- Update the version in:
  - `pyproject.toml`
  - `CHANGELOG.rst` (set date)
- Commit and push this branch: "chore: bump version to vx.x.x for release"
- Create a PR and merge once approved
- Tag and push that tag. This will trigger the `publish-pypi-release.yml` GitHub workflow
  that builds the dist release files, uploads them to PyPI and creates the GitHub release:

  ```sh
  VERSION=vx.x.x  # <- Set the new version here
  git tag --annotate "$VERSION" --message ""
  git push origin "$VERSION"
  ```

- Review the [GitHub release](https://github.com/aboutcode-org/scorecode/releases)
  created by the workflow

PyPI uploads use [trusted publishing](https://docs.pypi.org/trusted-publishers/): no API
token. The `publish-pypi-release.yml` workflow and the `pypi` environment of this
repository must be registered as a trusted publisher in the
[PyPI project settings](https://pypi.org/manage/project/scorecode/settings/publishing/).
The `pypi` environment only allows deployments from `v*.*.*` tags.

## Manual build

```sh
cd scorecode
make dev
.venv/bin/python -m pip install build
.venv/bin/python -m build --sdist --wheel --outdir dist/ .
```

The distribution files will be available in the local `dist/` directory.
