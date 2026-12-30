"""South forecourt of No. 6 and the short approaches between the small houses."""
from math import sin,cos,pi
import numpy as np
from shapely.geometry import box,Point
from shapely.ops import unary_union
from sitekit import ROOT,read
from sight_garden import bush,tree
from site_mobility import parked

F=.222
CENTRE=143.
TREE=(149.943,-65.786)
PINK='#ac8980'
GREY='tile:#b7ada7'
EDGE='#c4bcb2'
DARK='#625f59'

def retire_paths(site):
    def pick(m,t,lo,hi,mid):
        a=((lo[:,0]>81.98)&(hi[:,0]<192.02)&(lo[:,2]>-147.18)&(hi[:,2]<-144.815))
        b=((lo[:,0]>140.775)&(hi[:,0]<145.23)&(lo[:,2]>-187.02)&(hi[:,2]<-112.98))
        return (a|b)&(lo[:,1]>.242)&(hi[:,1]<.338)
    i=len(site.strip)
    site.edit({59},pick,'Office | two unsupported crosswalk strips, keep ends and junction')
    assert sum(v['removed']for v in site.strip[i:])==24
    g=site.static
    g.begin('Office | supported paths on the north side')
    slabs=unary_union((box(140.782,-190.19,145.218,-107.546),
            box(82.,-147.166,192.,-144.834),box(103.113,-108.859,183.396,-105.949)))
    g.poly(slabs,.171,'walk:#aaa69a',.382)
    site.protect(slabs,'Office | existing north path',.404)

def boards(g,x,z,palette):
    # Graphic fields only. Unreadable text and old notices are not reproduced.
    for s in (-1,1):
        g.box(x+s*2.007,1.139,z,.077,2.123,.082,'#d9d4c8')
        g.box(x+s*2.007,.324,z,.214,.277,.207,'#bcb5a9')
    g.box(x,1.638,z,4.209,1.538,.105,'#ccc9c0')
    g.box(x,1.639,z+.056,4.069,1.405,.035,palette[0])
    for j in range(3):
        xx=x-2.013+1.309*j
        y=1.063+.14*j
        g.quad([xx,y,z+.081],[xx+1.347,y+.224,z+.081],
               [xx+1.365,y+.42,z+.081],[xx,y+.134,z+.081],palette[j+1])
    g.box(x,2.462,z,4.347,.061,.287,'#dcd7cb')

def rings(g):
    x,z=TREE
    g.begin('Office | square tree well and kerb')
    for s in (-1,1):
        g.box(x+.899*s,.254,z,.135,.196,1.927,EDGE)
        g.box(x,.254,z+.89*s,1.664,.193,.134,EDGE)
    g.box(x,.024,z,1.69,.305,1.693,'#73624b')
    for j in range(35):
        a=j*2.399963
        t=.385+.389*((j%8)/7)
        g.orb(x+t*cos(a),.167,z+t*sin(a),.088,.056,.076,'#898478',6,3)
    # Circular cover and two differently spaced ditch grilles.
    x,z=146.038,-60.721
    g.disk(x,z,.397,F+.019,DARK,32)
    for r in (.101,.278,.371):g.arc(x,z,r,F+.026,.015,'#767268',n=28)
    for j in range(12):
        a=2*pi*j/12
        g.disk(x+.208*cos(a),z+.208*sin(a),.026,F+.027,'#353333',6)
    x,z=146.128,-57.782
    g.box(x,.328,z,1.794,.051,.682,'#a39b91')
    for k in (-1,1):
        X=x+.42*k
        g.box(X,.362,z,.793,.023,.56,'#383a3c')
        for j in range(12):
            if k<0:g.box(X-.338+.0618*j,.378,z,.029,.023,.564,'#83888a')
            else:g.box(X,.378,z-.253+j*.046,.787,.023,.019,'#888989')

