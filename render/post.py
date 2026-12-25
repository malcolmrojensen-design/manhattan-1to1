import sys,numpy as np,cv2
def go(src,dst,ex=1.,bl=.10,q=93):
    h=np.fromfile(src,np.int32,2);a=np.fromfile(src,np.float32,offset=8).reshape(h[1],h[0],3)*ex
    s=cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);b=np.maximum(s-.55,0);g=sum(cv2.GaussianBlur(b,(0,0),h[1]/k) for k in(700,240,90))
    a=a+cv2.resize(g,(int(h[0]),int(h[1])),interpolation=cv2.INTER_LINEAR)*bl
    a=(a*(2.51*a+.03))/(a*(2.43*a+.59)+.14);a=np.clip(a,0,1)**(1/2.2)
    l=a.mean(2,keepdims=True);a=np.clip(l+(a-l)*.98,0,1)
    o=(a*255+np.random.rand(*a.shape).astype(np.float32)*.8).clip(0,255).astype(np.uint8)[:,:,::-1]
    cv2.imwrite(dst,o,[cv2.IMWRITE_JPEG_QUALITY,q] if dst.endswith('jpg') else [])
if __name__=='__main__':go(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1.,float(sys.argv[4]) if len(sys.argv)>4 else .10)
