# Task D1: five-patient PCA, by hand

## Abdullah (roll no. 070)

Five observations:

| patient | bmi | sbp |
|---|---:|---:|
| 1 | 24 | 118 |
| 2 | 26 | 126 |
| 3 | 28 | 122 |
| 4 | 30 | 130 |
| 5 | 32 | 134 |

Means are 28.0 and 126.0. Sample sd values are sqrt(10)=3.162278 and
sqrt(40)=6.324555.

Standardised columns are:

* bmi: -1.26491, -0.63246, 0, +0.63246, +1.26491
* sbp: -1.26491, 0, -0.63246, +0.63246, +1.26491

Their covariance/correlation matrix is [[1.0, 0.9], [0.9, 1.0]]. Its
eigenvalues are 1.9 and 0.1; the corresponding eigenvectors are
(0.707107, 0.707107) and (-0.707107, 0.707107). They are perpendicular
because covariance matrices are symmetric and distinct eigenvalues of a
real symmetric matrix have orthogonal eigenvectors.

Projecting the standardised rows gives PC1 scores
-1.78885, -0.44721, -0.44721, +0.89443, +1.78885 and PC2 scores
0, +0.44721, -0.44721, 0, 0.

Explained variance ratios are 0.95 and 0.05. The score variances (ddof=1)
are 1.9 and 0.1, the eigenvalues. Their sum is 2, equal to the number of
columns, because standardisation makes each column contribute one unit of
variance. Standardisation is required for the covariance matrix to equal
the correlation matrix; without step 2 the covariance would retain the
original units and would be dominated by the larger-scale column.

`partD_pca.py` reproduces these values with `edalib.pca_fit()` and
`sklearn.decomposition.PCA`.
