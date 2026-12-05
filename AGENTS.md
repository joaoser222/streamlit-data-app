# AGENTS.md

Streamlit KPI dashboard. Python 3.12, dependencies in `requirements.txt` (no pyproject/uv/poetry).

## Run

```bash
source venv/bin/activate          # venv already exists at ./venv
pip install -r requirements.txt
streamlit run app.py
```

There is **no test suite, linter, formatter or typecheck** configured. Do not invent commands; verify by booting the app.

## Architecture

`app.py` is the only entrypoint. It builds navigation from auto-discovered view classes:

```python
pg = st.navigation([st.Page(**view.to_page()) for view in get_child_classes(views, True)])
```

- `core/base.py` — base classes: `BaseDataSource`, `BasePipeline`, `BaseMetric`, `BaseView`.
- `core/helpers.py` — `get_child_classes(module, initialize)` discovery.
- `data_sources/` — source adapters (currently empty).
- `pipelines/` — ETL: `extract` → `transform` → `load`, orchestrated by `BasePipeline.run()` (currently empty).
- `metrics/` — KPI classes (currently empty).
- `views/` — Streamlit pages.
- `storage/` — runtime artifacts, gitignored, created by `app.py`.

`etl/` was renamed to `pipelines/`; do not reintroduce it.

## Discovery contract (easy to break)

`get_child_classes` scans a package namespace and keeps classes whose `__module__` starts with the package name. Every new page/source/pipeline/metric **must be imported in the package `__init__.py`** (see `views/__init__.py`), otherwise it is silently ignored.

Views are instantiated with no arguments (`initialize=True`), so their constructors must accept none.

`DefaultAttrsMixin.__init_subclass__` validates `REQUIRED_ATTRS` at class-definition time — a missing attr raises `TypeError` on import, not at runtime:

- `BaseDataSource`: `config` (pydantic `SettingsConfigDict`)
- `BasePipeline`: `data_source`
- `BaseMetric`: `label`, `value`
- `BaseView`: `title`, `icon`, `url_path`

## Conventions

- Comments and docstrings in **pt-BR**; identifiers in **English**. See `.agents/skills/python-comments/SKILL.md`.
- Commits: Angular convention with **Portuguese (pt-BR)** descriptions. **Never commit/push directly to `master`** — branch from `master` (`feature/*`, `bugfix/*`, `chore/*`) and merge back. See `.agents/skills/git-commit/SKILL.md`.
- Secrets come from `.env` (gitignored; copy from `.env.example`). Never hardcode credentials.
- Add new dependencies to `requirements.txt`.
