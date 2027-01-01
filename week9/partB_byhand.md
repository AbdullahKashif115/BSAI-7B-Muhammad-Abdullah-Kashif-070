# Abdullah — roll 070: OLS hand derivation

X'X=diag(6,4,6), X'y=(300,32,18), inverse=diag(1/6,1/4,1/6), beta=(50,8,3).

Residuals=(1,-1,-2,2,1,-1); their sum and both predictor cross-products are zero because the normal equations require X'e=0.

SSE=12, SST=322, SSR=310, R2=310/322=155/161=0.9627329193, sigma2=4, sigma=2, se=(0.816497,1,0.816497), t(beta1)=8.

Orthogonality makes x1 and x2 independent; the one-predictor beta for x1 is also 8. Clinic predictors are not orthogonal, so coefficients change when correlated variables enter.

For beta1, se=sigma*sqrt((X'X)^-1_11)=2*sqrt(1/4)=1.
