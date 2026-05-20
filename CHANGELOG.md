# CHANGELOG


## v0.0.1 (2026-05-20)

### Bug Fixes

- Add semantic-release pipeline and import-smoke CI
  ([#1](https://github.com/cmaurer/mouser-search-mcp/pull/1),
  [`2427ef3`](https://github.com/cmaurer/mouser-search-mcp/commit/2427ef30b220f5f0678e8ba0e9cc15dd8c429415))

Wire python-semantic-release into pyproject.toml so version is driven by Conventional Commits. Add
  two workflows: a CI workflow that installs the package on Python 3.10/3.12 and verifies the five
  FastMCP tools register, and a release workflow that on push to main lets semantic-release decide
  the next version, tag, and changelog, then publishes the wheel + sdist to PyPI using
  PYPI_API_TOKEN. README documents the commit grammar and the one-time PyPI/secret/permissions
  setup.

Co-authored-by: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
