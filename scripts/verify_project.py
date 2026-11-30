"""Independent financial, scope and payload checks plus executable business SQL."""
from __future__ import annotations

import base64
import gzip
import hashlib
import json
import re
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]


def verify_project(root:Path=ROOT):
    checks=[]
    def check(name,passed,detail):checks.append({"name":name,"passed":bool(passed),"detail":detail})
    proc=root/"data/processed";reports=root/"reports"
    pnl=pd.read_csv(proc/"order_accounting_pnl.csv")
    facts=pd.read_csv(proc/"order_profitability_features.csv")
    orders=pd.read_csv(root/"data/raw/orders.csv")
    items=pd.read_csv(root/"data/raw/order_items.csv")
    finance=pd.read_csv(proc/"accounting_kpi_summary.csv").iloc[0]
    snapshot=pd.read_csv(reports/"executive_kpi_snapshot.csv").set_index("metric").value
    cents=lambda series:np.rint(np.asarray(series,dtype=float)*100).astype(np.int64)
    check("order_finance_grain",pnl.order_id.is_unique and len(pnl)==len(orders),len(pnl))
    check("feature_order_grain",facts.order_id.is_unique and set(facts.order_id)==set(orders.order_id),len(facts))
    check("one_seller_per_order",items.groupby("order_id").seller_id.nunique().eq(1).all(),"One-seller allocation assumption")
    expenses=["payment_processing_expense","marketplace_subsidy_expense","unrecovered_refund_expense",
              "dispute_loss_expense","chargeback_loss_expense","fulfillment_support_expense"]
    expected=cents(pnl.gross_commission_revenue)-cents(pnl.commission_reversal)
    for column in expenses:expected-=cents(pnl[column])
    check("order_accounting_arithmetic",np.array_equal(expected,cents(pnl.accounting_contribution)),"Each order reconciles in integer cents")
    check("net_revenue_arithmetic",np.array_equal(cents(pnl.net_commission_revenue),cents(pnl.gross_commission_revenue)-cents(pnl.commission_reversal)),"Gross commissions less reversals")
    for name,column in [("accounting_contribution","accounting_contribution"),("gross_commission_revenue","gross_commission_revenue")]:
        value=int(cents(pnl[column]).sum())
        check(name+"_snapshot",value==round(float(snapshot[name])*100),{"cents":value})
        check(name+"_summary",value==round(float(finance[name])*100),{"cents":value})
    expense_cents=sum(int(cents(pnl[col]).sum()) for col in expenses)
    check("expense_summary_reconciles",expense_cents==round(float(finance.total_operating_expense)*100),expense_cents/100)
    journals=pd.read_csv(proc/"finance_general_ledger.csv")
    check("double_entry_balance",int(cents(journals.debit).sum())==int(cents(journals.credit).sum()),"Debit and credit totals agree")
    check("finance_controls",pd.read_csv(proc/"finance_reconciliation.csv").status.eq("passed").all(),"All finance reconciliation checks pass")
    check("gmv_is_not_revenue",float(finance.gross_marketplace_value)>float(finance.gross_commission_revenue),"Separate marketplace volume and platform income")
    legacy=float(facts.realized_contribution_margin_proxy.sum())
    check("financial_bases_distinguished",not np.isclose(legacy,float(finance.accounting_contribution)),{"gross_loss_proxy":round(legacy,2),"accounting_contribution":float(finance.accounting_contribution)})
    for source in (root/"data/raw").glob("*.csv"):
        frame=pd.read_csv(source)
        check("source_nonempty_"+source.stem,len(frame)>0,len(frame))
    model=pd.read_csv(proc/"model_release_assessment.csv").iloc[0]
    check("automation_remains_blocked",model.automated_decision_status=="not approved","Failed model gate stays visible")
    splits=pd.read_csv(proc/"order_risk_calibrated.csv")
    check("temporal_holdout_populated",splits.split.eq("holdout").any() and splits.split.eq("shadow_unmatured").any(),"Matured holdout and recent shadow separated")
    experiment=pd.read_csv(proc/"experiment_assignments.csv")
    check("experiment_unique_order",experiment.order_id.is_unique,len(experiment))
    release=pd.read_csv(reports/"validation_release_assessment.csv").iloc[0]
    check("formal_release",release.release_state=="decision-support only" and int(release.blocker_count)==0,"Technical release does not approve model automation")
    warehouse=pd.read_csv(reports/"warehouse_validation.csv")
    check("warehouse_controls",warehouse.status.eq("passed").all(),{"checks":len(warehouse)})
    check("metric_governance",pd.read_csv(reports/"metric_governance_issues.csv").empty,"Financial headline metrics are contracted and recomputed")
    html=(root/"outputs/dashboard/executive-marketplace-command-center.html").read_text()
    match=re.search(r"const compressed = Uint8Array.from\(atob\('([^']+)'\)",html)
    if not match:raise ValueError("Missing embedded dashboard payload")
    payload=json.loads(gzip.decompress(base64.b64decode(match.group(1))))
    check("dashboard_full_scope",not payload["meta"]["is_sampled"] and len(payload["orders"])==len(pnl),len(payload["orders"]))
    check("dashboard_accounting_contribution",sum(round(float(r["rcm"])*100) for r in payload["orders"])==int(cents(pnl.accounting_contribution).sum()),"Full-order scope, same accounting measure")
    check("dashboard_offline_dependencies",'fonts.googleapis.com' not in html and '<script src=' not in html,"Embedded Plotly, data, styles and scripts")
    check("dashboard_no_machine_paths","/Users/" not in html,"Portable HTML")
    sql=root/"sql/business_questions.sql"
    names=["revenue_bridge","category_profitability","monthly_contribution","seller_review_queue","model_evaluation","synthetic_experiment"]
    # DuckDB source paths are relative to the project; preserve that contract.
    import os
    original=Path.cwd();os.chdir(root)
    try:
        with duckdb.connect(str(root/"outputs/warehouse/marketplace.duckdb"),read_only=True) as db:
            (root/"outputs/sql").mkdir(exist_ok=True)
            statements="\n".join(line for line in sql.read_text().splitlines() if not line.lstrip().startswith("--"))
            queries=[query.strip() for query in statements.split(";") if query.strip()]
            if len(queries)!=len(names):raise ValueError("Business query count does not match result names")
            for name,query in zip(names,queries):
                result=db.execute(query).df()
                result.to_csv(root/"outputs/sql"/f"{name}.csv",index=False)
                check("sql_"+name,len(result)>0,{"rows":len(result)})
    finally:os.chdir(original)
    sources=[{"path":p.relative_to(root).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
             for p in sorted((root/"data/raw").glob("*.csv"))]
    (root/"data/source_manifest.json").write_text(json.dumps({"synthetic":True,"files":sources},indent=2)+"\n")
    report={"status":"passed" if all(c["passed"] for c in checks) else "failed","checks_total":len(checks),
            "checks_passed":sum(c["passed"] for c in checks),"checks":checks,
            "scope":"Local synthetic analytical prototype; financial arithmetic and presentation checked separately from model deployment."}
    (reports/"local_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    memo=f"""# Marketplace management review

**Vishal | Synthetic USD scenario | March 2024-February 2026**

The portfolio contains **{len(orders):,} orders**. Gross marketplace value is **${finance.gross_marketplace_value:,.2f}**; platform gross commission revenue is **${finance.gross_commission_revenue:,.2f}**. After reversals and platform-borne expenses, reconciled accounting contribution is **${finance.accounting_contribution:,.2f}**.

The separate conservative gross-loss contribution proxy is **${legacy:,.2f}**. It subtracts gross refund/dispute exposure and must not be presented as the accounting P&L. Scenario results retain that diagnostic basis and do not forecast accounting profit.

Prioritize the category and seller review queues in `outputs/sql/`. Investigate processing costs, subsidy policy, refund liability and seller reliability using the accounting bridge. Confirm overlap and liability before valuing disputed amounts as cash recoverable.

The risk model remains **{model.release_status}** with automation **{model.automated_decision_status}**. Its later-period holdout and recent unmatured shadow window are separate. The synthetic randomized intervention demonstrates analysis mechanics; its response is assumed rather than observed in a company. Threshold economics are retrospective and in-sample.

All {report['checks_passed']} independent release checks passed in this build. See `reports/local_verification.json`, `reports/validation_report.md` and `VERIFICATION.md` for evidence and boundaries.
"""
    (root/"docs/executive_summary.md").write_text(memo)
    if report["status"]!="passed":raise ValueError("Independent checks failed: "+",".join(c["name"] for c in checks if not c["passed"]))
    print(f"Independent verification: {report['checks_passed']}/{report['checks_total']} passed")
    return report


if __name__=="__main__":verify_project()
