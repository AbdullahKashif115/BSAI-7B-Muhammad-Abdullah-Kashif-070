# Abdullah — roll 070: Evaluation note

R-squared cannot fall when columns are added to the same training rows; adjusted R-squared penalizes unnecessary parameters.

The memo's cost_outpatient_pkr is a component of annual_cost_pkr, not a pre-outcome predictor, so a model containing it answers a bookkeeping question and cannot answer the Ministry's prospective funding question.

The visits coefficient reverses from positive in a simple model to negative after severity: hold severity fixed and extra visits are associated with lower cost. This is an observational association, not a causal saving.

For the honest model, chronic_conditions and income are weak in this sample (small |t|); days_inpatient and region indicators are also omitted candidates, but clinical sense is not statistical evidence and no p-values are claimed.
