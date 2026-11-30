"""Create and execute the marketplace financial/SQL analysis notebook."""
from __future__ import annotations
import json
import os
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def make_notebook(root:Path=ROOT):
    import nbformat as nbf
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager
    cells=[]
    def md(text):cells.append(nbf.v4.new_markdown_cell(text))
    def code(text):cells.append(nbf.v4.new_code_cell(text))
    md("# Marketplace profitability and seller risk\n\n**Vishal | Synthetic USD scenario, March 2024-February 2026**\n\n"
       "I investigate the relationship between marketplace volume, platform income, contribution and seller risk. "
       "This notebook uses the full data population and distinguishes reconciled management accounts from gross-loss stress diagnostics. "
       "Source adaptation and licences are recorded in `THIRD_PARTY_NOTICES.md`.")
    code("""from pathlib import Path
import json, os, sqlite3, subprocess, sys
import duckdb
import pandas as pd
from IPython.display import display, SVG
ROOT=Path.cwd()
if not (ROOT/'src').exists(): ROOT=ROOT.parent
os.chdir(ROOT)
if not (ROOT/'outputs/warehouse/marketplace.duckdb').exists():
    subprocess.run([sys.executable,str(ROOT/'run_project.py')],check=True,cwd=ROOT,capture_output=True)
db=duckdb.connect(str(ROOT/'outputs/warehouse/marketplace.duckdb'),read_only=True)
counts=db.execute('SELECT COUNT(*) AS orders, COUNT(DISTINCT seller_id) AS sellers FROM analytics.order_profitability_features').df()
display(counts)""")
    md("## Revenue and contribution bridge\n\nGMV is marketplace transaction volume. Platform income starts at commissions. "
       "The bridge deducts commission reversals and explicitly modelled platform expenses. Negative contribution is not inferred from a gross disputed amount.")
    code("""pnl=db.execute('''SELECT SUM(gross_value) AS gmv, SUM(gross_commission_revenue) AS gross_commission,
SUM(commission_reversal) AS reversals, SUM(net_commission_revenue) AS net_commission,
SUM(payment_processing_expense+marketplace_subsidy_expense+unrecovered_refund_expense+
dispute_loss_expense+chargeback_loss_expense+fulfillment_support_expense) AS operating_expense,
SUM(accounting_contribution) AS accounting_contribution FROM analytics.order_accounting_pnl''').df()
assert abs(pnl.net_commission.iloc[0]-pnl.operating_expense.iloc[0]-pnl.accounting_contribution.iloc[0])<0.01
display(pnl.T.round(2))
display(pd.read_csv(ROOT/'data/processed/finance_reconciliation.csv'))""")
    md("## Which categories deserve investigation?\n\nJoin financial records to product categories at order grain. "
       "Compare contribution amounts and contribution relative to platform revenue; volume alone is not a quality measure.")
    code("""category=db.execute('''SELECT f.category,COUNT(*) AS orders,ROUND(SUM(p.gross_value),2) AS gmv,
ROUND(SUM(p.accounting_contribution),2) AS contribution,
ROUND(SUM(p.accounting_contribution)/NULLIF(SUM(p.net_commission_revenue),0),3) AS contribution_to_revenue
FROM analytics.order_accounting_pnl p JOIN analytics.order_profitability_features f USING(order_id)
GROUP BY 1 ORDER BY contribution''').df()
display(category)""")
    md("## How does contribution move over time?\n\nMonthly movement is a descriptive comparison, not a causal attribution. "
       "A later month can have a larger deficit because of more orders, different mix, different risk outcomes or cost assumptions.")
    code("""monthly=db.execute('''SELECT accounting_month,order_count,accounting_contribution,
accounting_contribution-LAG(accounting_contribution) OVER(ORDER BY accounting_month) AS change_vs_previous
FROM curated.monthly_finance_mart ORDER BY accounting_month''').df()
display(monthly.tail(6))
values=monthly.accounting_contribution.to_numpy(); bound=max(abs(values).max(),1)
bars=''.join(f'<rect x="{45+i*30}" y="60" width="20" height="{abs(v)/bound*150:.2f}" fill="#b94d42"/>' for i,v in enumerate(values))
display(SVG('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 250"><rect width="820" height="250" fill="white"/><text x="45" y="28" font-size="16">Monthly accounting contribution: bars extend below zero</text><line x1="45" y1="60" x2="780" y2="60" stroke="#667085"/>'+bars+'<text x="45" y="235" font-size="13">March 2024</text><text x="680" y="235" font-size="13">February 2026</text></svg>'))""")
    md("## Temporal risk evidence and release decision\n\nFeatures use a 60-day maturation convention. Development, gap, matured holdout and recent shadow populations have different information availability. "
       "A model can have acceptable calibration while discrimination fails its release threshold.")
    code("""display(pd.read_csv(ROOT/'data/processed/temporal_holdout_metrics.csv'))
model=pd.read_csv(ROOT/'data/processed/model_release_assessment.csv')
display(model[['holdout_rows','unmatured_shadow_rows','roc_auc_gate_passed','brier_gate_passed','release_status','automated_decision_status']])
assert model.automated_decision_status.iloc[0]=='not approved'
print('Keep automated actions blocked; use the score for a controlled review demonstration.')""")
    md("## Synthetic controlled intervention\n\nAssignment is randomized inside the simulation. Balance, power and seller-clustered confidence intervals demonstrate an experiment workflow. "
       "The outcome response uses an assumed 18% efficacy, so these results are not measured company impact.")
    code("""display(pd.read_csv(ROOT/'data/processed/experiment_results.csv'))
display(pd.read_csv(ROOT/'data/processed/experiment_power.csv'))
balance=pd.read_csv(ROOT/'data/processed/experiment_balance.csv')
print('Largest absolute standardized mean difference:',balance.absolute_standardized_mean_difference.max())""")
    md("## Scenarios and retrospective threshold economics\n\nThe scenario contribution field uses the conservative gross-loss proxy. "
       "It is not the accounting contribution above. Threshold recommendations select a retrospective operating point and need prospective validation.")
    code("""legacy=db.execute('SELECT SUM(realized_contribution_margin_proxy) AS legacy_gross_loss_proxy FROM analytics.order_profitability_features').df()
display(legacy)
scenario=pd.read_csv(ROOT/'data/processed/scenario_results_summary.csv')
display(scenario)
display(pd.read_csv(ROOT/'data/processed/backtesting_recommended_policy.csv'))
print('Do not add a proxy scenario delta to accounting contribution as a forecast of profit.')""")
    md("## Operational review queue\n\nSeller priorities are explainable heuristic signals. A review queue does not prove fraud or justify sanctions. "
       "The local API implements an optional case workflow; the dashboard does not submit actions to it.")
    code("""queue=pd.read_csv(ROOT/'data/processed/governance_action_register.csv')
display(queue.head(12))
print('Review items:',len(queue))
print('Each item should have an owner, next step and review timing; real-world decisions require independent evidence.')""")
    md("## Verification and decision\n\nCent-level financial arithmetic, the SQL warehouse and full-population report payload are checked independently. "
       "All financial and intervention results remain synthetic. See the PDF and methodology for interpretation limits.")
    code("""verification=json.loads((ROOT/'reports/local_verification.json').read_text())
assert verification['status']=='passed'
print(f"Independent checks: {verification['checks_passed']}/{verification['checks_total']} passed")
print('Investigate category and seller contribution deficits; review financial liability assumptions; keep model automation blocked.')
db.close()""")
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}})
    kernel=root/'.work/jupyter/kernels/marketplace-project';kernel.mkdir(parents=True,exist_ok=True)
    (kernel/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Marketplace project','language':'python'}))
    km=KernelManager(kernel_name='marketplace-project',kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernel.parent)]))
    client=NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(root)}},allow_errors=False)
    try:client.execute(cwd=str(root),env=dict(os.environ,IPYTHONDIR=str(root/'.work/ipython'),JUPYTER_RUNTIME_DIR=str(root/'.work/jupyter/runtime')))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
    nb.metadata.kernelspec={'display_name':'Python 3','language':'python','name':'python3'}
    (root/'notebooks').mkdir(exist_ok=True);output=root/'notebooks/marketplace_analysis.ipynb';nbf.write(nb,output)
    cc=[c for c in nb.cells if c.cell_type=='code']
    evidence={'engine':'nbclient / ipykernel','executed_code_cells':len(cc),'all_executed':all(c.execution_count is not None for c in cc),
              'error_outputs':sum(o.output_type=='error' for c in cc for o in c.outputs)}
    (root/'reports/notebook_validation.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(f'Executed {len(cc)} notebook code cells.')
    return output


if __name__=='__main__':make_notebook()
