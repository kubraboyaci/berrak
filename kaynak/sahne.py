# Kullanım: blender -b --factory-startup -P sahne.py -- <klasör> <iş> ...   iş: model,profil,cam | film:başla:bitir
import bpy, sys, math, os
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]; OUT=args[0]; ISLER=args[1:]
W,H,SMP=int(os.environ.get("W",1440)),int(os.environ.get("H",1080)),int(os.environ.get("SMP",128))
S=bpy.context.scene
def temizle():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    for c in (bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.cameras):
        for d in list(c): c.remove(d)
def lin(h):
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))+(1,)
def mat(ad,renk,r=.5,m=0,**k):
    M=bpy.data.materials.new(ad); M.use_nodes=True
    b=next(n for n in M.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value=lin(renk); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    return M
def cini(eksen):
    M=mat("cini","#0e5a60",.13); t=M.node_tree; N,L=t.nodes,t.links
    b=next(n for n in N if n.type=="BSDF_PRINCIPLED")
    g=N.new("ShaderNodeNewGeometry"); s=N.new("ShaderNodeSeparateXYZ"); c=N.new("ShaderNodeCombineXYZ")
    L.new(g.outputs["Position"],s.inputs[0]); L.new(s.outputs[eksen],c.inputs[0]); L.new(s.outputs["Z"],c.inputs[1])
    k=N.new("ShaderNodeTexBrick"); L.new(c.outputs[0],k.inputs["Vector"]); k.offset=0; k.squash=1
    for a,v in dict(Scale=1,Mortar_Size=.0022,Mortar_Smooth=.3,Bias=0,Brick_Width=.075,Row_Height=.225).items(): k.inputs[a.replace("_"," ")].default_value=v
    k.inputs["Color1"].default_value=lin("#0c5259"); k.inputs["Color2"].default_value=lin("#1b7479"); k.inputs["Mortar"].default_value=lin("#a9b8b4")
    L.new(k.outputs["Color"],b.inputs["Base Color"])
    nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=9; L.new(g.outputs["Position"],nz.inputs["Vector"])
    ma=N.new("ShaderNodeMath"); ma.operation="MULTIPLY_ADD"; L.new(k.outputs["Fac"],ma.inputs[0]); ma.inputs[1].default_value=-1; 
    m2=N.new("ShaderNodeMath"); m2.operation="MULTIPLY"; m2.inputs[1].default_value=.5; L.new(nz.outputs[0],m2.inputs[0]); L.new(m2.outputs[0],ma.inputs[2])
    bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.35; bu.inputs["Distance"].default_value=.004
    L.new(ma.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return M
def zemin():
    M=mat("zemin","#d9cfc0",.35); t=M.node_tree; N,L=t.nodes,t.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED")
    g=N.new("ShaderNodeNewGeometry"); k=N.new("ShaderNodeTexBrick"); L.new(g.outputs["Position"],k.inputs["Vector"]); k.offset=.5
    for a,v in dict(Scale=1,Mortar_Size=.0025,Brick_Width=1.2,Row_Height=.6).items(): k.inputs[a.replace("_"," ")].default_value=v
    k.inputs["Color1"].default_value=lin("#d8cdbd"); k.inputs["Color2"].default_value=lin("#cfc3b2"); k.inputs["Mortar"].default_value=lin("#a3988a")
    n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=3; n.inputs["Detail"].default_value=9; L.new(g.outputs["Position"],n.inputs["Vector"])
    mx=N.new("ShaderNodeMixRGB"); mx.blend_type="SOFT_LIGHT"; mx.inputs[0].default_value=.6
    L.new(k.outputs["Color"],mx.inputs[1]); L.new(n.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],b.inputs["Base Color"]); return M
def mese():
    M=mat("mese","#a9764a",.45); t=M.node_tree; N,L=t.nodes,t.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED")
    g=N.new("ShaderNodeNewGeometry"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.5,20,26); L.new(g.outputs["Position"],mp.inputs[0])
    n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=2; n.inputs["Detail"].default_value=6; L.new(mp.outputs[0],n.inputs["Vector"])
    r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=lin("#8a5b36"); r.color_ramp.elements[1].position=.7; r.color_ramp.elements[1].color=lin("#c4925f")
    L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs["Base Color"]); return M
