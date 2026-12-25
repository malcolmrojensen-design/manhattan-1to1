import re,struct
from blocks import B
s=open('../src/blocks.h').read()
def nb(b):
    m=re.match(r'(\w+)(?:\[(.*)\])?',b);S=lambda t:struct.pack('>H',len(t))+t.encode()
    o=b'\x08'+S('id')+S('minecraft:'+m[1])
    if m[2]:
        o+=b'\x0a'+S('properties')
        for kv in m[2].split(','):k,v=kv.split('=');o+=b'\x08'+S(k)+S(v)
        o+=b'\0'
    return o+b'\0'
def c(x):return 'std::string("'+''.join('\\x%02x""'%q for q in x)+'",%d)'%len(x)
old=s[s.index('PALN[]={')+8:s.index('};',s.index('PALN[]={'))]
new=[c(nb(b)) for b in B]
print('gamla lika:',old.replace(' ','')==','.join(new[:119]).replace(' ',''))
s=s.replace('NB=119','NB=%d'%len(B)).replace(old,','.join(new))
if 'B_GLOWSTONE' not in s:s+='#define B_GLOWSTONE 119\n#define B_SHROOMLIGHT 120\n'
open('../src/blocks.h','w').write(s)
