# Abdullah — roll 070: Design rules

1. A column that is part of or equal to the target cannot enter X.
2. A derived column already represented by components in X creates dependence and is excluded.
3. A post-outcome column is leakage and must be excluded, even when it improves validation scores.
4. If `kind` is absent, use the column's provenance, timing and algebraic relationship to establish eligibility.