def cam(tur):
    M=mat("cam",{"seffaf":"#f4fbf8","fume":"#b3ada7","buzlu":"#f3f8f6"}[tur],.0 if tur!="buzlu" else .42,0,Transmission_Weight=1,IOR=1.45)
    t=M.node_tree; N,L=t.nodes,t.links; b=next(n for n in N if n.type=="BSDF_PRINCIPLED"); o=next(n for n in N if n.type=="OUTPUT_MATERIAL")
    lp=N.new("ShaderNodeLightPath"); tr=N.new("ShaderNodeBsdfTransparent"); mx=N.new("ShaderNodeMixShader")
    tr.inputs[0].default_value={"seffaf":(.96,.98,.97,1),"fume":(.42,.4,.38,1),"buzlu":(.8,.82,.81,1)}[tur]
    L.new(lp.outputs["Is Shadow Ray"],mx.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs["Surface"]); return M
def mesh(ad,v,f,m,smooth=False):
    me=bpy.data.meshes.new(ad); me.from_pydata(v,[],f); me.validate(); me.update(); me.materials.append(m)
    ob=bpy.data.objects.new(ad,me); S.collection.objects.link(ob)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32))
    return ob
def kutu(x0,x1,y0,y1,z0,z1,m,pah=0):
    v=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    ob=mesh("kutu",v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if pah: b=ob.modifiers.new("b","BEVEL"); b.width=pah; b.segments=4; ob.data.shade_smooth(); b.harden_normals=False
    return ob
def silindir(p,q,r,m,r2=None,n=48):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); a=d.orthogonal().normalized(); b=d.cross(a); r2=r if r2 is None else r2
    v=[tuple(c+(a*math.cos(2*math.pi*i/n)+b*math.sin(2*math.pi*i/n))*R) for c,R in ((p,r),(q,r2)) for i in range(n)]
    return mesh("sil",v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,True)
class Yol:  # duvardan duvara kabin hattı; ic>0 içeri kayma
    def __init__(s,nok,kose): s.n=[Vector(p) for p in nok]; s.k=kose; s.L=sum((b-a).length for a,b in zip(s.n,s.n[1:]))
    def __call__(s,u,ic=0):
        u=max(0,min(s.L,u))
        for a,b in zip(s.n,s.n[1:]):
            l=(b-a).length
            if u<=l+1e-9: 
                d=(b-a)/l; return a+d*u+Vector((-d.y,d.x))*ic
            u-=l
        return s.n[-1]
def serit(yol,u0,u1,z0,z1,kal,m,ic=0,n=None):
    n=n or max(2,int((u1-u0)/.012)); v=[];f=[]
    # köşeli yolda köşe noktasını tam yakala
    us=sorted(set([u0+(u1-u0)*i/n for i in range(n+1)]))
    for u in us:
        a=yol(u,ic-kal/2); b=yol(u,ic+kal/2); v+=[(a.x,a.y,z0),(b.x,b.y,z0),(b.x,b.y,z1),(a.x,a.y,z1)]
    for i in range(len(us)-1):
        k=i*4; f+=[(k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4)]
    f+=[(3,2,1,0),tuple(len(v)-4+j for j in range(4))]
    return mesh("serit",v,f,m,True)
