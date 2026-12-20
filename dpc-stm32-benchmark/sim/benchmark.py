"""DPC vs PID vs MPC benchmark on a simulated DC motor speed loop.
Honest labelling: simulation results only until measured on STM32 target.
"""
import numpy as np, csv, os
rng=np.random.default_rng(7)
DT=0.01; T=300; REF=80.0
# DC motor speed: dy/dt = -a*y + b*u + disturbance, u in [0,12]V
a,b=2.0,18.0
def step(y,u,d=0.0): return y+DT*(-a*y+b*np.clip(u,0,12)+d)
def run(ctrl):
    y=0.0; ys=[]; us=[]; integ=0.0; prev=0.0
    for k in range(T):
        d=-30.0 if k>=180 else 0.0  # load disturbance
        u,integ,prev=ctrl(y,integ,prev,k)
        y=step(y,u,d); ys.append(y); us.append(u)
    ys=np.array(ys)
    rmse=float(np.sqrt(np.mean((ys-REF)**2)))
    settle=next((i*DT for i in range(180) if np.all(np.abs(ys[i:180]-REF)<5)), float('nan'))
    over=float(max(0,ys.max()-REF))
    return ys,rmse,settle,over
def pid(y,integ,prev,k):
    e=REF-y; integ+=e*DT; u=0.08*e+0.25*integ+0.002*(e-prev)/DT
    return float(np.clip(u,0,12)),integ,e
# MPC: brute-force constant-u horizon search (teaching version)
def mpc_u(y):
    best=(1e18,0)
    for u in np.linspace(0,12,49):
        yy=y; cost=0
        for h in range(30):
            yy=step(yy,u); cost+=(yy-REF)**2+0.01*u*u
        if cost<best[0]: best=(cost,u)
    return best[1]
def mpc(y,integ,prev,k): return float(mpc_u(y)),integ,prev
# DPC: MLP trained to imitate MPC policy y -> u
ys_train=np.linspace(0,160,400); us_train=np.array([mpc_u(y) for y in ys_train])
X=(ys_train/160).reshape(-1,1); Y=(us_train/12).reshape(-1,1)
W1=rng.normal(0,1,(1,16)); b1=np.zeros(16); W2=rng.normal(0,0.5,(16,1)); b2=np.zeros(1)
for epoch in range(3000):
    h=np.tanh(X@W1+b1); out=h@W2+b2; err=out-Y
    g=2*err/len(X); gW2=h.T@g; gb2=g.sum(0); gh=(g@W2.T)*(1-h**2); gW1=X.T@gh; gb1=gh.sum(0)
    W1-=0.05*gW1; b1-=0.05*gb1; W2-=0.05*gW2; b2-=0.05*gb2
def dpc(y,integ,prev,k):
    h=np.tanh((y/160)*W1[0]+b1); u=float(np.clip((h@W2+b2)[0]*12,0,12))
    return u,integ,prev
os.makedirs('../results',exist_ok=True)
rows=[]
for name,ctrl in [('PID',pid),('MPC',mpc),('DPC',dpc)]:
    ys,rmse,settle,over=run(ctrl); rows.append([name,round(rmse,2),round(settle,2),round(over,2)])
    np.savetxt(f'../results/{name.lower()}_response.csv',ys,delimiter=',')
    print(name,rows[-1])
with open('../results/simulation_results.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['controller','rmse_rpm','settling_s','overshoot_rpm']); w.writerows(rows)
np.savez('../sim/dpc_weights.npz',W1=W1,b1=b1,W2=W2,b2=b2)
print('weights saved; simulation only, target measurement pending')
