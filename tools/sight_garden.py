"""Small reusable objects for the Academy Road gardens. Units are metres."""
from math import sin,cos,pi,tau,atan2
import numpy as np
from shapely.geometry import Polygon,Point
from sitekit import parts

def limestone(g,x,y,z,rx,h,rz,angle,seed,wet=False,rough=.052):
    rng=np.random.default_rng(seed)
    n=10
    palette=('#534e3d','#665f4b','#766952','#9a8869','#afa285') if wet else (
        ('#675e4d','#877965','#b7a488','#cec0ad','#dfd8c4') if seed%3 else
        ('#5b544a','#8d8576','#a29b89','#b8b09a','#d4cdb4'))
    palette=['rockface:'+c for c in palette]
    outline=np.array([[cos(a),sin(a)]for a in np.arange(n)*tau/n+rng.uniform(-.145,.145,n)])
    outline=np.sign(outline)*np.abs(outline)**.73*rng.uniform(.85,1.125,(n,1))
    outline*=np.array([rx,rz])
    ro=np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])
    v=[]
    for j,(v0,s) in enumerate([(0.,.84),(.22,.976),(.374,.92),(.49,1.),(.851,.974),(1.,.845)]):
        coords=(outline*(s+rng.uniform(-.044,.044,(n,1)))+[rx*.072*sin(2.32*j+seed),rz*.09*cos(1.73*j+seed)])@ro
        yl=y+h*(v0+rng.uniform(-rough,rough,n))
        v.append(np.c_[x+coords[:,0],yl,z+coords[:,1]])
    for j,(a,b)in enumerate(zip(v,v[1:])):
        for i in range(n):
            v0=[0,1,2,2,3][j]
            g.quad(a[i-1],b[i-1],b[i],a[i],palette[v0+int((i+2*j+seed)%4==0)])
    for i in range(n):
        g.raw([v[-1][i-1],[x,y+h*1.025,z],v[-1][i]],[(0,1,2)],palette[4 if (i+seed)%4 else 3])
        g.raw([v[0][i-1],v[0][i],[x,y,z]],[(0,1,2)],palette[0])

def mass(g,n):
    rng=np.random.default_rng(6813+n)
    g.post(0,0,-.655,.279,.058,'#59462c',6)
    low=['#426039','#4d692e','#54702e','#688542']
    g.orb(0,.28,0,.5,.4,.486,low[n],9,5)
    for j in range(22):
        a=j*2.399963
        y=.03+.64*(j+.5)/22
        r=.445*np.sqrt(max(0.,1-((y-.3)/.412)**2))
        s=rng.uniform(.10,.169)
        g.orb(r*cos(a),y,r*sin(a),s,s*.906,s*1.14,low[(n+int(j/9)+j%2)%4],5,3)

