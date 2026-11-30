# Verification record

This project was built locally with Python 3.12.14 on macOS arm64. The evidence concerns a synthetic analytical prototype, not a company deployment.

| Check | Evidence | Result |
| --- | --- | --- |
| Unit, integration, API and regression tests | [Test summary](reports/test_summary.json) | 164 passed, no failures; one optional native PDF/UA test skipped |
| Source coverage | [Test summary](reports/test_summary.json) | 86.85%, above the configured 85% floor |
| Independent release checks | [Local verification](reports/local_verification.json) | 39 checks passed, including cent-level P&L arithmetic and full-order dashboard reconciliation |
| Warehouse | [Warehouse checks](reports/warehouse_validation.csv) | 54 checks passed over 51 CSV sources and curated marts |
| Formal release | [Release assessment](reports/validation_release_assessment.csv) | Decision-support only, no blockers; model warning retained |
| Notebook | [Execution record](reports/notebook_validation.json) | Nine code cells executed through nbclient/ipykernel, no error outputs |
| HTML report | [Browser verification](reports/browser_validation.json) | Seven sections, scoped financial values, model/experiment evidence, search, theme, empty states and reset checked |
| Seller CSV | [Browser verification](reports/browser_validation.json) | Downloaded seller S00940: 665 orders and −$14,124.39 contribution matched independent source aggregation |
| PDF | [PDF verification](reports/pdf_validation.json) | 33 pages rendered and visually reviewed; twenty diagnostic charts; final accounting-summary page reviewed at higher resolution |
| Upload package | [Package verification](reports/package_validation.json) | Extracted-copy build, CSV reproducibility and tests recorded after packaging |

## Material corrections

- Feature-history rates respect a 60-day outcome-maturation convention, matching the point-in-time scoring boundary. Four regression tests cover timing and entity isolation.
- Accounting contribution is contracted and independently recomputed. It is separated from the conservative gross-loss proxy.
- The dashboard embeds all 156,121 orders. Scope filters and the accounting waterfall use the same financial records; sampled detail is not mixed with portfolio totals.
- On-time delivery follows the feature convention: eligible delivered orders with a one-day grace period. Comparative bands are labelled as portfolio-relative references, not validated SLA targets.
- The model's failed release discrimination gate remains visible. Model and intervention studies are portfolio-wide and explicitly separate from interactive filters.
- The filter header no longer covers the section navigation, and empty selections have an explicit no-observations message.

## Limits

All source records and intervention outcomes are synthetic. One seller per order is assumed. Financial policies specify liability and recognition assumptions and are not statutory accounting certification. Gross refunds, disputes and chargebacks may describe overlapping events; investigate liability before interpreting gross exposure as recoverable cash.

The risk model remains `recalibration-required`, with automation `not approved`. Scenario efficacy and costs are assumptions; threshold economics are retrospective and in-sample. No real-world savings, profit improvement, recovered revenue or causal company impact is established.

The main ReportLab PDF is complete. The separate optional tagged PDF/UA renderer requires native Pango/GObject libraries unavailable on this Mac; its single skipped test is reported, not counted as passed. No accessibility conformance is claimed for the main PDF.

HTML checks used a localhost-only preview. The browser tool does not allow direct `file://` navigation. The report has embedded data/scripts and no external font or script request. It requires a current browser with gzip `DecompressionStream` support. Representative interactions and the available viewport were checked; every device and filter combination was not tested.

The API was exercised by in-process tests. No public service, credentials, external notifications, GitHub repository or hosted deployment was created. The included CI workflow has not run remotely. The isolated package check reuses the tested Python environment rather than reinstalling dependencies into a second environment.

Rebuild with `python run_project.py`; use `--notebook` to execute the notebook too. Run tests after a fresh build, then refresh the upload copy with `python scripts/package_project.py`.
