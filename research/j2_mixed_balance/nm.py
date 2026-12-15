import numpy as np
class R: pass
def minimize(f,x0,method=None,options=None,scale=None):
    x0=np.array(x0,float); n=len(x0)
    maxiter=(options or {}).get("maxiter",4000)
    sim=[x0]
    for i in range(n):
        y=x0.copy(); y[i]=y[i]+ (0.1*abs(y[i]) if abs(y[i])>1e-6 else 0.2); sim.append(y)
    sim=np.array(sim); fs=np.array([f(x) for x in sim])
    for it in range(maxiter):
        o=np.argsort(fs); sim,fs=sim[o],fs[o]
        if abs(fs[-1]-fs[0])<1e-7 and np.abs(sim[-1]-sim[0]).max()<1e-7: break
        c=sim[:-1].mean(0); xr=c+(c-sim[-1]); fr=f(xr)
        if fr<fs[0]:
            xe=c+2*(c-sim[-1]); fe=f(xe)
            if fe<fr: sim[-1],fs[-1]=xe,fe
            else: sim[-1],fs[-1]=xr,fr
        elif fr<fs[-2]: sim[-1],fs[-1]=xr,fr
        else:
            xc=c+0.5*(sim[-1]-c); fc=f(xc)
            if fc<fs[-1]: sim[-1],fs[-1]=xc,fc
            else:
                sim[1:]=sim[0]+0.5*(sim[1:]-sim[0]); fs[1:]=[f(x) for x in sim[1:]]
    o=np.argsort(fs); r=R(); r.x=sim[o[0]]; r.fun=fs[o[0]]; return r
