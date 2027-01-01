"""Part E: honest classification metrics, ROC, calibration and threshold cost."""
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
beta,_=mylib.logistic_irls(Xtr,ytr,tol=1e-10,max_iter=100)
p=mylib.sigmoid(Xte@beta)
tp,fn,fp,tn=mylib.confusion(yte,p,.5)
metrics=mylib.classification_metrics(yte,p,.5)
print("test",len(yte),yte.mean(),metrics,(tp,fn,fp,tn))

fig,ax=plt.subplots(figsize=(5,4))
reglib.confusion_plot(ax,tp,fn,fp,tn)
vizlib.save_fig(fig,HERE/"partE_confusion.png",
                note="Abdullah, roll 070 | n=720 test rows | threshold=0.50")
plt.close(fig)

fpr,tpr,auc_trap,auc_pairs=mylib.roc_auc(yte,p)
fig,ax=plt.subplots(figsize=(6,5))
reglib.roc_plot(ax,fpr,tpr,auc_trap)
vizlib.save_fig(fig,HERE/"partE_roc.png",
                note="Abdullah, roll 070 | n=720 test rows")
plt.close(fig)

# PR curve using a threshold sweep.
ts=np.r_[np.inf,np.unique(p)[::-1],-np.inf]
pre=[]; rec=[]
for t in ts:
    m=mylib.classification_metrics(yte,p,t)
    pre.append(m["precision"]); rec.append(m["recall"])
fig,ax=plt.subplots(figsize=(6,5))
reglib.pr_plot(ax,rec,pre,yte.mean())
vizlib.save_fig(fig,HERE/"partE_pr.png",
                note="Abdullah, roll 070 | n=720 test rows")
plt.close(fig)

fig,ax=plt.subplots(figsize=(6,5))
reglib.calibration_plot(ax,p,yte,bins=10)
vizlib.save_fig(fig,HERE/"partE_calibration.png",
                note="Abdullah, roll 070 | n=720 test rows")
plt.close(fig)

thresholds=np.r_[np.linspace(.01,.99,99),.05,.10,.15,.20,.30,.50,.70,.90]
thresholds=np.unique(thresholds)
rows=[]
for t in thresholds:
    tp,fn,fp,tn=mylib.confusion(yte,p,t)
    m=mylib.classification_metrics(yte,p,t)
    cost=fp*4000+fn*180000
    rows.append([t,tp,fn,fp,tn,m["precision"],m["recall"],m["f1"],m["accuracy"],cost])
th=pd.DataFrame(rows,columns=["threshold","TP","FN","FP","TN","precision","recall","f1","accuracy","cost"])
chosen=float(th.loc[th.cost.idxmin(),"threshold"])
print("chosen",chosen,th.loc[th.cost.idxmin()])
fig,ax=plt.subplots(figsize=(7,5))
reglib.threshold_plot(ax,th.threshold,{
    "precision":th.precision,"recall":th.recall,"F1":th.f1,"accuracy":th.accuracy},chosen)
vizlib.save_fig(fig,HERE/"partE_threshold.png",
                note="Abdullah, roll 070 | false positive PKR 4,000; false negative PKR 180,000")
plt.close(fig)

# Post-outcome leak.
leaked=["meds_dispensed"]+features[:-1]
Xltr,nl=design_matrix(df.iloc[tr],leaked,["sex"],True,True)
Xlte,_=design_matrix(df.iloc[test],leaked,["sex"],True,True)
bl,_=mylib.logistic_irls(Xltr,ytr,tol=1e-10,max_iter=100)
pl=mylib.sigmoid(Xlte@bl)
print("leak",mylib.classification_metrics(yte,pl,.5),mylib.roc_auc(yte,pl)[2],
      bl[nl.index("meds_dispensed")])

(HERE/"partE_note.md").write_text(
    "# Abdullah — roll 070: Honest classification note\n\n"
    f"The test prevalence is {yte.mean():.6f}. Predicting clear for everybody "
    f"has accuracy {1-yte.mean():.6f}. The fitted model at 0.50 has accuracy "
    f"{metrics['accuracy']:.6f}, so it is worse than the do-nothing baseline.\n\n"
    f"AUC is {auc_trap:.8f}; trapezoid integration and concordant-pair counting "
    "give the same value because each pair contributes one unit of area in the "
    "ROC staircase.\n\n"
    f"The cost-sensitive threshold is {chosen:.2f}, using PKR 4,000 per false "
    "positive and PKR 180,000 per false negative. It minimizes the stated expected "
    "misclassification cost rather than maximizing accuracy.\n\n"
    "meds_dispensed is recorded after diagnosis. It is the same event written twice "
    "and would be unavailable at prediction time; deployment would therefore require "
    "a future/outcome-time field and would leak the answer.\n",
    encoding="utf-8")
