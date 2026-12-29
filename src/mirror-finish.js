// The south part of Sky Mirror has a submerged gravel bed and a sunken
// rectangular pipe bank. The north part has a flat paving surface. Only
// the still-water material samples this code. Coordinates are model metres.
export const pondHeader=`
uniform float uJets;
float bankHash(vec2 v){
 vec3 p=fract(v.xyx*vec3(.1031,.103,.0973));
 p+=dot(p,p.yzx+33.33);
 return fract((p.x+p.y)*p.z);
}
vec3 washedStone(vec2 pos,float area){
 vec2 uv=mat2(.972,.235,-.235,.972)*(pos*vec2(6.26,6.88));
 vec2 cell=floor(uv),off=fract(uv),rel=vec2(0.);
 float d0=30.,d1=30.,light=0.;
 for(int i=-1;i<=1;++i) for(int j=-1;j<=1;++j){
  vec2 s=vec2(float(i),float(j));
  vec2 id=cell+s;
  vec2 r=off-s-.13-.74*vec2(bankHash(id),bankHash(id+57.));
  float d=dot(r,r);
  if(d<d0){d1=d0;d0=d;rel=r;light=bankHash(id+333.);}
  else d1=min(d1,d);
 }
 float edge=smoothstep(.002,.145,d1-d0);
 float facing=dot(normalize(vec3(rel*1.82,sqrt(max(.012,1.-3.3*d0)))),normalize(vec3(-.68,.48,.78)));
 float detail=(.47+max(.0,facing)*.83)*(.49+.51*edge)*(.65+.87*light);
 return mix(vec3(.07,.096,.098),vec3(.175,.177,.15)*detail,1.-smoothstep(.071,.36,area));
}
`;

export const pondWaves=`
 vec2 shift=vFlat.xz-vec2(-5.,1.14);
 float south=smoothstep(-40.75,-40.5,vFlat.z);
 float bank=south*smoothstep(.07,.47,max(abs(shift.x)-6.235,abs(shift.y)-17.62));
 float pulse=uJets*south;
 float distJet=max(0.,length(max(abs(shift)-vec2(4.16,10.5),vec2(.0))));
 float annulus=sin(length(shift-vec2(2.1,5.))*10.4+.37*ripple);
 float turb=pulse*(.26+.74*exp(-distJet*.226));
 float aaW=1.-smoothstep(.041,.291,footprint);
 float edgeWave=aaW*(.81*wav+.36*annulus+.23*sin(shift.y*27.3+sin(shift.x*15.)));
 uvR+=vec2(.00053,.0019)*wav*(.14+south);
 uvR+=vec2(.0072,.019)*turb*edgeWave;
`;

export const pondBed=`
 if(bank>.001&&footprint<.36){
  vec2 bed=vFlat.xz+vec2(wav*.018,edgeWave*turb*.053);
  body=mix(body,washedStone(bed,footprint),bank*(.88-.26*turb)*(1.-smoothstep(.117,.36,footprint)));
 }
 // In a fountain composition only the area near the jet array breaks up
 // the long reflected lines of the curtain wall. This is a still frame.
 float spec=pow(max(0.,edgeWave),5.)*.18*turb;
 ref*=1.-.43*turb;
 blend=clamp(blend+(.16*south-.06)*wav-.31*turb,.178,.93);
 body+=vec3(.76,.83,.84)*spec;
 body+=vec3(.122,.154,.157)*turb*(.21+.79*aaW)*exp(-distJet*1.39)*(.74+.3*ripple);
`;
