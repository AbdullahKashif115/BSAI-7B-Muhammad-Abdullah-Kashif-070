"""Part B: hand checks, five OLS solvers, gradient descent and oracle comparison."""
from pathlib import Path
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import mylib, reglib, vizlib
from reglib import design_matrix

HERE=Path(__file__).resolve().parent
D=HERE/"data"
vizlib.style_defaults()
cc=pd.read_csv(D/"clinic_costs.csv")
measured=["age_years","bmi","severity_index","chronic_conditions","visits_year",
          "days_inpatient","distance_km","insured","income_household_pkr"]
X,names=design_matrix(cc,measured,["region"],True,True)
y=cc.annual_cost_pkr.to_numpy(float)

solvers={"inv":mylib.ols_inv,"solve":mylib.ols_solve,"cholesky":mylib.ols_cholesky,
         "qr":mylib.ols_qr,"svd":mylib.ols_svd}
solutions={}; timings={}
for label,fn in solvers.items():
    t=time.perf_counter(); solutions[label]=fn(X,y); timings[label]=time.perf_counter()-t
table=reglib.solver_table(solutions,names)
agreement=reglib.agreement_matrix(solutions)
table.to_csv(HERE/"partB_solvers.csv")
print(table)
print(agreement)
print(timings)

Xs,mu,sd=reglib.standardise(X)
beta_std,hist,niter=mylib.batch_gradient_descent(Xs,y,0.5,tol=1e-10,max_iter=20000)
beta_back=mylib.backtransform(beta_std,mu,sd)
print("GD",niter,mylib.linear_cost(X,y,beta_back),np.max(np.abs(beta_back-solutions["qr"])))

fig,ax=plt.subplots(figsize=(7,4))
raw_hist={}
raw_betas={}
for eta in [1e-1,1e-6,1e-12,1e-14]:
    b,h,k=mylib.batch_gradient_descent(X,y,eta,tol=1e-10,max_iter=20000)
    raw_hist[f"eta={eta:g}"]=h
    raw_betas[eta]=b
reglib.convergence_plot(ax,raw_hist|{"standardised eta=0.5":hist},
                       target=mylib.linear_cost(X,y,solutions["qr"]))
ax.set_title("Linear gradient descent: raw versus standardised")
vizlib.save_fig(fig,HERE/"partB_convergence.png",
                note="Abdullah, roll 070 | n=1400 | source: clinic_costs.csv")
plt.close(fig)

# Two-parameter path.
X2=np.column_stack([np.ones(len(cc)),cc.visits_year])
y2=y
opt=mylib.ols_qr(X2,y2)
path=[]; b=np.array([0.,0.])
for _ in range(80):
    path.append(tuple(b))
    b=b-0.00001*X2.T@(X2@b-y2)/len(y2)
fig,ax=plt.subplots(figsize=(7,5))
reglib.descent_path_plot(ax,path,lambda a,b:mylib.linear_cost(X2,y2,np.array([a,b])),
                         (0,15000),(-5000,4000),optimum=opt)
ax.set_title("Gradient descent path: intercept and visits")
vizlib.save_fig(fig,HERE/"partB_path.png",
                note="Abdullah, roll 070 | n=1400 | two parameters")
plt.close(fig)

six=pd.read_csv(D/"ols_six.csv")
Xs6=np.column_stack([np.ones(6),six.x1_staff_delta,six.x2_shift_delta])
y6=six.y_throughput.to_numpy(float)
(HERE/"partB_byhand.md").write_text(
    "# Abdullah — roll 070: OLS hand derivation\n\n"
    "X'X=diag(6,4,6), X'y=(300,32,18), inverse=diag(1/6,1/4,1/6), "
    "beta=(50,8,3).\n\n"
    "Residuals=(1,-1,-2,2,1,-1); their sum and both predictor cross-products "
    "are zero because the normal equations require X'e=0.\n\n"
    "SSE=12, SST=322, SSR=310, R2=310/322=155/161=0.9627329193, "
    "sigma2=4, sigma=2, se=(0.816497,1,0.816497), t(beta1)=8.\n\n"
    "Orthogonality makes x1 and x2 independent; the one-predictor beta for x1 "
    "is also 8. Clinic predictors are not orthogonal, so coefficients change "
    "when correlated variables enter.\n\n"
    "For beta1, se=sigma*sqrt((X'X)^-1_11)=2*sqrt(1/4)=1.\n",
    encoding="utf-8")

try:
    from sklearn.linear_model import LinearRegression
    oracle=LinearRegression(fit_intercept=False).fit(X,y).coef_
    print("sklearn max diff",np.max(np.abs(oracle-solutions["qr"])))
except ImportError:
    print("sklearn unavailable")
