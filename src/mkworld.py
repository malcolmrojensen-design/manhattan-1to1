import json,os,sys,shutil,numpy as np
import nbt

out=sys.argv[1];D=5023
os.makedirs(out+'/data/minecraft',exist_ok=True);os.makedirs(out+'/dimensions/minecraft/overworld/region',exist_ok=True)
gy=np.load('f_gy.npy',mmap_mode='r');sf=np.load('f_surf.npy',mmap_mode='r');b=np.load('f_bid.npy',mmap_mode='r')
P=np.fromfile('props.bin',np.int32).reshape(-1,5)
x0,z0=-502,-880;best=None       # Times Square, gatan
near=P[(abs(P[:,0]-x0)<60)&(abs(P[:,1]-z0)<60)][:,:2]
for x in range(x0-40,x0+40):
    for z in range(z0-40,z0+40):
        if sf[z+16384,x+3584] in(2,3,5,6) and b[z+16384,x+3584]==0 and (np.abs(near-[x,z]).max(1)>5).all():
            d=abs(x-x0)+abs(z-z0)
            if best is None or d<best[0]:best=(d,x,z)
_,sx,sz=best;sy=int(gy[sz+16384,sx+3584])+1;print('spawn',sx,sy,sz)
I,S,Bt,Lg,F,Db=lambda v:(3,v),lambda v:(8,v),lambda v:(1,v),lambda v:(4,v),lambda v:(5,v),lambda v:(6,v);C=lambda **k:(10,k);LS=lambda v:(9,(8,v));Lc=lambda v:(9,(10,v))
def w(p,d):
    os.makedirs(os.path.dirname(out+'/'+p),exist_ok=True);open(out+'/'+p,'wb').write(nbt.wr(d))
def sd(n,d):w(f'data/minecraft/{n}.dat',{'data':(10,d),'DataVersion':I(D)})
w('level.dat',{'Data':(10,{'difficulty_settings':C(difficulty=S('peaceful'),hardcore=Bt(0),locked=Bt(0)),'Time':Lg(0),'version_history':(9,(3,[D])),'GameType':I(1),'ServerBrands':LS(['vanilla']),'version':I(19133),
 'LastPlayed':Lg(1798230000000),'spawn':C(pos=(11,[sx,sy,sz]),pitch=F(0.),yaw=F(180.),dimension=S('minecraft:overworld')),'Version':C(Snapshot=Bt(0),Series=S('main'),Id=I(D),Name=S('26.3')),
 'LevelName':S('Manhattan 1:1'),'initialized':Bt(1),'WasModded':Bt(0),'DataVersion':I(D),'allowCommands':Bt(1),'enabled_features':LS(['minecraft:vanilla']),'DataPacks':C(Enabled=LS(['vanilla','file/manhattan']),Disabled=(9,(0,[])))})})
HERE=os.path.dirname(os.path.abspath(__file__));ref={k:tuple(v) for k,v in json.load(open(HERE+'/game_rules.json')).items()}
for k,v in dict(spawn_monsters=0,spawn_mobs=0,spawn_phantoms=0,spawn_patrols=0,spawn_wandering_traders=0,spawn_wardens=0,raids=0,advance_weather=0,respawn_radius=0,fire_spread_radius_around_player=0).items():
    k='minecraft:'+k;ref[k]=(ref[k][0],v)
sd('game_rules',ref);sd('weather',{'rain_time':I(0),'raining':Bt(0),'thundering':Bt(0),'thunder_time':I(0),'clear_weather_time':I(1000000)})
sd('world_clocks',{'minecraft:overworld':C(total_ticks=Lg(2000)),'minecraft:the_end':C(total_ticks=Lg(0))})
fl=lambda biome,ls:C(settings=C(features=Bt(0),lakes=Bt(0),biome=S(biome),structure_overrides=LS([]),layers=Lc([{'block':S('minecraft:'+a),'height':I(h)} for a,h in ls])),type=S('minecraft:flat'))
noise=lambda st,bs:C(type=S('minecraft:noise'),settings=S(st),biome_source=bs)
sd('world_gen_settings',{'bonus_chest':Bt(0),'seed':Lg(1626),'generate_structures':Bt(0),'dimensions':(10,{
 'minecraft:overworld':C(type=S('minecraft:overworld'),generator=fl('minecraft:plains',[('bedrock',1),('stone',30),('gravel',4),('water',12)])),
 'minecraft:the_nether':C(type=S('minecraft:the_nether'),generator=noise('minecraft:nether',C(type=S('minecraft:multi_noise'),preset=S('minecraft:nether')))),
 'minecraft:the_end':C(type=S('minecraft:the_end'),generator=noise('minecraft:end',C(type=S('minecraft:the_end'))))})})
shutil.copytree(HERE+'/../datapack',out+'/datapacks/manhattan',dirs_exist_ok=True)
shutil.copy(HERE+'/../images/icon.png',out+'/icon.png')
