-- Revenue bridge: marketplace GMV, platform revenue, expenses, contribution.
SELECT SUM(gross_value) AS gmv,
       SUM(gross_commission_revenue) AS gross_commission,
       SUM(commission_reversal) AS commission_reversals,
       SUM(net_commission_revenue) AS net_revenue,
       SUM(payment_processing_expense+marketplace_subsidy_expense+unrecovered_refund_expense+
           dispute_loss_expense+chargeback_loss_expense+fulfillment_support_expense) AS operating_expense,
       SUM(accounting_contribution) AS accounting_contribution
FROM analytics.order_accounting_pnl;

-- Which categories carry the largest accounting contribution deficits?
SELECT f.category, COUNT(*) AS orders, ROUND(SUM(p.gross_value),2) AS gmv,
       ROUND(SUM(p.accounting_contribution),2) AS accounting_contribution,
       ROUND(SUM(p.accounting_contribution)/NULLIF(SUM(p.net_commission_revenue),0),4) AS contribution_to_platform_revenue
FROM analytics.order_accounting_pnl p
JOIN analytics.order_profitability_features f USING(order_id)
GROUP BY f.category ORDER BY accounting_contribution;

-- Where did monthly contribution change? LAG compares whole months.
SELECT *, accounting_contribution-LAG(accounting_contribution) OVER(ORDER BY accounting_month) AS change_vs_prior_month
FROM curated.monthly_finance_mart ORDER BY accounting_month;

-- Which sellers need review? Rank heuristic priority alongside money at stake.
SELECT s.seller_id,s.governance_priority_tier,s.governance_priority_score,s.owner_team,s.sla_days,
       COUNT(*) AS orders,ROUND(SUM(p.accounting_contribution),2) AS accounting_contribution
FROM curated.seller_command_mart s
JOIN analytics.order_profitability_features f ON f.seller_id=s.seller_id
JOIN analytics.order_accounting_pnl p ON p.order_id=f.order_id
GROUP BY ALL ORDER BY s.governance_priority_score DESC,accounting_contribution LIMIT 30;

-- Calibrated risk is evaluated only on eligible temporal populations.
SELECT * FROM analytics.temporal_holdout_metrics ORDER BY split;

-- The randomized intervention is synthetic; these are simulation ITT effects.
SELECT * FROM curated.experiment_results_mart ORDER BY metric;
