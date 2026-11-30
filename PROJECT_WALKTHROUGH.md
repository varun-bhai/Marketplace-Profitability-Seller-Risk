# Project walkthrough

**Vishal | Marketplace profitability and seller risk**

The central question is whether a marketplace's growth pays for the platform's costs and risks. A large GMV number alone does not answer that question: most merchandise value belongs to sellers, while the platform earns commissions.

## Start with the financial bridge

Open the HTML dashboard. The accounting contribution card and expense waterfall use the full order population. Filters select a consistent date, geography, product or seller population. Revenue, expense and contribution calculations use the same selected records.

The accounting bridge starts with gross commission revenue, deducts commission reversals, and then processing, subsidies, unrecovered refunds, dispute losses, chargebacks and fulfillment support. Its contribution measure reconciles to the order subledger and monthly journals. In the supplied scenario, $27.15 million of marketplace volume produces $2.68 million of net commission revenue and approximately −$1.965 million of accounting contribution.

A conservative legacy diagnostic subtracts full gross refund/dispute amounts and gives a different result, approximately −$4.54 million. It is useful for gross-loss stress testing, but it is not the management-accounting P&L. The PDF opens with that distinction; its later chart pack and the scenario tables use the labelled diagnostic basis.

## Investigate the distribution

Use category, region and seller selections to locate the contribution deficit. Compare rates as well as values: a large category can dominate total exposure while a smaller category has a worse rate. Avoid treating high sales volume as a reason to sanction a seller.

The seller review worklist combines quality, risk, margin fragility and concentration. Its owner and SLA columns demonstrate how analysis can become a work queue. Recommended actions remain review suggestions in a synthetic scenario.

## Establish what was knowable at the time

Prior seller and buyer rates use only orders whose outcomes have passed a 60-day synthetic maturation lag. Regression tests check that recent or future outcomes do not change earlier history features. The scorer also maintains point-in-time histories.

The calibrated risk output is tested on a later, fully matured holdout. Recent orders are kept in a shadow group because their final outcomes are not yet available. Calibration, Brier error, discrimination, drift and alerts are inspected separately. A probability can be calibrated while its ranking remains too weak for automated decisions.

The supplied model remains `recalibration-required`. This is a substantive analytical conclusion, not a missing dashboard feature.

## Distinguish intervention evidence from assumptions

The synthetic controlled trial randomly allocates eligible orders and estimates intention-to-treat differences with seller-clustered uncertainty. The simulation assumes intervention efficacy; no company conducted a real experiment here.

The threshold curve uses historical outcomes and assumed review costs/efficacy. Its best point is selected retrospectively and requires prospective validation. Monte Carlo scenarios vary assumptions; they do not transform assumed efficacy into observed savings.

## Follow the SQL and verification

`sql/business_questions.sql` contains the revenue bridge, category contribution, monthly movement, seller review, model evaluation and experimental results queries. The runner executes them against DuckDB and saves their outputs. The database has raw, analytical and curated layers with explicit grains.

Independent local checks validate cent-level financial arithmetic, source keys, full-population dashboard payload, warehouse controls, contracted headline metrics and the release boundary. The supplied notebook is executed against the rebuilt outputs. The GitHub package is tested from an isolated copy, not only from the development folder.

## Explain the project accurately

The project demonstrates SQL, Python, financial metric design, data modelling, temporal validation, experimental analysis, dashboards and reproducible reporting. It demonstrates how to identify decisions worth investigating. It does not establish real-company losses recovered, fraud prevented, profit improved or a model ready for enforcement.
