import sys,os,math,random,time
ROOT=os.environ.get('EROOT','/root/elev'); sys.path.insert(0,ROOT)
import bpy, lib, ppl, bld2
from lib import *
from ppl import human
from bld2 import *
import scenes as v1
OUT=os.environ.get('OUT',ROOT+'/o8'); TEST='TEST' in os.environ; GPU='GPU' in os.environ
FPS=24
# ---- make the first-version machines use the detailed materials and parts
v1.M=MM; v1.car=lambda d,z,people=True:car2(d,z,people)[0]; v1.cwt=lambda d,z,x=1.18,y=1.4:cwt2(d,z,x,y)
v1.shaft_rails=lambda a,b,d:rails2(a,b,d)
def gpu():
    s=bpy.context.scene
    if not GPU: return
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for x in p.devices: x.use=(x.type=='OPTIX')
    s.cycles.device='GPU'; s.cycles.denoiser='OPTIX'
def fin(spp=48,exp=.25,bounce=6):
    s=bpy.context.scene; c=s.cycles; c.max_bounces=bounce; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=5; c.samples=spp if GPU else 10; c.adaptive_threshold=.02 if GPU else .1; s.view_settings.exposure=exp; s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; gpu()
def shot(name,frames,upd,res=(1920,1080),border=None,mb=False):
    if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): return
    s=bpy.context.scene; os.makedirs(f'{OUT}/{name}',exist_ok=True); fr=list(frames)
    s.render.resolution_x,s.render.resolution_y=(2880,1620) if res==(1920,1080) else res
    if TEST:
        s.render.resolution_percentage=int(os.environ.get('PCT','40'))*1920//res[0] if res[0]>=1920 else 40; k=os.environ['TEST']; fr=[fr[0],fr[len(fr)//2],fr[-1]] if k=='3' and len(fr)>2 else [fr[-1] if k=='1' else fr[0]]
    s.render.use_motion_blur=mb; s.render.motion_blur_shutter=.5
    if border: s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x=border[0],border[2]; s.render.border_min_y,s.render.border_max_y=1-border[3],1-border[1]
    else: s.render.use_border=False
    t0=time.time()
    for f in fr:
        p=f'{OUT}/{name}/{f:04d}.jpg'
        if os.path.exists(p) and not TEST: continue
        upd(f); s.render.filepath=p; bpy.ops.render.render(write_still=True)
    print('SHOT',name,len(fr),round(time.time()-t0,1),flush=True)