def kabin(model,P,C,tekne,ac):
    z0,z1=.06,2.0; t=.026
    def dikey(y,u,ic=0,g=.022,a=z0,b=z1): serit(y,u-g/2,u+g/2,a,b,t,P,ic,2)
    def kapi(y,a,b,yon,kay):   # yon: açılırken gittiği taraf
        a+=yon*kay; b+=yon*kay; ic=.03
        serit(y,a,b,z0+.045,z1-.04,.006,C,ic); dikey(y,a+.008,ic,.016,z0+.04,z1-.035); dikey(y,b-.008,ic,.016,z0+.04,z1-.035)
        u=(b-.05) if yon<0 else (a+.05)
        for i in (-.028,.028):
            p=y(u,ic+i); silindir((p.x,p.y,.92),(p.x,p.y,1.2),.007,P)
            for zz in (.95,1.17): q=y(u,ic); silindir((q.x,q.y,zz),(p.x,p.y,zz),.005,P)
    if model in("kare","oval"):
        k=.9
        if model=="kare": yollar=[Yol([(0,-k),(k,-k)],0),Yol([(k,-k),(k,0)],0)]; hat=[(0,0)]
        else:
            r=.55; c=k-r; pts=[(0,-k)]+[(c+r*math.sin(a),-c-r*math.cos(a)) for a in [math.pi/2*i/48 for i in range(49)]]+[(k,0)]; yollar=[Yol(pts,0)]
        if model=="kare":
            for i,y in enumerate(yollar):
                L=y.L
                for z in (z0,z1-.035): serit(y,0 if i==0 else .013,L if i==1 else L-.0,z,z+.035,.05,P,.012,2)
                if i==0: serit(y,.02,.46,z0+.03,z1-.03,.006,C,0); dikey(y,.012); dikey(y,.46,0,.018); kapi(y,.44,L-.025,-1,.39*ac)
                else: serit(y,L-.46,L-.02,z0+.03,z1-.03,.006,C,0); dikey(y,L-.012); dikey(y,L-.46,0,.018); kapi(y,.025,L-.44,1,.39*ac)
        else:
            y=yollar[0]; L=y.L; a=.36
            for z in (z0,z1-.035): serit(y,0,L,z,z+.035,.05,P,.012)
            serit(y,.02,a,z0+.03,z1-.03,.006,C,0); serit(y,L-a,L-.02,z0+.03,z1-.03,.006,C,0)
            for u,g in((.012,.022),(L-.012,.022),(a,.018),(L-a,.018)): dikey(y,u,0,g)
            kapi(y,a-.02,L/2-.004,-1,.3*ac); kapi(y,L/2+.004,L-a+.02,1,.3*ac)
        if model=="kare": kutu(0,k+.02,-k-.02,0,0,.06,tekne,.012)
        else: 
            q=[(0,0),(0,-k-.02)]+[(c+(r+.02)*math.sin(a),-c-(r+.02)*math.cos(a)) for a in [math.pi/2*i/48 for i in range(49)]]+[(k+.02,0)]; n=len(q)
            mesh("tekne",[(x,y,0) for x,y in q]+[(x,y,.06) for x,y in q],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],tekne,True)
        return (.45,-.45)
    if model=="surgulu":
        g,d=1.3,.8; y=Yol([(0,-d),(g,-d)],0); kutu(0,g,-d-.03,0,0,.06,tekne,.01)
        for z in (z0,z1-.045): serit(y,0,g,z,z+.045,.055,P,.012,2)
        serit(y,.02,g/2+.02,z0+.03,z1-.03,.006,C,0); dikey(y,.012); dikey(y,g-.012); dikey(y,g/2+.02,0,.018); kapi(y,g/2-.02,g-.025,-1,.52*ac)
        return (.6,-.4)
    if model=="walkin":
        g,d=1.0,.9; y=Yol([(0,-d),(g,-d)],0); kutu(0,1.5,-d-.04,0,0,.045,tekne,.01)
        serit(y,.012,g,.055,z1+.02,.008,C,0); dikey(y,.01,0,.02,.045,z1+.02); serit(y,0,g,.045,.06,.02,P,0,2)
        silindir((g-.03,-d,z1-.0),(g-.03,-.012,z1-.0),.009,P); kutu(g-.05,g-.01,-d-.015,-d+.015,z1-.03,z1+.02,P,.004)
        silindir((g-.03,-.012,z1),(g-.03,-.02,z1),.022,P); return (.6,-.42)
