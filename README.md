# Marketplace Profitability & Seller Risk Analysis

**Portfolio implementation and analysis: Vishal**

I investigate whether marketplace growth generates platform contribution, which categories and sellers create exposure, and what evidence is needed before acting on a risk score. The project connects order-level management accounts, SQL analysis, seller review, temporal risk validation and scenario planning.

**Open the dashboard:** download this repository and open [the interactive report](outputs/dashboard/executive-marketplace-command-center.html) in a current browser. It embeds all 156,121 orders, Plotly and its scripts. No server or account is needed for viewing. The compressed payload requires browser `DecompressionStream` support, available in current Chrome, Edge, Firefox and Safari. GitHub's normal HTML file view shows source.

All records and intervention outcomes are **synthetic**. Amounts are USD. This is an analytical prototype, with no claim of company deployment or achieved savings.

## Results in the supplied scenario

| Measure | Value |
| --- | ---: |
| Orders / sellers / buyers | 156,121 / 1,200 / 9,000 |
| Gross marketplace value | $27,151,764.10 |
| Gross platform commission revenue | $2,998,591.11 |
| Commission reversals | $316,852.32 |
| Net platform commission revenue | $2,681,738.79 |
| Platform operating expense | $4,646,704.18 |
| **Accounting contribution** | **−$1,964,965.39** |

GMV is transaction volume, not platform revenue. Accounting contribution follows the documented liability and cost assumptions and reconciles to order records and double-entry journals. A separate conservative gross-loss proxy is about −$4.54 million; it subtracts gross refund/dispute exposure and is **not** the accounting contribution. Historical scenario tables and the diagnostic chart pack retain that separate basis.

The risk model's later-period discrimination does not meet its release threshold. Its status remains `recalibration-required`, and automated decisions remain `not approved`. A technically valid report can still conclude that a model should not be deployed.

## Business questions and methods

- **Where does the money go?** Reconcile commissions, reversals, processing, subsidies, platform-borne refunds/disputes/chargebacks and support costs.
- **Where should the team investigate?** Compare category contribution, seller concentration, quality indicators and an owned review queue.
- **Can a risk score be trusted?** Build histories with a 60-day outcome-maturation lag; separate development, maturation gap, matured holdout and recent shadow populations; inspect calibration and drift.
- **How would a review intervention be evaluated?** Demonstrate randomized assignment, intention-to-treat estimates, balance checks, power and seller-clustered uncertainty on simulated responses.
- **How sensitive are policy decisions?** Compare deterministic assumptions, Monte Carlo ranges and retrospective review-capacity economics. These are stress tests, not validated profit forecasts.

## Review the work

- [Plain-language walkthrough](PROJECT_WALKTHROUGH.md)
- [Generated management review](docs/executive_summary.md)
- [Analytical PDF](outputs/reports/marketplace-command-center-report.pdf): management-accounting summary followed by the explicitly labelled gross-loss diagnostic evidence pack
- [Executed SQL and financial notebook](notebooks/marketplace_analysis.ipynb)
- [Business SQL](sql/business_questions.sql) and [saved query results](outputs/sql/)
- [Methodology](docs/methodology.md), [data dictionary](docs/data_dictionary.md) and [source provenance](DATA_SOURCES.md)
- [Local verification](VERIFICATION.md) and [formal release report](reports/validation_report.md)

## Run locally

Use Python 3.12. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python run_project.py
```

On Windows, activate with `.venv\Scripts\activate`.

The runner uses the bundled raw snapshot, rebuilds the analytical tables and DuckDB warehouse, then generates the HTML, charts, PDF, SQL results and verification evidence. Large derived CSVs and the database are excluded from the upload package; this command recreates them. Use `--regenerate` to recreate the seeded raw data too. Add `--notebook` to rebuild and execute the supplied notebook.

Run tests after the first build:

```sh
python -m pytest
```

The optional tagged PDF/UA summary uses WeasyPrint and native Pango/GObject libraries. It is separate from the main ReportLab PDF and is not required by the project runner. Its platform-specific test is skipped when those native libraries are unavailable. See [VERIFICATION.md](VERIFICATION.md) for the observed result.

## Structure

```text
data/raw/          Nine synthetic source tables
data/processed/    Rebuilt analytical, accounting, model and intervention tables
src/               Generator, features, risk, finance, experiment and reports
config/contracts/  Versioned schema, metric and modelling policies
sql/               Business-focused analytical queries
outputs/sql/       Executed query results
outputs/dashboard/ Self-contained interactive report
outputs/graphs/    Twenty diagnostic charts
outputs/reports/   Analytical PDF
outputs/warehouse/ Local DuckDB database, rebuilt rather than uploaded
notebooks/         Executed analytical walkthrough
reports/           Reconciliation and release evidence
docs/              Methods, entity definitions and management review
tests/             Mathematical, pipeline, finance, API and regression checks
```

The optional FastAPI service implements a local case workflow. It is separate from the static dashboard and is not started by the analytical runner. Protected routes require explicit local credentials; see [the API guide](docs/api.md).

## GitHub package

The prepared working project contains `github_upload/`. Upload **its contents** to a new repository, preserving folders and hidden configuration files. A normal published clone excludes that nested copy. Run `python scripts/package_project.py` to recreate it and `dist/marketplace-profitability-analysis.zip`.

The package includes raw sources, code, policies, small analytical outputs, reports, notebook and licences. It excludes virtual environments, caches, duplicate staging files, large derived tables and databases. Build before testing after a fresh clone.

## Sources and interpretation

The analytical foundation adapts the MIT-licensed [Marketplace Profitability, Fraud & Seller Quality Command Center](https://github.com/mfidalgomartins/marketplace-profitability-risk-command-center), pinned in [the source manifest](references/upstream_manifest.json). Required notices remain in [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

One seller per order is assumed. Financial policies are synthetic management assumptions, not GAAP/IFRS certification. Risk labels are review signals, not proven fraud. The intervention's 18% efficacy is a simulation assumption. Threshold economics are retrospective and in-sample. Dashboard filters use the full order population; scenario and policy tables are portfolio-wide and do not recompute with those filters. No measured recovery, causal company impact or guaranteed business saving is claimed.