def kf(o,vals,path='location',idx=2): v1.kf(o,vals,path,idx)
def E(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def setf(f): bpy.context.scene.frame_set(int(f))
def pp(f,n): f%=2*n; return f if f<=n else 2*n-f
def bone(arm,part): 
    return next((b for b in arm.pose.bones if b.name.endswith(part)),None)
def track(arm,part,tgt,inf):
    e_=arm.parent; arm=bpy.data.objects.get(e_['src'],arm) if e_ and 'src' in e_ else arm   # move the source skeleton, so face and hands follow
    b=bone(arm,part); c=b.constraints.new('DAMPED_TRACK'); c.target=tgt; c.track_axis='TRACK_X'; c.influence=inf; return c
def skyw(hor,top,st=1.0,z0=-.05,z1=.45):
    w=bpy.context.scene.world; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=z0; r.inputs[2].default_value=z1; nt.links.new(sp.outputs[2],r.inputs[0]); q=nt.nodes.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].color=(*hor,1); q.color_ramp.elements[1].color=(*top,1); q.color_ramp.interpolation='EASE'; nt.links.new(r.outputs[0],q.inputs[0]); nt.links.new(q.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=st
def lights_wide():
    o=box(0,-14.5,2,40,.02,26,mat('lobbyrefl',(.05,.07,.10),.9,emit=1.6)); o.visible_shadow=False; o.visible_diffuse=False
    A=[area((-8,-9,7),(0,1,0),950,5,(.70,.82,1)),area((8,-9,1.5),(0,1,0),520,5,(1,.82,.62))]
    for a in A: a.visible_glossy=False
    return A
def ropes_on(c_top_z,parent=None,x0=CX,L=30):
    return [strand(x0+r,1.4,0,L,.0135,MATS['rope'],parent) for r in ROPX2]
MATS={}
def look_up(H,amt=.55):
    cs=[]
    for e,arm,ms in H:
        t=empty((0,1.2,3.2),'up'); t.parent=e; cs.append(track(arm,' Head',t,0.0)); 
    return cs
def floaty(H):
    random.seed(5); R_=[]
    for i,(e,arm,ms) in enumerate(H):
        for sd,x in((' L UpperArm',.9),(' R UpperArm',-.9)):
            t=empty((x*1.0,-.5,1.75+random.uniform(-.25,.25)),'a'); t.parent=e; track(arm,sd,t,.46)
        for sd,x in((' L Thigh',.35),(' R Thigh',-.35)):
            t=empty((x,-.55,.15+random.uniform(-.1,.3)),'l'); t.parent=e; track(arm,sd,t,.55)
        R_.append((e,e.location.copy(),random.uniform(.16,.34),random.uniform(-.2,.2)))
    return R_
# =================================================================== WIDE BUILDING FAMILY
def s_wide():
    d,P=wide2(16,True); MATS.update(d); fin(); s=bpy.context.scene
    c,H=car2(d,.55); w=cwt2(d,-2.6); ro=[strand(CX+r,1.4,0,16,.0135,d['rope']) for r in ROPX2]; wr=[strand(1.18+r*.6,1.4,0,16,.0115,d['rope']) for r in ROPX2]; strand(CX-1.33,1.15,-7,8,.009,d['rope'])
    lights_wide(); up=look_up(H); cam=camera((1.15,-11.6,1.35),(0,1.4,.45),32)
    def z(v): c.location.z=v; w.location.z=-2.05-v; [setattr(r.location,'z',v+3.1) for r in ro]; [setattr(r.location,'z',w.location.z+2.15) for r in wr]
    A0,A1=Vector((-.42,-3.35,1.45)),Vector((1.15,-11.6,1.35)); T0,T1=Vector((-.5,1.4,1.62)),Vector((0,1.4,.45))
    def cm(u,shake=0,f=0): cam.location=A0.lerp(A1,u); cam.data.lens=30+2*u; look(cam,T0.lerp(T1,u)); cam.location.x+=shake*math.sin(f*2.1); cam.location.z+=shake*math.cos(f*2.7)
    def inside(f): z(.0+ .004*0); cm(0); [setattr(x,'influence',0) for x in up]; setf(f+1)
    shot('car_idle',range(0,97),inside)
    def snap(f):
        z(0); q=E(f/16); [setattr(x,'influence',.5*q) for x in up]; k=.05*math.exp(-f/9); cm(0,k,f); setf(97+f)
        L=[o for o in bpy.data.objects if o.type=='LIGHT' and o.parent is c]
        for o in L:
            if 'e0' not in o: o['e0']=o.data.energy
            o.data.energy=o['e0']*(.12 if f in(2,3,4,8,9,14) else 1)
    shot('car_snap',range(0,49),snap)
    for o in bpy.data.objects:
        if 'e0' in o: o.data.energy=o['e0']
    def out(f): z(.55*E(f/119)); q=1-E(f/60); [setattr(x,'influence',.5*q) for x in up]; cm(E(f/119)); setf(146+f)
    shot('pull_out',range(0,120),out)
    def ride(f): z(.55+.9*math.sin(math.pi*f/144)**2*1.0); [setattr(x,'influence',0) for x in up]; cm(1); setf(1+f)
    shot('wide_ride',range(0,145,1),ride)
    # empty car floats up
    for e,arm,ms in H:
        for m in ms: m.hide_render=True
    def emp(f): z(-.9+2.6*E(f/84)); cm(1); setf(1+f)
    shot('wide_empty',range(0,85),emp)
    for e,arm,ms in H:
        for m in ms: m.hide_render=False
    # fall out of frame
    for r in ro+wr: r.hide_render=True
    nb=[wire([(CX+q+.05*math.sin(i*.6+q*40)*(i/9)**1.5,1.4-.02*i,3.1+i*.09) for i in range(10)],.012,d['rope'],c) for q in ROPX2]
    def fall(f):
        for q in(f-1,f+1):
            pass
        g=lambda x: .9-(4.9*(max(0,x)/24)**2); kf(c,[(f-1,g(f-1)),(f,g(f)),(f+1,g(f+1))]); kf(w,[(f-1,-2.05+.02-4.9*(max(0,f-2)/24)**2),(f,-2.05-4.9*(max(0,f-1)/24)**2),(f+1,-2.05-4.9*(f/24)**2)]); cm(1); setf(f)
    shot('wide_fall',range(0,32),fall,mb=True)
    c.animation_data_clear(); w.animation_data_clear(); w.location.z=-20
    def stopd(f): c.location.z=-2.35; cm(1); [setattr(x,'influence',0) for x in up]; setf(1+f)
    shot('wide_stopped',range(0,73),stopd)
    # blackout: everything off, emergency light in the car
    for r in ro+wr: r.hide_render=False
    for r in nb: r.hide_render=True
    for o in bpy.data.objects:
        if o.type=='LIGHT':
            if o.parent is c: o.data.energy*=.10; o.data.color=(1,.35,.2)
            elif o.data.type=='AREA': o.data.energy*=.10
            else: o.data.energy*=.012
    for n in('warmL','dayL','shade','scrn'):
        m=bpy.data.materials.get(n)
        if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value*=.02
    s.view_settings.exposure=.9
    def dark(f): z(-1.55); cm(1); setf(1+f)
    shot('wide_dark',range(0,73),dark)
def s_drop():
    s=reset(16); world((.012,.018,.032),1); d=MM(); MATS.update(d); z0=-4*FH
    root=empty((0,0,0),'root'); before=set(bpy.data.objects); shell(z0,8,d)
    pre=set(bpy.data.objects)
    for i in range(2): slab(i*FH,d)
    room('office',1,0,d,False); room('lobby',-1,0,d,False); room('lounge',1,FH,d,False); room('kitchen',-1,FH,d,False)
    bpy.context.view_layer.update(); src=[o for o in bpy.data.objects if o not in pre]
    for k in(-2,-1,1):      # the same two floors again, sharing the meshes
        mp={}
        for o in src: q=o.copy(); bpy.context.collection.objects.link(q); mp[o]=q
        for o,q in mp.items():
            if o.parent in mp: q.parent=mp[o.parent]
            else: q.location.z+=k*2*FH
    rails2(z0,z0+8*FH,d)
    for o in list(bpy.data.objects):
        if o not in before and o.parent is None: o.parent=root
    c,H=car2(d,0); lights_wide(); fin(32,.35); R_=floaty(H); up=look_up(H)
    [wire([(CX+q+.09*math.sin(i*.6+q*40)*(i/9),1.4-.03*i,3.1+i*.11) for i in range(10)],.012,d['rope'],c) for q in ROPX2]
    cam=camera((.35,-6.9,1.75),(-.35,1.4,1.45),30)
    N=12; step=2*FH/N
    def fl(f):
        for i,(e,l,h,r) in enumerate(R_): e.location=(l.x,l.y,l.z+h+.05*math.sin(f*math.tau/48+i*2)); e.rotation_euler[1]=r+.06*math.sin(f*math.tau/48+i); 
    def dr(f): fl(f); kf(root,[(f-1,((f-1)%N)*step if f%N else -step),(f,(f%N)*step),(f+1,(f%N+1)*step)]); setf(f)
    shot('drop_track',range(0,48),dr,mb=True)
    cam.location=(-.42,-2.6,1.55); cam.data.lens=27; look(cam,(-.5,1.4,1.5))
    shot('drop_inside',range(0,48),dr,mb=True)
# =================================================================== ROPES
def s_ropes():
    d,full,brk=v1.roproom(16); fin(64,.1)
    st=lambda n:shot(n,[0],lambda f:None,(3200,1800))
    for k in range(7):
        for i,j in enumerate([2,4,0,5,1,3]):
            b=i<k; full[j].hide_render=b
            for z in brk[j]: z.hide_render=not b
        st('rope_cut%d'%k)
    for i in range(6):
        full[i].hide_render=(i!=2)
        for z in brk[i]: z.hide_render=True
    st('rope_one')
def s_strand():
    s=reset(16); world((.05,.065,.09),1); d=MM(); MATS.update(d); fin(48,.15)
    # a single rope, cut and opened: 6 strands x 19 wires
    G=[]; m=nodes('wireb',lambda n,b:brushed(n,b,(.72,.74,.78),.18)); core=mat('core',(.45,.3,.12),.9)
    r=.055; offs=[(0,0)]+[(2*r*math.cos(i*math.pi/3),2*r*math.sin(i*math.pi/3)) for i in range(6)]+[(4*r*math.cos(i*math.pi/6+.0)*(.98 if i%2 else 1),4*r*math.sin(i*math.pi/6)*(.98 if i%2 else 1)) for i in range(12)]
    objs=[]
    for j in range(7):
        for w_,(ox,oy) in enumerate(offs if j else [(0,0)]):
            cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*.97 if j else .24; cu.bevel_resolution=4; cu.use_fill_caps=True
            sp=cu.splines.new('POLY'); sp.points.add(90); sp.use_smooth=True; o=bpy.data.objects.new('w',cu); bpy.context.collection.objects.link(o); cu.materials.append(m if j else core); objs.append((o,j,ox,oy,w_))
    def shape(u,brk=0):
        for o,j,ox,oy,w_ in objs:
            sp=o.data.splines[0]
            for i in range(91):
                t=i/90; x=-4.2+6.6*t; open_=u*max(0,(t-.52)/.48)**1.6
                if j: a=j*math.pi/3+x*.85*(1-.55*open_); R_=.56+1.5*open_; q=x*1.9+j; cx,cz=R_*math.cos(a),R_*math.sin(a); wx,wz=ox*math.cos(q)-oy*math.sin(q),ox*math.sin(q)+oy*math.cos(q); sprd=1+1.25*open_; yy,zz=cx+wx*sprd,cz+wz*sprd
                else: yy=zz=0
                if brk and j==2 and w_==9 and t>.36: 
                    k=brk*(t-.36)*3.2; zz+=k*1.1; yy-=k*.9
                sp.points[i].co=(x,yy,zz,1)
    cam=camera((6.6,-9.6,3.6),(-.1,0,.0),42,12,4); box(0,3.6,0,30,.2,20,d['conc'])
    area((-1,-6,6),(0,0,0),1100,3,(1,.93,.82)); area((7,-2,-2),(1,0,0),700,2.4,(.55,.75,1)); area((6.5,-5,4),(2,0,0),420,1.4)
    def f1(f): shape(E(f/100)); cam.location=(6.6-1.0*E(f/119),-9.6+.9*E(f/119),3.6-.6*E(f/119)); look(cam,(.2,0,.0)); setf(f)
    shot('strand_open',range(0,120),f1)
    def f2(f): shape(1,E(f/20)*(1+.12*math.exp(-f/10)*math.sin(f*1.3))); setf(f)
    shot('strand_break',range(0,40),f2)
# =================================================================== COUNTERWEIGHT + MACHINE
def machine(d,x,y,z,brake=True):
    """gearless machine: motor, grooved sheave, drum with two spring arms. axis along Y. returns wheel empty and arm empties"""
    wh=empty((x,y,z),'wh'); R0=.62
    cyl((0,-.30,0),R0,.34,d['steel'],'Y',96,.012,wh); cyl((0,-.30,0),R0+.045,.03,d['steel'],'Y',96,.006,wh); cyl((0,-.12,0),R0+.045,.03,d['steel'],'Y',96,.006,wh); cyl((0,-.48,0),R0+.045,.03,d['steel'],'Y',96,.006,wh)
    for q in range(6): cyl((.36*math.cos(q*math.pi/3),-.485,.36*math.sin(q*math.pi/3)),.105,.03,mat('hole',(.015,.018,.022),.8),'Y',32,0,wh)
    cyl((0,-.52,0),.15,.1,d['grey'],'Y',48,.015,wh)
    for q in range(8): cyl((.105*math.cos(q*math.pi/4),-.575,.105*math.sin(q*math.pi/4)),.016,.02,d['steel'],'Y',6,.002,wh)
    # drum
    cyl((0,.08,0),.72,.2,d['steelh'],'Y',96,.012,wh)
    for q in range(12): cyl((.6*math.cos(q*math.pi/6),-.028,.6*math.sin(q*math.pi/6)),.02,.02,d['steel'],'Y',6,.002,wh)
    # motor body
    cyl((x,y+.62,z),.66,.75,d['blue'],'Y',64,.03)
    for q in range(28): 
        a=q*math.tau/28; o=box(x+.68*math.cos(a),y+.62,z+.68*math.sin(a),.07,.68,.018,d['blue'],.004); o.rotation_euler[1]=-a
    cyl((x,y+1.02,z),.5,.1,d['grey'],'Y',64,.02); box(x,y+.62,z-.86,1.3,.9,.12,d['grey'],.012); box(x+.45,y+.55,z+.76,.36,.4,.2,d['grey'],.02)
    ar=[]
    for s in(-1,1):
        p=empty((x+s*.98,y+.08,z-.82),'arm'); box(0,0,.78,.13,.17,1.75,d['yel'],.015,p); box(-s*.155,0,.82,.18,.18,.62,d['red'],.012,p); box(-s*.24,0,.82,.03,.18,.62,mat('lining',(.07,.06,.05),.95),.004,p); cyl((0,-.1,0),.075,.24,d['chrome'],'Y',32,.01,p); ar.append((s,p))
    box(x,y+.08,z-.86,2.3,.3,.1,d['grey'],.01)
    # spring rod on top + coil
    cyl((x,y+.08,z+.84),.024,2.7,d['chrome'],'X',24); spr=[]
    for s in(-1,1):
        o=wire([(s*(.0+i*.0022),.085*math.cos(i*.33),.085*math.sin(i*.33)) for i in range(120)],.014,d['steel']); o.location=(x+s*1.06,y+.08,z+.84); spr.append((s,o)); cyl((x+s*1.34,y+.08,z+.84),.11,.03,d['steel'],'X',32,.004)
    co=box(x,y+.08,z+.84,.62,.3,.3,d['grey'],.02); box(x,y-.075,z+.84,.4,.006,.12,mat('coilL',(.1,.9,.3),.4,emit=4),.004)
    return wh,ar,spr
def arms(ar,spr,u):   # u=1 open, 0 clamped
    for s,p in ar: p.rotation_euler[1]=s*R(3.1)*u
    for s,o in spr: o.scale.x=1-.20*u
def mroom(d,z):
    box(0,2.0,z-1.0,9,4.2,.2,d['conc']); box(0,-.11,z-1.0,9,.03,.2,d['cut']); box(0,3.9,z+1.2,9,.2,4.6,d['conc'])
    for i in range(3): box(-3.2+i*.92,3.55,z+.15,.88,.45,2.0,d['grey'],.015); [cyl((-3.45+i*.92+q*.12,3.31,z+.8),.018,.02,mat('led%d'%(q%2),[(.1,1,.3),(1,.6,.05)][q%2],.4,emit=6),'Y',16) for q in range(5)]; box(-3.2+i*.92,3.318,z+.3,.5,.01,.3,d['black'],.004)
    box(2.9,3.6,z-.1,.9,.4,1.5,d['red'],.02)
    for q in range(5): cyl((3.6,3.7,z-.6+q*.02),.02,3,d['galv'],'Z') if q<1 else None
    ducts(-4.4,4.4,z+2.35,d,2.6)
def s_brake():
    s=reset(16); world((.02,.028,.045),1); d=MM(); MATS.update(d); fin(48,.2); wh,ar,spr=machine(d,0,1.2,0); mroom(d,0)
    for j in range(6):
        y=1.2-.30-.12+j*.048; 
        for sx in(-1,1): strand(sx*.635,y,-3,0,.017,d['rope'])
        wire([(.635*math.cos(math.pi*i/40),y,.635*math.sin(math.pi*i/40)) for i in range(41)],.017,d['rope'])
    cam=camera((-1.5,-4.1,.75),(0,1.2,-.02),40,5.4,3.5); area((-3,-3,3),(0,1,0),420,2,(1,.92,.8)); area((3.5,-2.5,1),(0,1,0),240,1.8,(.6,.78,1)); point((0,2.6,1.9),60,(1,.85,.65),.2)
    def spin(f): arms(ar,spr,1); wh.rotation_euler[1]=f*math.tau/6/20; setf(f)
    shot('brake_spin',range(0,20),spin)
    lm=bpy.data.materials['coilL'].node_tree.nodes['Principled BSDF']
    def cl(f):
        u=1-E((f-3)/6); arms(ar,spr,u+(.10*math.exp(-(f-9)/3)*math.sin(f*2) if f>9 else 0)); wh.rotation_euler[1]=(math.tau/120)*(f if f<6 else 6+5*(1-math.exp(-(f-6)/4))); lm.inputs['Emission Strength'].default_value=4 if f<3 else .05; setf(f)
    shot('brake_close',range(0,40),cl)
    def op(f): lm.inputs['Emission Strength'].default_value=4; arms(ar,spr,E(f/14)); setf(f)
    shot('brake_open',range(0,24),op)
def s_cw():
    s=reset(16); world((.02,.028,.045),1); d=MM(); MATS.update(d); fin(48,.3)
    # tall slim shaft with machine on top
    H0,H1=-5.2,5.4
    for sx in(-1,1): box(sx*(HS-.11),1.53,(H0+H1)/2,.22,3,H1-H0,d['conc']); box(sx*(HS-.11),.015,(H0+H1)/2,.22,.03,H1-H0,d['cut'])
    box(0,3.06,(H0+H1)/2,2*HS,.14,H1-H0,d['conc']); rails2(H0,H1-.2,d)
    box(-1.62,1.5,H1+.1,.65,3.1,.2,d['conc']); box(1.62,1.5,H1+.1,.65,3.1,.2,d['conc']); wx=(CX+1.18)/2; wh,ar,spr=machine(d,wx,1.7,H1+1.15); wh.scale=(1.355,1,1.355); arms(ar,spr,1)
    for sx in(-1,1): 
        for o in[box(wx+sx*1.55,1.8,H1+.32,.18,2.2,.24,d['grey'],.01)]: pass
    c,H=car2(d,0); w=cwt2(d,0); ro=[strand(CX+(r*.0),1.28+r*.6,0,14,.0135,d['rope']) for r in ROPX2]; wr=[strand(1.18,1.28+r*.6,0,14,.0135,d['rope']) for r in ROPX2]
    top=H1+1.15
    for r in ROPX2: wire([(wx+.84*math.cos(math.pi*i/48),1.28+r*.6,top+.84*math.sin(math.pi*i/48)) for i in range(49)],.0135,d['rope'])
    for sx in(-1,1): box(sx*9,3.1,1,14.2,.1,26,nodes('brk2',brick))
    area((-7,-10,8),(0,1,2),2300,5,(.75,.85,1)); area((8,-10,0),(0,1,0),1300,5,(1,.83,.63))
    for z in(-4,-.5,3): point((1.0,.4,z),16,(.85,.92,1),.15)
    cam=camera((1.3,-21.5,2.6),(.1,1.4,1.15),36)
    def z(v,k=0): 
        c.location.z=v; w.location.z=-1.1-v; wh.rotation_euler[1]=(v)/.84
        for r in ro: r.location.z=v+3.05; r.scale.z=(top-v-3.05)/14
        for r in wr: r.location.z=w.location.z+2.12; r.scale.z=(top-w.location.z-2.12)/14
    def go(f): z(-3.4+4.8*(.5-.5*math.cos(math.pi*f/110))); setf(1+f)
    shot('cw_ride',range(0,111),go)
    cam.location=(-1.6,-3.0,top+.35); cam.data.lens=40; look(cam,(wx,1.4,top-.05))
    def wheel(f): z(0); wh.rotation_euler[1]=f*math.tau/6/24; setf(1)
    shot('cw_wheel',range(0,24),wheel)
# =================================================================== DOORS
def s_door():
    s=reset(16); world((.02,.028,.045),1); d=MM(); MATS.update(d); fin(48,.35)
    # landing wall seen from inside the shaft (camera in shaft looking +Y at the doors)
    for sx in(-1,1): box(sx*2.8,2.2,1.4,4.04,.3,7.2,d['conc'])
    box(0,2.2,3.75,1.7,.3,2.9,d['conc']); box(0,2.2,-1.1,1.7,.3,2.2,d['conc']); box(0,1.98,-.03,2.7,.22,.06,d['steelh'],.004)
    box(0,2.0,2.38,2.9,.12,.36,d['galv'],.008); cyl((0,1.92,2.42),.018,2.8,d['rail'],'X',24)
    P=[]
    for sx in(-1,1):
        e=empty((sx*.4,1.98,0),'panel'); box(0,0,1.08,.79,.05,2.14,d['steelh'],.006,e); 
        for q in(.45,1.08,1.7): box(0,-.035,q,.7,.03,.07,d['galv'],.004,e)
        box(0,-.03,2.28,.62,.03,.34,d['grey'],.006,e)
        for q in(-.22,.22): cyl((q,-.075,2.42),.055,.035,d['rubber'],'Y',36,.006,e); cyl((q,-.095,2.42),.02,.03,d['chrome'],'Y',20,.002,e)
        P.append((sx,e))
    # lock hook + roller on right panel, keeper box fixed
    hk=empty((.12,1.90,2.30),'hook'); hk.parent=P[1][1]; hk.location=(-.26,-.09,2.22); box(-.13,0,.0,.34,.035,.05,d['red'],.006,hk); box(-.28,0,-.035,.05,.035,.09,d['red'],.006,hk); cyl((0,-.02,0),.03,.07,d['chrome'],'Y',24,.003,hk)
    rl=[]
    for q in(0,.0): pass
    for zz in(0,-.17): cyl((.06,-.05,zz-.02),.042,.05,d['rubber'],'Y',32,.006,hk); 
    box(.06,-.01,-.10,.03,.02,.24,d['grey'],.003,hk)
    box(-.16,1.92,2.27,.12,.10,.16,d['yel'],.01); bl=box(-.16,1.862,2.31,.06,.006,.03,mat('lockL',(1,.12,.05),.4,emit=5),.002)
    # light + corridor behind the door
    box(0,6.4,1.4,6,.1,4,d['w1']); box(0,4.4,-.02,6,4,.04,d['oak']); box(0,4.4,2.75,6,4,.05,d['white']); [box(q*2.6,4.4,1.4,.1,4,4,d['w1']) for q in(-1,1)]
    for x in(-1,1): point((x,4.2,2.4),110,(1,.84,.62),.15)
    plant(1.0,5.6,0,d,1.2,seed=4); H=human('Female_Adult_02','f_idle_look_around_01',30,(-.28,3.35,.0),0)
    # coupler vane carried by the car
    cv=empty((-.02,1.72,1.0),'vane'); 
    for q in(-1,1): box(q*.055,0,1.0,.012,.09,.66,d['blue'],.003,cv)
    for zz in(.78,1.22): cyl((0,.03,zz),.02,.12,d['chrome'],'X',20,.002,cv)
    box(0,.0,1.42,.34,.05,.10,d['grey'],.006,cv); 
    area((-2.4,-1.5,3.4),(0,2,1.6),260,1.6,(1,.93,.82)); area((2.6,-1.2,1.2),(0,2,1.4),150,1.4,(.6,.78,1))
    cam=camera((-1.0,-2.3,1.75),(0.02,2.0,1.55),32,4.4,4)
    lm=bpy.data.materials['lockL'].node_tree.nodes['Principled BSDF']
    def st(f,op,arr,un):
        for sx,e in P: e.location.x=sx*(.4+.72*op)
        hk.rotation_euler[1]=R(17)*un; cv.location=(.20+.72*op if op else .20,1.72,1.0-3.4*(1-arr)); lm.inputs['Emission Color'].default_value=(.1,1,.3,1) if un>.6 else (1,.12,.05,1); setf(1+f)
    def f0(f): st(f,0,0,0); 
    shot('door_locked',[0],f0,(3200,1800))
    def f1(f): st(f,E((f-52)/42),E(f/30),E((f-34)/10))
    shot('door_open',range(0,97),f1)
    cam.location=(-.55,.15,2.35); cam.data.lens=42; look(cam,(.05,1.95,2.2)); cam.data.dof.focus_distance=1.9
    shot('lock_close',range(28,60),f1)
# =================================================================== GOVERNOR / WEDGE / PIT
def s_gov():
    d,wh,ws,rl,rr=v1.gov(16); fin(48,.15); 
    for i,p in enumerate(ws): pass
    T0,TL=237.5,249.6; N=100; W0=math.pi/2
    def pose(a,o):
        wh.rotation_euler[1]=-a
        for i,p in enumerate(ws): p.rotation_euler[1]=-i*math.pi+o
        m=a*.665; rl.location.z=-(m%.045); rr.location.z=(m%.045)
    shot('gov_loop',range(0,48),lambda f:(pose(f/48*math.pi,0),setf(f)))
    ang=[0]
    for f in range(1,N+1): ang.append(ang[-1]+(W0+(R(330)-W0)*(f/N)**1.6)/FPS)
    OUTA=R(55); th=R(137.8)-OUTA; tx=.4+.645*math.cos(th); tz=.645*math.sin(th); ta=math.atan2(tz,tx); off=.16
    dl=(((-off-ta+.1)-ang[-1]+math.pi/12)%(math.pi/6))-math.pi/12; ang=[a+dl*(i/N) for i,a in enumerate(ang)]
    def acc(f):
        g=min(f,N); o=OUTA*E((g/N-.12)/.83); a=ang[g]
        if f>N: a=ang[-1]-R(2.2)*math.exp(-(f-N)/2.5)*math.sin((f-N)*1.7)
        pose(a,o); setf(f)
    shot('gov_acc',range(0,N+11),acc)
def s_wedge():
    keep=v1.person
    def rp(x,y,z,*a,**k): return human('Male_Adult_06' if x<0 else 'Business_Male_02','m_idle_nervous_01',20 if x<0 else 60,(x,y,z),0)[0]
    v1.person=rp; d,rail,W,lv,rods,gr,cl=v1.wedge(16); v1.person=keep; fin(48,.15); rz0=[r.location.z for r in rods]
    def setw(u):
        rise=.33*u
        for q,o in W: o.location.z=rise; o.location.x=-q*.0615*u
        for i,r in enumerate(rods): r.location.z=rz0[i]+rise; r.location.x=(-1,1)[i]*(.3-.0615*u)
        lv.rotation_euler[1]=math.atan(.33/1.15)*u; cl.location.z=-1.0+3.3*math.sin(lv.rotation_euler[1]); gr.location.z=cl.location.z+1.0
    def lp(f): setw(0); kf(rail,[(f-1,(f-1)*.16667),(f,f*.16667),(f+1,(f+1)*.16667)]); setf(f)
    shot('wedge_fall',range(0,3),lp,mb=True)
    N=150; v=[]
    for f in range(-1,N+2):
        sp=1.1
        if f>66: sp=1.1*(1-E((f-66)/70))
        v.append(sp/FPS)
    z=[0]
    for a in v: z.append(z[-1]+a)
    def br(f): setw(E(f/62)); kf(rail,[(f-1,z[f]),(f,z[f+1]),(f+1,z[f+2])]); setf(f)
    shot('wedge_bite',range(0,N),br,mb=True)
    # scars left on the rail
    keepo={rail,*rail.children}
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and o not in keepo and not (o.type=='MESH' and o.dimensions.x>12): o.hide_render=True
    rail.animation_data_clear(); rail.location.z=0; scar=mat('scar',(.86,.84,.80),.55,.35,noise=.5,nscale=60); dk=mat('scar2',(.10,.09,.085),.8,.2)
    for s in(-1,1):
        random.seed(3)
        for i in range(46): o=box(s*(.0850+.0001*i),.80+random.uniform(0,.34),random.uniform(-.4,1.0),.004,random.uniform(.003,.012),random.uniform(.3,1.1),(scar,scar,dk)[i%3],.0,rail)
    cam=bpy.context.scene.camera; cam.location=(1.7,.05,.70); cam.data.lens=70; look(cam,(.12,.95,.25)); cam.data.dof.focus_distance=1.85
    shot('scars',[0],lambda f:setf(1),(3200,1800))
def s_pit():
    v1.pit(16); fin(64,.35); shot('pit',[0],lambda f:setf(1),(3200,1800))
def s_pile():
    s=reset(16); world((.02,.026,.04),1); d=MM(); MATS.update(d); fin(64,.35)
    box(0,1.4,-3.1,5,3.6,.3,d['conc']); box(0,-.42,-3.1,5,.06,.3,d['cut']); box(0,3.1,0,5,.2,7,d['conc'])
    for q in(-1,1): box(q*2.1,1.4,0,.3,3.6,7,d['conc']); box(q*2.1,-.42,0,.3,.06,7,d['cut'])
    rails2(-2.95,4,d); c,_=car2(d,.35,False); random.seed(8)
    for j in range(9):
        pts=[]; a=random.uniform(0,6); R_=random.uniform(.45,.9)
        for i in range(260): t=i/260; a+=.16+.02*math.sin(i*.07+j); rr=R_+.22*math.sin(i*.11+j*2)+.1*math.sin(i*.31); pts.append((CX+rr*math.cos(a)*1.05,1.4+rr*math.sin(a)*.8,-2.9+t*1.05+j*.09+.10*math.sin(i*.19+j)))
        wire(pts,.028,d['rope'])
    camera((.6,-8.2,-.6),(-.1,1.4,-.95),42); area((-4,-6,4),(0,1,-1),620,3,(1,.93,.84)); area((5,-5,-1),(0,1,-1.5),320,3,(.6,.78,1)); point((CX,.3,-.7),26,(1,.85,.65),.3)
    shot('pile',[0],lambda f:setf(1),(3200,1800))
# =================================================================== CITY / 1945 / TALL / 1854
def tower(x,y,w,dp,h,m,seed,lit=.35,lamp=None):
    random.seed(seed); box(x,y,h/2,w,dp,h,m); z=1.2
    vs=[];fs=[]
    while z<h-1:
        q=-w/2+.5
        while q<w/2-.4:
            if random.random()<lit: k=len(vs); vs+=[(x+q,y-dp/2-.03,z),(x+q+.42,y-dp/2-.03,z),(x+q+.42,y-dp/2-.03,z+.85),(x+q,y-dp/2-.03,z+.85)]; fs.append((k,k+1,k+2,k+3))
            q+=1.0
        z+=1.7
    if vs: me=bpy.data.meshes.new('win'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('win',me); bpy.context.collection.objects.link(o); me.materials.append(lamp)
def fogbox(den,col=(.75,.8,.88)):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=den; v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=.35; nt.links.new(v.outputs[0],o.inputs['Volume']); return m
def s_city45():
    s=reset(16); world((.32,.37,.44),.55); skyw((.50,.53,.57),(.20,.25,.33),.75,-.1,.5); d=MM(); fin(64,.25); s.cycles.volume_bounces=1; st=mat('st',(.22,.215,.21),.9,noise=.3,nscale=.6); lp=mat('lw',(1,.70,.36),.5,emit=2.2)
    # an invented art-deco stepped tower and its neighbours
    for w,h in((26,60),(21,96),(16,128),(10,146),(5,156)): tower(0,40,w,w,h,st,int(h),.16,lp)
    cyl((0,40,164),.7,18,st)
    random.seed(12)
    for i in range(46):
        x=random.uniform(-150,150); y=random.uniform(58,200)
        if abs(x)<22: x+=40*(1 if x>0 else -1)
        tower(x,y,random.uniform(13,26),18,random.uniform(28,92),st,i,.12,lp)
    for i in range(9): tower(-88+i*22+random.uniform(-3,3),6,16,12,random.uniform(20,42) if abs(i-4)>1 else random.uniform(8,16),st,90+i,.16,lp)
    f=box(0,90,85,420,260,170,fogbox(.012)); f.visible_shadow=False
    camera((-46,-88,60),(6,40,92),30); l=bpy.data.lights.new('s','SUN'); l.energy=1.6; l.angle=.6; l.color=(.9,.94,1); o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=(R(48),R(18),0)
    shot('city45',[0],lambda f:setf(1),(3200,1800))
def s_tall():
    s=reset(16); world((.03,.045,.08),1); skyw((.62,.30,.16),(.035,.07,.18),.8,-.02,.42); d=MM(); fin(48,.35); st=mat('st2',(.10,.13,.18),.5,.3); lp=mat('lw2',(1,.78,.48),.5,emit=2.4); gl=mat('gls',(.05,.10,.17),.12,.8)
    # slim modern tower, front opened to show one very long rope
    H=130
    for sx in(-1,1): tower(sx*9.2,10,9.0,14,H,gl,3 if sx>0 else 5,.42,lp)
    box(0,17.2,H/2,10,.5,H,mat('shc',(.30,.31,.33),.9)); 
    for i in range(int(H/6)): box(0,16.8,i*6+1,10,.3,.16,d['black']); 
    for i in range(int(H/6)): point((3.6,11,i*6+3),900,(.80,.9,1),.4)
    tower(0,11,28,16,.8,st,1,0,lp); box(0,10,H+1.6,28,14,3.2,st,.1); box(0,10,H+4.6,9,8,3,st,.1); cyl((0,10,H+12),.18,14,d['steel'])
    rp=mat('rope45',(.75,.77,.8),.3,1); r=cyl((0,9.0,H/2+4),.38,H-8,rp); c=box(0,9.5,8,4.6,3,5.6,d['yel'],.1); box(0,7.95,8,3.9,.1,4.7,mat('carl',(1,.93,.8),.5,emit=6)); cyl((0,9.0,H-1.4),2.0,1,d['steel'],'Y',48,.05)
    random.seed(4)
    for i in range(40): x=random.uniform(-150,150); x+=24*(1 if x>0 else -1); tower(x,random.uniform(30,150),random.uniform(12,24),14,random.uniform(12,70),gl,i+40,.22,lp)
    box(0,80,-.5,500,400,1,mat('gr',(.03,.035,.045),.6)); cam=camera((0,-150,69),(0,10,69),40); s.render.film_transparent=False
    l=bpy.data.lights.new('s','SUN'); l.energy=.9; l.angle=.3; l.color=(.55,.7,1); o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=(R(55),R(-28),0)
    shot('tall',[0],lambda f:setf(1),(2160,3840)) 
    cam.location=(-105,-95,42); cam.data.lens=30; look(cam,(0,20,58)); shot('skyline',[0],lambda f:setf(1),(3200,1800))
def s_belt():
    s=reset(16); world((.05,.065,.09),1); d=MM(); fin(64,.2); box(0,3.0,0,30,.2,20,d['conc'])
    for i in range(3): strand(-1.05,-.1,-6,6,.20,nodes('wireb',lambda n,b:brushed(n,b,(.72,.74,.78),.18))) if i==0 else None
    def carb(nt,b):
        p=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; k=N(nt,'ShaderNodeTexChecker',Scale=26); nt.links.new(p,k.inputs['Vector']); k.inputs[1].default_value=(.012,.013,.015,1); k.inputs[2].default_value=(.045,.048,.055,1); nt.links.new(k.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.28; b.inputs['Coat Weight'].default_value=.8
    cm=nodes('carbon',carb); ct=mat('coat',(.10,.105,.115),.5)
    for i in range(4): box(.95-.405+i*.27,0,-2.6,.22,.15,6.6+(.5*i),cm,.02)
    box(.95,0,3.9,1.18,.26,6.4,ct,.06); cam=camera((.3,-5.2,1.2),(0,0,.5),44,5.2,4); area((-3,-3,3.5),(0,0,.5),420,1.8,(1,.93,.82)); area((3.5,-2.5,0),(0,0,.5),320,1.6,(.55,.75,1)); area((0,-2,-3),(.9,0,-.5),120,1.2)
    shot('belt',[0],lambda f:setf(1),(3200,1800))
def s_hall():
    s=reset(16); world((.55,.42,.28),.5); d=MM(); fin(48,.1); s.cycles.volume_bounces=1; ir=mat('iron2',(.06,.05,.04),.6,.5); wd=nodes('oldw',wood((.20,.10,.045)))
    box(0,14,-.1,60,50,.2,nodes('oldf',planks((.22,.13,.07))))
    gm=mat('sky54',(1,.86,.62),.5,emit=2.6); box(0,34,14,70,.2,34,gm)
    # iron and glass hall: ribs and glazing bars
    for y in range(4,33,4):
        for sx in(-1,1): cyl((sx*11,y,4.5),.16,9,ir)
        wire([(11*math.cos(math.pi*i/40),y,9+7*math.sin(math.pi*i/40)) for i in range(41)],.13,ir)
    for i in range(15): a=math.pi*i/14; wire([(11*math.cos(a),4,9+7*math.sin(a)),(11*math.cos(a),32,9+7*math.sin(a))],.045,ir)
    for x in range(-11,12,1): wire([(x,33.6,0),(x,33.6,9+7*math.sqrt(max(0,1-(x/11)**2)))],.05,ir)
    for z in range(1,16,2): wire([(-11,33.6,z),(11,33.6,z)],.05,ir)
    # hoist tower with toothed rails
    Y=9
    for sx in(-1,1):
        box(sx*1.75,Y,4.6,.26,.3,9.2,wd,.015); box(sx*1.56,Y,4.6,.10,.18,9.2,ir,.004)
        for i in range(44): o=box(sx*1.48,Y,.35+i*.2,.10,.16,.09,ir,.006); o.rotation_euler[1]=sx*R(28)
    box(0,Y,9.3,4.2,.5,.4,wd,.02); cyl((0,Y,9.0),.32,.2,ir,'Y',40,.02)
    pf=empty((0,Y,0),'pf'); box(0,0,0,2.7,2.0,.14,wd,.01,pf); box(0,0,2.75,2.75,.24,.2,wd,.015,pf)
    for sx in(-1,1): box(sx*1.25,0,1.4,.12,.14,2.7,wd,.01,pf)
    sp=wire([(-1.35+i*.0675,0,2.98+.20*math.sin(math.pi*i/40)) for i in range(41)],.045,ir,pf)
    for sx in(-1,1): box(sx*1.40,0,2.96,.16,.12,.08,d['red'],.01,pf)
    M_,a1,m1=human('Business_Male_02','m_idle_breathe_01',10,(0,0,.07),0,parent=pf); 
    barrel=cyl((.85,.35,.42),.27,.7,wd,bev=.03,parent=pf); box(-.85,.3,.33,.6,.55,.5,wd,.01,pf)
    # crowd, only ever a dark outline against the light
    dark=mat('sil',(.012,.010,.009),.95); random.seed(3); C=['Male_Adult_02','Male_Adult_13','Business_Male_07','Female_Adult_09','Business_Female_02','Male_Adult_08']; made=[]
    for i,w_ in enumerate(C): e,a,ms=human(w_,('f' if 'Fem' in w_ else 'm')+'_idle_look_around_01',i*13,(-5.4+i*2.1,2.2+.5*(i%2),0),R(180)+random.uniform(-.3,.3)); made.append((e,a,ms)); t=empty((0,-1.6,3.0)); t.parent=e; track(a,' Head',empty((0,.9,3.2)),0)
    for e,a,ms in made+[(M_,a1,m1)]:
        for m in ms: m.data.materials.clear(); m.data.materials.append(dark)
    hat=mat('hat',(.01,.009,.008),.9)
    for i,(e,a,ms) in enumerate(made+[(M_,a1,m1)]):
        if i in(3,4): continue
        z=1.80 if i<6 else 1.86; cyl((0,-.01,z),.17,.02,hat,parent=e,bev=.004); cyl((0,-.01,z+.12),.105,.24,hat,parent=e,bev=.008)
    f=box(0,18,8,40,38,18,fogbox(.012,(1,.88,.7))); f.visible_shadow=False
    cam=camera((-2.6,-3.6,1.75),(.1,Y,4.3),27); area((0,3,9),(0,9,4),240,3,(1,.86,.62)); area((-6,1,5),(0,9,4),160,2,(1,.8,.55))
    rp=strand(0,Y,0,12,.032,d['rope']); fz=wire([(.03*math.sin(i),Y-.0,i*.07) for i in range(7)],.02,d['rope'],pf); fz.location=(0,-Y,3.15); fz.hide_render=True
    P0=4.3
    def pose(z,cut=False,rz=None): pf.location.z=z; rp.location.z=(z+3.12) if rz is None else rz; fz.hide_render=not cut
    shot('hall_wait',[0],lambda f:(pose(P0),setf(1)),(3200,1800))
    def cut(f):
        t=max(0,f-4)/24; dz=min(.17,4.9*t*t); b=.012*math.exp(-(f-9)/3)*math.sin(f*2.2) if f>9 else 0; pose(P0-dz+b,f>=4,None if f<4 else P0+3.3+min(9,.4+11*t+20*t*t)); setf(1+f)
    shot('hall_cut',range(0,40),cut)
ALL=dict(wide=s_wide,drop=s_drop,ropes=s_ropes,strand=s_strand,brake=s_brake,cw=s_cw,door=s_door,gov=s_gov,wedge=s_wedge,pit=s_pit,pile=s_pile,city45=s_city45,tall=s_tall,belt=s_belt,hall=s_hall)
if __name__=='__main__':
    for k in (sys.argv[1:] or list(ALL)):
        t=time.time()
        try: ALL[k]()
        except Exception as e:
            import traceback; print('FAIL',k,e); traceback.print_exc()
        print('SCENE',k,round(time.time()-t,1),flush=True)
