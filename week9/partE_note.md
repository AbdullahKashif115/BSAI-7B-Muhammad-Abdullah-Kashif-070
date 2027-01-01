# Abdullah — roll 070: Honest classification note

The test prevalence is 0.076389. Predicting clear for everybody has accuracy 0.923611. The fitted model at 0.50 has accuracy 0.918056, so it is worse than the do-nothing baseline.

AUC is 0.73834586; trapezoid integration and concordant-pair counting give the same value because each pair contributes one unit of area in the ROC staircase.

The cost-sensitive threshold is 0.04, using PKR 4,000 per false positive and PKR 180,000 per false negative. It minimizes the stated expected misclassification cost rather than maximizing accuracy.

meds_dispensed is recorded after diagnosis. It is the same event written twice and would be unavailable at prediction time; deployment would therefore require a future/outcome-time field and would leak the answer.
