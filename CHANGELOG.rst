.. :changelog:

.. _KeepAChangelog: http://keepachangelog.com/

Change Log
----------

All notable changes to this project will be documented in this file.

The format is based on KeepAChangelog_. This project uses calendar versioning (YY.M.PATCH).

[Unreleased]
++++++++++++

Changed
~~~~~~~
* The documentation is published on Read the Docs at https://django-filtersmerger.readthedocs.io,
  built from ``.readthedocs.yaml`` and ``docs/requirements.txt``. The project URLs and the README link to it.
* The Sphinx configuration no longer calls the deprecated ``sphinx_rtd_theme.get_html_theme_path()``.

[26.12.1] 2026-12-17
++++++++++++++++++++

Changed
~~~~~~~
* Package metadata prepared for the PyPI release: a ``description`` and the ``maintainers`` are now declared,
  Enogis srl and Arwa are added to the authors, the readme is declared as ``text/x-rst``
  and the project URLs now include the changelog.
* The license is declared as the SPDX expression ``GPL-3.0-only`` with ``license-files`` (replaces the deprecated
  license table and the ``License ::`` classifier). The build requires ``setuptools>=77.0.0``.
* Added the ``Framework :: Django :: 6.1`` classifier (test suite passes with Django 6.0 and 6.1).
* The README no longer links the outdated Read the Docs build.
* Credits and documentation copyright now name MPA Solutions, Enogis srl and Arwa and
  list the contributors.

Fixed
~~~~~
* The ``LICENSE`` file contained the MIT license by mistake. The package license is GPLv3, as declared in the package
  metadata: ``LICENSE`` now holds the GNU General Public License version 3 and the README badge says GPLv3.

[26.12.0] 2026-12-17
++++++++++++++++++++

Changed
~~~~~~~
* **Breaking:** the minimum Django version is now 6.0 (``Django>=6.0``), on top of Python 3.12 or later.
  Projects on Django 5.x must stay on 25.12.0 or 26.8.0.
* The ``default_app_config`` attribute has been removed from ``django_filtersmerger/__init__.py``. It was ignored by
  Django 4.1 and later.
* ``TotalFilter`` and ``get_registered_filters_param()`` no longer fail when ``FILTER_MERGER_CLASSES`` is missing from
  the settings: a missing setting is treated as an empty list. ``TotalFilter`` now loads its filter classes through
  ``get_request_filter()``.
* The package now ships a pytest suite, installable with ``pip install -e ".[dev]"`` (replaces tox and
  ``runtests.py``).

Fixed
~~~~~
* ``RequestFilterParams`` no longer raises when the JSON payload of a request is valid JSON but not an object (for
  example a list or a number): such a payload carries no named params and is ignored.
* ``RequestFilterParams`` no longer reads ``request.body`` for requests that are not AJAX.

[26.8.0] 2026-08-19
+++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (repository issue templates).

[26.5.0] 2026-05-06
+++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (CI and code-quality configuration).

[26.1.0] 2026-02-02
+++++++++++++++++++

Changed
~~~~~~~
* The ``docs`` package is no longer included in the built distribution.

[25.12.0] 2025-12-17
++++++++++++++++++++

Changed
~~~~~~~
* **Breaking for source installs:** packaging moved from ``setup.py``, ``setup.cfg`` and ``requirements.txt`` to
  ``pyproject.toml``. The package now requires Python 3.12 or later (``requires-python = ">=3.12"``).
* The dependency on Django is no longer pinned to an exact version: it is now ``Django`` without a version
  constraint. Previous releases declared ``Django==5.1.2`` or ``Django==5.1.5``, which forced that exact version on
  install.
* Package metadata now declares the GNU GPLv3 license (the old classifier said BSD) and Django 5.2 compatibility.

[25.2.1] 2025-02-21
+++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (documentation configuration).

[25.2.0] 2025-02-05
+++++++++++++++++++

Changed
~~~~~~~
* The Django requirement is pinned to ``Django==5.1.5`` (was ``Django==5.1.2``). Installing this release forces that
  exact Django version.

[24.12.0] 2024-12-17
++++++++++++++++++++

Changed
~~~~~~~
* Code reformatted with black and isort and a pre-commit configuration added; bare ``except`` in
  ``RequestFilterParams`` replaced by ``except json.JSONDecodeError``. No behavior change for valid input.
* Empty placeholder ``tests.py`` removed from the package.

[24.11.1] 2024-11-27
++++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (version bump).

[24.11.0] 2024-11-27
++++++++++++++++++++

Changed
~~~~~~~
* The Django requirement is pinned to ``Django==5.1.2`` (was ``Django>=3.0``). Installing this release forces that
  exact Django version.
* ``setup.py`` no longer imports ``pip`` internals to read ``requirements.txt``, which fixes installs with recent
  pip versions.

[24.1.0] 2024-01-17
+++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (version bump).

[23.5.0] 2023-05-12
+++++++++++++++++++

Added
~~~~~
* ``FilterMerger.get_params_proxy()`` is now a public method that returns the params object built from the request or
  from the ``params`` dict (an empty dict when neither is set). ``filter_queryset_applied()`` uses it.

[23.1.1] 2023-01-26
+++++++++++++++++++

Changed
~~~~~~~
* Internal changes only (version bump).

[23.1.0] 2022-12-20
+++++++++++++++++++

Fixed
~~~~~
* ``RequestFilterParams`` no longer calls ``request.is_ajax()``, which was removed in Django 4.0: AJAX requests are
  now detected through the ``X-Requested-With: XMLHttpRequest`` header.

[2.0.0] 2022-11-28
++++++++++++++++++

Added
~~~~~
* ``django_filtersmerger.utils`` with ``get_request_filter()`` and ``get_registered_filters_param()``: they resolve
  the classes listed in ``FILTER_MERGER_CLASSES`` and return the ``PARAM`` of one filter or the full dicts of
  registered, extra and spatial filter params.

Changed
~~~~~~~
* The template tags ``request_filter_param`` and ``get_request_filter_params`` now delegate to
  ``get_registered_filters_param()``. Template output is unchanged.
* ``FilterMerger`` without a request and without ``params`` now falls back to an empty params dict instead of raising
  an error (``params={}`` is no longer treated like a missing value).

Fixed
~~~~~
* ``FilterMerger.get_last_debug_headers()`` no longer fails when no filter has been applied yet: the
  ``MpaFilterApplied`` header is an empty string.

[1.0.0] 2021-03-02
++++++++++++++++++

Added
~~~~~
* First release on PyPI.
