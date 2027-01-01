"""Part D: logistic regression by gradient descent and IRLS."""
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
df=pd.read_csv(D/"screening_outcomes.csv")
perm=np.random.default_rng(9).permutation(len(df))
ntr=int(.70*len(df)); tr,test=perm[:ntr],perm[ntr:]
features=["age_years","bmi","glucose_mgdl","sbp_mmhg","family_history",
          "smoker","activity_hrs_week","sex"]
Xtr,names=design_matrix(df.iloc[tr],features[:-1],["sex"],True,True)
Xte,_=design_matrix(df.iloc[test],features[:-1],["sex"],True,True)
ytr=df.iloc[tr].diagnosis.to_numpy(float)
yte=df.iloc[test].diagnosis.to_numpy(float)

beta,hist,niter=mylib.logistic_gradient_descent(Xtr,ytr,.5,tol=1e-10,max_iter=30000)
beta_irls,ni=mylib.logistic_irls(Xtr,ytr,tol=1e-10,max_iter=100)
print("GD",niter,hist[-1],"IRLS",ni,mylib.log_loss(ytr,mylib.sigmoid(Xtr@beta_irls)))

Xs,mu,sd=reglib.standardise(Xtr)
betas,hs,ng=mylib.logistic_gradient_descent(Xs,ytr,.5,tol=1e-10,max_iter=30000)
back=betas.copy()/sd
back[0]=betas[0]-np.sum(betas[1:]*mu[1:]/sd[1:])
print("standardized GD",ng,mylib.log_loss(ytr,mylib.sigmoid(Xtr@back)),
      np.max(np.abs(back-beta_irls)))

fig,ax=plt.subplots(figsize=(7,4))
reglib.convergence_plot(ax,{"standardized eta=.5":hs},target=mylib.log_loss(ytr,mylib.sigmoid(Xtr@beta_irls)))
ax.set_title("Logistic gradient descent")
vizlib.save_fig(fig,HERE/"partD_convergence.png",
                note="Abdullah, roll 070 | n=1680 training rows")
plt.close(fig)

odds=np.exp(beta_irls)
coef=pd.DataFrame({"column":names,"beta":beta_irls,"odds_ratio":odds})
coef.to_csv(HERE/"partD_coefficients.csv",index=False)

try:
    from sklearn.linear_model import LogisticRegression
    oracle=LogisticRegression(fit_intercept=False,C=1e12,max_iter=5000,tol=1e-10).fit(Xtr,ytr).coef_[0]
    print("sklearn max diff",np.max(np.abs(oracle-beta_irls)))
except ImportError:
    print("sklearn unavailable")

# Hand step demonstration.
logit=pd.read_csv(D/"logit_four.csv")
X4=np.column_stack([np.ones(4),logit.hours_studied])
b4=np.zeros(2)
p4=mylib.sigmoid(X4@b4)
g=X4.T@(p4-logit.passed.to_numpy(float))/4
b4-=g
(HERE/"partD_byhand.md").write_text(
    "# Abdullah — roll 070: Logistic hand step\n\n"
    "At w=b=0, p=(0.5,0.5,0.5,0.5), J=ln(2)=0.6931471806, "
    "gradient b=0 and gradient w=-0.5. At eta=1, w=0.5, b=0.\n\n"
    "The resulting probabilities are (0.622459,0.731059,0.817574,0.880797) "
    "and J=0.6539199902.\n\n"
    "The four points are perfectly separable, so the MLE weights do not exist "
    "and grow without bound. The decision boundary -beta0/beta1 stays at 2.5 "
    "and is the stable quantity to report.\n",
    encoding="utf-8")