def deciduous(g,kind):
    """Tall trunks fork below the canopy. Inclined limbs carry a second leaf layer."""
    rng=np.random.default_rng(20261230+kind)
    twig='#736650' if kind!=2 else '#514a3f'
    bark=['#544b3a','#6f624d','#655c48','#867665','#7a6953']
    greens=[['#344e29','#42612d','#638342','#75933f','#91a34d'],
            ['#25412a','#39512b','#547239','#66883b','#839e49'],
            ['#385421','#526b32','#668541','#789847','#8cb354']][kind]
    fork=3.75+.29*kind
    n=13
    prev=[]
    def centre(y):
        return np.array([.12*sin(y*.97)*y/5.+y*.044,y,.054*y])
    for y,r in [(-.465,.491),(.135,.411),(.65,.304),(1.9,.255),(fork,.216),(fork+1.83,.16),(fork+3.71,.063)]:
        pts=[centre(y)+r*rng.uniform(.815,1.12)*np.array([cos(a),0,sin(a)])for a in np.arange(n)*tau/n]
        if prev:
            for j in range(n):
                g.quad(prev[j-1],pts[j-1],pts[j],prev[j],bark[(j+kind*3)%5])
        prev=pts
    shoots=[]
    for j in range(9):
        a=j*2.39996+kind
        h=fork-.88+j*.352
        start=centre(h)
        D=np.array([cos(a),0,sin(a)])
        R=np.array([-sin(a),0,cos(a)])
        n1=start+D*rng.uniform(.72,1.5)+[0,rng.uniform(.77,1.25),0]
        n2=n1+D*rng.uniform(.76,1.63)+[0,rng.uniform(1.04,1.71),0]
        g.pipe(start,n1,.101+.025*(j%2),twig,7)
        g.pipe(n1,n2,.084,twig,6)
        for f in (-1,1):
            tip=n2+D*rng.uniform(-.42,.68)+R*f*rng.uniform(.45,1.21)+[0,rng.uniform(.52,1.5),0]
            g.pipe(n2,tip,.048,twig,5)
            shoots.append(tip)
            r=rng.uniform(.996,1.52)
            g.orb(*tip,r*1.27,r*1.1,r*1.22,greens[j%3],8,4)
            for i in range(7):
                t=i*2.39996+j
                h1=.93-(i%4)*.519
                point=tip+r*np.array([1.04*cos(t),h1,1.09*sin(t)])
                a0=rng.uniform(.48,.826)*r
                g.orb(*point,a0,a0*.96,a0,greens[(i+j)%4+int(h1>.22)],7,4)

def timber(g):
    # Long backless wood seat on two short, pale stone blocks.
    for side in (-1,1):
        g.box(side*.835,.163,0,.282,.358,.54,'#c9c4b7')
        g.box(side*.835,.355,0,.214,.048,.456,'#716756')
    for j in range(5):
        g.box(0,.405,(j-2)*.109,2.19,.067,.096,['#a77a4c','#b5844e','#956940'][j%3])
    for j in (-1,1):
        for k in (-1,1):g.post(j*.83,k*.218,.437,.441,.012,'#524334',6)

def radial_seat(g):
    for j in range(8):
        a,b=j*pi/4,(j+1)*pi/4
        for k in range(4):
            r=.703+k*.139
            g.beam((r*cos(a),.429,r*sin(a)),(r*cos(b),.429,r*sin(b)),.113,.058,['#b48a52','#b48442','#cc984a'][k%3])
        for r in (.743,1.073):g.post(r*cos(a),r*sin(a),-.045,.383,.046,'#3d4744',6)
        g.beam((.591*cos(a),.374,.591*sin(a)),(1.2*cos(a),.374,1.2*sin(a)),.074,.067,'#3b433b')

    # Slightly uneven clusters with a few smaller shoots along exposed twigs.
    for j in range(72):
        a=j*2.39996+kind
        h=fork+2.6+rng.uniform(-1.23,4.22)
        r=rng.uniform(3.451,4.31)
        tip=centre(h)+np.array([r*cos(a),0.,r*sin(a)])
        size=rng.uniform(.283,.59)
        # A neighbouring limb joins the small offshoot to the inner canopy.
        anchor=min(shoots,key=lambda p:np.linalg.norm(tip-p))
        g.pipe(anchor,tip,.024,twig,4)
        g.orb(*tip,size*1.18,size,size,greens[(j+kind)%5],6,3)

def tree(site,x,z,angle,s,variant=0,y=.238):
    kit=site.kit('Lü Yuan plane tree '+str(variant),lambda g:deciduous(g,variant))
    site.place(kit,x,y,z,angle,s)

def bush(site,x,z,s,kind=0,y=.184):
    kit=site.kit('Garden clipped shrub '+str(kind),lambda g:mass(g,kind))
    site.place(kit,x,y,z,kind*1.37+sin(x*z)*.53,s)

def bench(site,x,z,angle,y=.264,scale=1.):
    site.place(site.kit('Lü Yuan seat with stone legs',timber),x,y,z,angle,scale)

def line(g,x,z,X,Z,w,col,y):
    g.stroke(x,z,X,Z,y,w,col)
