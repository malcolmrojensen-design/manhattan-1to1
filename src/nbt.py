import struct,gzip
def rd(b):
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    p=[0]
    def g(f):
        n=struct.calcsize('>'+f);v=struct.unpack_from('>'+f,b,p[0])[0];p[0]+=n;return v
    def s():
        n=g('H');v=b[p[0]:p[0]+n].decode();p[0]+=n;return v
    def pay(t):
        if t<=6:return (t,g(' bhiqfd'[t]))
        if t==7:n=g('i');v=list(b[p[0]:p[0]+n]);p[0]+=n;return(7,v)
        if t==8:return(8,s())
        if t==9:
            u=g('b');return(9,(u,[pay(u)[1] for _ in range(g('i'))]))
        if t==10:
            d={}
            while True:
                u=g('b')
                if not u:return(10,d)
                k=s();d[k]=pay(u)
        return(t,[g('i' if t==11 else 'q') for _ in range(g('i'))])
    t=g('b');s();return pay(t)
def wr(root,z=True):
    S=lambda t:struct.pack('>H',len(t.encode()))+t.encode()
    def pay(t,v):
        if t<=6:return struct.pack('>'+' bhiqfd'[t],v)
        if t==8:return S(v)
        if t==9:return struct.pack('>bi',v[0],len(v[1]))+b''.join(pay(v[0],x) for x in v[1])
        if t==10:return b''.join(bytes([u])+S(k)+pay(u,x) for k,(u,x) in v.items())+b'\0'
        return struct.pack('>i',len(v))+b''.join(struct.pack('>i' if t==11 else '>q',x) for x in v)
    b=b'\x0a\0\0'+pay(10,root);return gzip.compress(b) if z else b
