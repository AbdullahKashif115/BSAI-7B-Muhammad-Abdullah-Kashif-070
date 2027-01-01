"""Part C: metrics, honest validation, sign flip and residual diagnostics."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import mylib, reglib, vizlib
from reglib import design_matrix

HERE=Path(__file__).resolve().parent
D=HERE/"data"; vizlib.style_defaults()
df=pd.read_csv(D/"clinic_costs.csv")
perm=np.random.default_rng(9).permutation(len(df))
train,test=perm[:979],perm[979:]
measured=["age_years","bmi","severity_index","chronic_conditions","visits_year",
          "days_inpatient","distance_km","insured","income_household_pkr"]
names=["intercept"]+measured+["region=North","region=South","region=West"]

def fit_cols(cols, extra=[]):
    X,n=design_matrix(df.loc[train],cols,["region"] if "region" in cols else [],True,True)
    return X,n

Xtr,n=design_matrix(df.iloc[train],measured,["region"],True,True)
Xte,_=design_matrix(df.iloc[test],measured,["region"],True,True)
ytr=df.iloc[train].annual_cost_pkr.to_numpy(float)
yte=df.iloc[test].annual_cost_pkr.to_numpy(float)
b=mylib.ols_qr(Xtr,ytr); predtr=Xtr@b; predte=Xte@b
print("honest",mylib.r2(ytr,predtr),mylib.r2(yte,predte),
      mylib.adj_r2(ytr,predtr,len(measured)+3),mylib.rmse(yte,predte),
      mylib.mae(yte,predte))

memo_cols=measured+["cost_outpatient_pkr"]
Xmtr,_=design_matrix(df.iloc[train],memo_cols,["region"],True,True)
Xmte,_=design_matrix(df.iloc[test],memo_cols,["region"],True,True)
bm=mylib.ols_qr(Xmtr,ytr)
print("memo",mylib.r2(ytr,Xmtr@bm),mylib.r2(yte,Xmte@bm),
      mylib.adj_r2(ytr,Xmtr@bm,len(memo_cols)+3),
      mylib.rmse(yte,Xmte@bm),mylib.mae(yte,Xmte@bm))

# Metrics check.
five=pd.read_csv(D/"ols_five.csv")
X5=np.column_stack([np.ones(5),five.hours_studied])
y5=five.exam_score.to_numpy(float)
b5=mylib.ols_qr(X5,y5); p5=X5@b5
metrics=pd.DataFrame([{
    "r2":mylib.r2(y5,p5),"adj_r2":mylib.adj_r2(y5,p5,1),
    "rmse":mylib.rmse(y5,p5),"mae":mylib.mae(y5,p5),
    "mape":mylib.mape(y5,p5),"rse":mylib.residual_standard_error(y5,p5,1)}])
metrics.to_csv(HERE/"partC_metrics.csv",index=False)

# Sign flip.
Xsimple=np.column_stack([np.ones(len(df)),df.visits_year])
bsimple=mylib.ols_qr(Xsimple,df.annual_cost_pkr)
Xmulti=np.column_stack([np.ones(len(df)),df.visits_year,df.severity_index])
bmulti=mylib.ols_qr(Xmulti,df.annual_cost_pkr)
fig,ax=plt.subplots(figsize=(8,5))
ax.scatter(df.visits_year,df.annual_cost_pkr,s=8,alpha=.25,color=vizlib.PALETTE["muted"])
xg=np.linspace(df.visits_year.min(),df.visits_year.max(),100)
ax.plot(xg,bsimple[0]+bsimple[1]*xg,label=f"pooled: beta={bsimple[1]:.2f}",
        color=vizlib.PALETTE["series"][0])
colors=vizlib.PALETTE["series"]
for i,(lo,hi) in enumerate(zip(range(1,10),range(2,11))):
    mask=(df.severity_index>=lo)&(df.severity_index<hi)
    sub=df[mask]
    if len(sub)>1:
        bb=mylib.ols_qr(np.column_stack([np.ones(len(sub)),sub.visits_year]),
                        sub.annual_cost_pkr)
        ax.scatter(sub.visits_year,sub.annual_cost_pkr,s=8,alpha=.25,
                   color=colors[i%3],label=f"{lo}-{hi}")
        ax.plot(xg,bb[0]+bb[1]*xg,color=colors[i%3],lw=1)
ax.set(xlabel="visits per year",ylabel="annual cost (PKR)")
ax.legend(ncol=2,fontsize=7)
ax.set_title("Pooled-versus-within coefficient reversal")
vizlib.save_fig(fig,HERE/"partC_signflip.png",
                note="Abdullah, roll 070 | n=1400 | Week 7/8 pooled-vs-within reversal")
plt.close(fig)

# Residual panel and standard errors.
fig,axes=plt.subplots(2,2,figsize=(8,7))
reglib.residual_panel(axes.ravel(),ytr,predtr)
fig.suptitle("Honest model residual diagnostics (training rows)",x=.05,ha="left")
vizlib.save_fig(fig,HERE/"partC_residuals.png",
                note="Abdullah, roll 070 | n=979 training rows")
plt.close(fig)
SSE=np.sum((ytr-predtr)**2)
sigma2=SSE/(len(ytr)-Xtr.shape[1])
cov=sigma2*np.linalg.inv(Xtr.T@Xtr)
se=np.sqrt(np.diag(cov))
coef=pd.DataFrame({"column":names,"beta":b,"se":se,"t":b/se})
coef.to_csv(HERE/"partC_coefficients.csv",index=False)

(HERE/"partC_note.md").write_text(
    "# Abdullah — roll 070: Evaluation note\n\n"
    "R-squared cannot fall when columns are added to the same training rows; "
    "adjusted R-squared penalizes unnecessary parameters.\n\n"
    "The memo's cost_outpatient_pkr is a component of annual_cost_pkr, not a "
    "pre-outcome predictor, so a model containing it answers a bookkeeping "
    "question and cannot answer the Ministry's prospective funding question.\n\n"
    "The visits coefficient reverses from positive in a simple model to negative "
    "after severity: hold severity fixed and extra visits are associated with lower "
    "cost. This is an observational association, not a causal saving.\n\n"
    "For the honest model, chronic_conditions and income are weak in this sample "
    "(small |t|); days_inpatient and region indicators are also omitted candidates, "
    "but clinical sense is not statistical evidence and no p-values are claimed.\n",
    encoding="utf-8")
