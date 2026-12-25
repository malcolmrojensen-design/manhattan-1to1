import zipfile,io,numpy as np
from PIL import Image
from blocks import B
z=zipfile.ZipFile(__import__('sys').argv[1]);N=set(z.namelist())
def T(n):
    p=f'assets/minecraft/textures/block/{n}.png'
    if p not in N:return None
    a=np.array(Image.open(io.BytesIO(z.read(p))).convert('RGBA'));return a[:16,:16] if a.shape[0]>=16 else None
al={'smooth_quartz':'quartz_block_bottom','smooth_sandstone':'sandstone_top','grass_block':'grass_block_side','water':'water_still','podzol':'podzol_side','dirt_path':'dirt_path_side','polished_blackstone_wall':'polished_blackstone','stone_brick_wall':'stone_bricks','barrel':'barrel_side','quartz_block':'quartz_block_side','dark_oak_slab':'dark_oak_planks','smooth_stone_slab':'smooth_stone','dark_oak_fence':'dark_oak_planks','waxed_cut_copper':'cut_copper','black_carpet':'black_wool','rail':'rail','ochre_froglight':'ochre_froglight_side','pearlescent_froglight':'pearlescent_froglight_side','verdant_froglight':'verdant_froglight_side'}
tp={'grass_block':'grass_block_top','podzol':'podzol_top','dirt_path':'dirt_path_top','oak_log':'oak_log_top'}
out=np.zeros((len(B),2,16,16,4),np.uint8);miss=[]
for i,b in enumerate(B):
    n=b.split('[')[0]
    if i==0:continue
    s=T(al.get(n,n));t=T(tp.get(n,al.get(n,n)))
    if s is None:miss.append(n);s=np.full((16,16,4),200,np.uint8)
    if t is None:t=s
    s=s.astype(float);t=t.astype(float)
    if n=='grass_block':t[...,:3]*=np.array([.57,.74,.35]);
    if n=='short_grass':s[...,:3]*=np.array([.57,.74,.35])
    if n in('oak_leaves','dark_oak_leaves'):s[...,:3]*=np.array([.47,.67,.18]);t=s
    if n=='birch_leaves':s[...,:3]*=np.array([.5,.65,.33]);t=s
    if n=='spruce_leaves':s[...,:3]*=np.array([.38,.6,.38]);t=s
    if n=='water':s[...,:3]*=np.array([.25,.46,.89]);t=s
    out[i,0]=s.clip(0,255);out[i,1]=t.clip(0,255)
out.tofile('tex.bin');print('saknas',miss)
