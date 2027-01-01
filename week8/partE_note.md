# Task E: reduce, select and report an honest number

## Abdullah (roll no. 070)

## E1: the after column
`meds_dispensed` alone scored accuracy 0.9686 and AUC 0.9689.
The 24 core columns scored 0.8697/0.9259; adding
`meds_dispensed` rose to 0.9754/0.9938.
This column is recorded after the decision, so it is not a screening
feature. A high AUC is evidence of leakage, not predictive usefulness.

## E2: selection against extraction
All 24: 0.8697/0.9259; SelectKBest(10):
0.8704/0.9263; LDA(1): 0.8708/0.9241.
PCA results: k=1: 0.8363/0.8856, k=2: 0.8359/0.8852, k=4: 0.8538/0.9052, k=6: 0.8616/0.9178, k=10: 0.8658/0.9182, k=19: 0.8681/0.9225, k=24: 0.8697/0.9259

Recommendation: use SelectKBest or the 24 interpretable columns for
this Ministry task. Extraction (PCA) is preferable when the measured
features are highly redundant, nonlinear, or not actionable individually;
here the clinical structure is nearly linear and the selected real
columns are interpretable.

## E3: questionnaire-arm leak
{'n': 200, 'p_in': 31, 'p_expanded': 496, 'k': 10, 'honest_mean': 0.5285, 'honest_sd': 0.0359, 'leaked_mean': 0.6595, 'leaked_sd': 0.0189, 'gap': 0.131, 'chance': 0.525, 'note': 'the honest number is the one you may report; the gap is what selecting on all the rows bought you, and it is worth nothing'}

The 13-point gap came from fitting the 496-column expansion and
SelectKBest on all 200 labelled rows. The selector picked the ten
noise columns that happened to perform best on those same rows, which
guarantees an optimistic score even though the arm was random.

As n grows, the chance that a noise feature survives into the top ten
falls and the train/test selection gap shrinks. It remains uncomfortable
that leakage is largest in the smallest studies, exactly where estimates
are most likely to be believed.

To catch this in a colleague's script, look for scaling, feature
expansion or selection before the cross-validation split. Put every
learner step inside an sklearn Pipeline so preprocessing is fitted
inside each training fold.

## Honest note for Tasks B-D
The descriptive fills, scales and PCA fits in Tasks B-D are valid for
their descriptive purpose, but were fitted on all 9,000 rows. To predict
`diagnosis` tomorrow, imputation, scaling, derived-column exclusion and
PCA/selection would all have to be fitted inside each training fold.
Descriptive statistics and the raw screening audit need not move inside
a model pipeline because they are not used to predict an outcome.