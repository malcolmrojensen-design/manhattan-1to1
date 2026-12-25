import numpy as np,ctypes
X0,X1,Z0,Z1=-3584,4096,-16384,8704;W,H=X1-X0,Z1-Z0
L=ctypes.CDLL('./rast.so');D=ctypes.c_double;I=ctypes.c_int64
def ptr(a):return a.ctypes.data_as(ctypes.c_void_p)
def rr(rings):
    xs=np.concatenate([np.asarray(r[0],float) for r in rings]);zs=np.concatenate([np.asarray(r[1],float) for r in rings])
    return xs,zs,np.cumsum([0]+[len(r[0]) for r in rings]).astype(np.int64)
def fill(fn,g,rings,v,extra):
    xs,zs,ro=rr(rings)
    fn(ptr(g),I(W),I(H),D(X0),D(Z0),ptr(xs),ptr(zs),I(len(xs)),ptr(ro),len(rings),v,ptr(extra) if isinstance(extra,np.ndarray) else extra)
def line(g,pr,x,z,hw,v,prio,allow=None):
    x=np.ascontiguousarray(x,float);z=np.ascontiguousarray(z,float)
    L.line_u8(ptr(g),ptr(pr),I(W),I(H),D(X0),D(Z0),ptr(x),ptr(z),I(len(x)),D(hw),int(v),int(prio),ptr(allow) if allow is not None else None)