def forecourt(site):
    g=site.static;g.begin('Office | square stone apron facing both cottages')
    approach=unary_union([box(129.355,-87.144,156.662,-58.621),
           box(102.09,-92.376,183.917,-81.052),
           box(124.023,-85.364,161.995,-77.843)])
    x,z=TREE
    approach=approach.difference(box(x-.896,z-.898,x+.896,z+.898))
    g.poly(approach,F,GREY,.427)
    g.box(143.,.081,-85.987,19.709,.298,.751,'tile:#b4aba4')
    for j in range(24):
        x=130.147+1.111*j
        segment=box(x-.008,-85.652,x+.008,-58.686).intersection(approach)
        g.poly(segment,F+.004,'#9b928e')
    for j in range(26):
        z=-59.117-1.034*j
        patch=box(129.416,z-.009,156.604,z+.009).intersection(approach)
        g.poly(patch,F+.005,'#948d87')
    for z in (-59.02,-69.417,-79.73):
        g.flat(143.,z,27.217,.431,F+.013,PINK)
    for x in (129.638,156.371,138.908,147.09):
        g.flat(x,-72.266,.289,26.926,F+.012,'#ac9390')
    g.raw([(142.25,F+.016,-60.372),(143.,F+.016,-61.323),
           (143.75,F+.016,-60.372)],[(0,1,2)],PINK)
    rings(g)
    site.protect(approach,'Office | paved forecourt',.112)
    # Low beds with a break at the access to each old house.
    for sign in (-1,1):
        x=143.+sign*17.263
        g.box(x,.087,-69.336,7.015,.454,17.382,'lawn:#829e53')
        for k in range(26):
            bush(site,143.+sign*14.074,-61.276-k*.63,1.061+.177*cos(k),k%2,.303)
        for k in range(10):
            bush(site,x-2.931+.612*k,-61.145,.982+.178*cos(k),k%2,.297)
        for k in (-1,1):
            boards(g,x+k*2.271,-61.548,
                ('#864442','#d48d64','#c5734a','#cfb28b')if sign<0 else ('#3b6982','#6699b6','#6999ab','#92b7c6'))
        site.place('Office cedar',143.+sign*10.819,.243,-84.217,1.77*sign,.842)
        for k in range(3):
            site.place('Haitang lamp',143.+sign*(8.124 if k else 6.381),F,-79.61+k*7.73,sign,1.017)
        for k in range(4):
            if sign>0 and k==0:continue
            tree(site,x+sign*.307,-64.282-k*5.054,2.203*k,.87+.118*sin(k*5.07),k%3,.318 if k<3 else F)
        parked(site,143.+sign*24.847,-88.297,10,0,F+.008,.764,False,(4,))
    tree(site,*TREE,.765,1.266,0,.184)
    g.box(143.,.063,-59.319,27.369,.306,1.667,'tile:#cbbdb0')
    # The axial paving meets the already modelled walk in front of the
    # two cottage steps. Do not place a second sheet on their landings.
    for x in (134.138,152.067):
        g.beam([x,F-.094,-60.047],[x,.233,-58.449],8.935,.196,'tile:#b4aaa0')
    g.beam([143.,F-.097,-60.047],[143.,.233,-58.449],8.904,.196,'tile:#aeaaa4')

def build(site):
    retire_paths(site)
    forecourt(site)
    return views()

def catalog(byid,add,ref,pose):
    b=byid['L106']
    b['aliases']=list(dict.fromkeys([*b['aliases'],'办公楼前庭','六号楼小广场','办公楼南广场']))

def views():
    doc=read(ROOT/'evidence/sight-square.json')
    return [dict(id=v['id'], code='refine-obs-sightsquare-'+v['key'], title=v['title'],
                 target=v['target'], eye=v['eye'], aspect=v['aspect'], fov=v['fov'],
                 url=doc['sources'][v['source']]['url'], sourceTitle=doc['sources'][v['source']]['title'],
                 description=v['description']) for v in doc['views']]