KAM={"kare":((2.75,-3.15,1.5),(.78,-.35,1.03),33),"oval":((2.75,-3.15,1.5),(.78,-.35,1.03),33),"surgulu":((2.3,-3.5,1.5),(.98,-.35,1.05),33),"walkin":((2.75,-3.2,1.5),(.88,-.35,1.05),32.5)}
def kur(model,profil,camt,ac=1,gunes=1):
    temizle()
    P={"siyah":mat("siyah","#0b0b0c",.38,.0),"krom":mat("krom","#b4babf",.1,1),"altin":mat("altin","#c69a52",.22,1)}[profil]
    C=cam(camt); siva=mat("siva","#efe6d8",.85); beyaz=mat("beyaz","#f7f6f3",.18); tek=mat("tekne","#f3f1ec",.4)
    kutu(-.15,4.2,0,.15,-.1,2.7,siva); kutu(-.15,0,-5,.15,-.1,2.7,siva); kutu(-.15,4.2,-5,.15,2.7,2.8,siva); kutu(-.15,4.2,-5,.15,-.12,0,zemin())
    gx={"surgulu":1.3,"walkin":1.5}.get(model,1.12); gy={"surgulu":.8,"walkin":1.12}.get(model,1.12)
    kutu(0,gx,-.012,0,0,2.7,cini("X")); kutu(0,.012,-gy,0,0,2.7,cini("Y"))
    if model=="surgulu": kutu(gx,gx+.11,-gy-.02,0,0,2.7,siva); kutu(gx-.012,gx,-gy,0,0,2.7,cini("Y"))
    # sağ duvar, pencereli
    for a in ((-5,-3.35,0,2.7),(-1.75,.1,0,2.7),(-3.35,-1.75,0,.75),(-3.35,-1.75,2.35,2.7),(-2.58,-2.52,.75,2.35),(-3.35,-1.75,1.72,1.77)): kutu(4.05,4.2,*a,siva)
    dx,dy=kabin(model,P,C,tek,ac)
    # süzgeç
    zt=.0605 if model!="walkin" else .0455
    kutu(dx-.06,dx+.06,dy-.06,dy+.06,zt-.004,zt+.002,P,.002)
    # duş seti
    sx=dx; silindir((sx,-.05,1.02),(sx,-.05,1.93),.011,P); silindir((sx,-.05,1.93),(sx,-.40,1.93),.011,P); silindir((sx,-.40,1.93),(sx,-.40,1.89),.012,P)
    silindir((sx,-.40,1.89),(sx,-.40,1.878),.125,P); kutu(sx-.13,sx+.13,-.075,-.03,1.0,1.045,P,.01)
    for z in (1.05,1.80): silindir((sx,-.012,z),(sx,-.05,z),.014,P)
    silindir((sx+.09,-.075,1.022),(sx+.09,-.11,1.022),.02,P); silindir((sx-.09,-.075,1.022),(sx-.09,-.11,1.022),.02,P)
    silindir((sx+.1,-.07,1.62),(sx+.1,-.1,1.62),.012,P); silindir((sx+.1,-.05,1.45),(sx+.1,-.085,1.66),.013,P); silindir((sx+.1,-.085,1.66),(sx+.1,-.14,1.675),.045,P)
    # raf ve şişeler
    kutu(.012,.12,-.62,-.3,1.12,1.135,P,.003)
    for y,h,r,c in ((-.54,.17,.028,"#e9a23b"),(-.46,.13,.032,"#f4efe6"),(-.38,.19,.026,"#22353a")):
        m=mat("sise",c,.3); silindir((.065,y,1.135),(.065,y,1.135+h),r,m); silindir((.065,y,1.135+h),(.065,y,1.16+h),.011,P)
    # lavabo dolabı ve ayna
    bx=gx+.42 if model!="surgulu" else gx+.45; M=mese(); kutu(bx,bx+1.0,-.46,0,.42,.82,M,.004); kutu(bx+.497,bx+.503,-.463,-.45,.42,.82,mat("ara","#4a2f1b",.6))
    kutu(bx-.01,bx+1.01,-.48,0,.82,.85,beyaz,.006); silindir((bx+.5,-.25,.85),(bx+.5,-.25,.975),.17,beyaz,.2); silindir((bx+.5,-.25,.9755),(bx+.5,-.25,.976),.185,mat("ic","#dedbd5",.3))
    silindir((bx+.5,-.04,.85),(bx+.5,-.04,1.13),.012,P); silindir((bx+.5,-.04,1.12),(bx+.5,-.19,1.12),.011,P)
    silindir((bx+.5,-.0,1.62),(bx+.5,-.022,1.62),.36,P,n=96); silindir((bx+.5,-.022,1.62),(bx+.5,-.024,1.62),.349,mat("ayna","#f2f4f4",.02,1),n=96)
    kutu(bx+.08,bx+.3,-.4,-.15,.85,.87,mat("havlu","#e9a23b",.95),.01); kutu(bx+.085,bx+.295,-.395,-.155,.87,.905,mat("havlu2","#f6efe2",.95),.014)
    # ışık
    w=S.world or bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND"); bg.inputs[0].default_value=lin("#fff1de"); bg.inputs[1].default_value=.12+.5*gunes
    def isik(tip,ad,p,hedef,g,**k):
        l=bpy.data.lights.new(ad,tip); l.energy=g; o=bpy.data.objects.new(ad,l); S.collection.objects.link(o); o.location=p
        o.rotation_euler=(Vector(hedef)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        for a,v in k.items(): setattr(l,a,v)
        return o
    isik("SUN","gunes",(4.6,-2.9,2.35),(.7,-.3,1.12),10*gunes,color=(1,.86,.68),angle=.012)
    isik("AREA","pencere",(4.0,-2.55,1.55),(.8,-.4,1.1),75*(.15+.85*gunes),color=(1,.95,.88),shape='RECTANGLE',size=1.5,size_y=1.5)
    isik("AREA","tavan",(1.6,-1.9,2.68),(1.6,-1.9,0),22*(.3+.7*gunes),color=(1,.93,.84),shape='RECTANGLE',size=1.6,size_y=1.2)
    kp,kh,mm=KAM[model]; cd=bpy.data.cameras.new("k"); co=bpy.data.objects.new("k",cd); S.collection.objects.link(co); co.location=kp
    co.rotation_euler=(Vector(kh)-Vector(kp)).to_track_quat('-Z','Y').to_euler(); cd.lens=mm*1.0; S.camera=co
def ayar(w,h,s):
    S.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
    for d in pr.devices: d.use=d.type=='OPTIX'
    c=S.cycles; c.device='GPU'; c.samples=s; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    c.max_bounces=14; c.transmission_bounces=12; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    r=S.render; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.use_persistent_data=False
    r.image_settings.file_format='PNG'; S.view_settings.exposure=float(os.environ.get("EV",0)); S.view_settings.look='AgX - Medium High Contrast'
yum=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x)))
for i in ISLER:
    if i.startswith("film"):
        _,a,b=i.split(":")
        for f in range(int(a),int(b)):
            t=f/24; gun=.1+.9*yum(t/.9); ac=yum((t-.95)/1.4) if t>.95 else .05*(1-yum((t-.6)/.35))
            kur("kare","siyah","seffaf",ac*.92,gun); ayar(W,H,SMP); S.render.filepath=f"{OUT}/film-{f:03d}.png"; bpy.ops.render.render(write_still=True)
    elif i.startswith("detay"):
        ad=i.split(":")[1]; m,p,c,k,h,l,fs={"kulp":("kare","siyah","seffaf",(1.55,-1.75,1.32),(.62,-.86,1.05),50,2.8),"ray":("oval","altin","seffaf",(1.75,-1.7,2.32),(.66,-.62,1.9),48,3.5),"tekne":("walkin","siyah","seffaf",(1.95,-2.0,.85),(.75,-.62,.12),38,4)}[ad]
        kur(m,p,c,.5 if ad=="kulp" else .92); o=S.camera; o.location=k; o.rotation_euler=(Vector(h)-Vector(k)).to_track_quat('-Z','Y').to_euler(); o.data.lens=l
        o.data.dof.use_dof=True; o.data.dof.focus_distance=(Vector(h)-Vector(k)).length; o.data.dof.aperture_fstop=fs
        ayar(960,960,SMP); S.render.filepath=f"{OUT}/detay-{ad}.png"; bpy.ops.render.render(write_still=True)
    else:
        m,p,c=i.split(","); hedef=f"{OUT}/{m}-{p}-{c}.png"
        if os.path.exists(hedef) and not os.environ.get("YENI"): continue
        kur(m,p,c,.92); ayar(W,H,SMP); S.render.filepath=hedef; bpy.ops.render.render(write_still=True)
