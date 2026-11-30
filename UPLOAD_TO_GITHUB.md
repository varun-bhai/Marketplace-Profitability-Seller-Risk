# GitHub upload instructions

Use the **contents of `github_upload/`** inside this project folder. The corresponding archive is `dist/marketplace-profitability-analysis.zip`.

Create a repository such as `marketplace-profitability-analysis`, extract the ZIP if using it, and place its contents at the repository root. GitHub Desktop or Git is recommended because this project includes many data and source files. Preserve the directories and hidden `.github`, `.gitignore` and `.gitattributes` entries. Do not upload only the ZIP as the repository's source.

The package includes the nine raw CSVs, code, policies, small analytical outputs, SQL, charts, PDF, offline dashboard, executed notebook and licence notices. The largest derived CSVs are omitted and listed in `data/processed/REBUILD.md`; `python run_project.py` recreates them and the DuckDB database. Run that command before tests in a fresh clone.

The HTML is self-contained. GitHub's ordinary file viewer shows its source; download it to use the controls. No hosted dashboard or automatic public deployment was configured.

Keep `LICENSE`, `THIRD_PARTY_NOTICES.md`, `references/upstream_manifest.json` and `assets/fonts/OFL.txt`. The project is presented under Vishal's name with required source attribution.

Do not upload the outer development folder: it contains a virtual environment, original-source cache, temporary checks, previous packages, staged duplicate HTML and rebuilt databases.

After changes, rebuild the analysis, run the relevant checks, then run `python scripts/package_project.py`. `PACKAGE_MANIFEST.json` lists and hashes the included files. `python scripts/check_package.py` checks a ZIP by rebuilding an isolated extracted copy.
