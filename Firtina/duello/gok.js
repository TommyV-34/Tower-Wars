// Visual assets shared by the game and the offline range.
const artLab={
 "vadi": "Firtina/duello/doku/vadi.webp",
 "burc": "Firtina/duello/doku/burc.webp",
 "cephane": "Firtina/duello/doku/cephane.webp",
 "brass": "Firtina/duello/doku/brass.webp",
 "relics": "Firtina/duello/doku/relics.webp",
 "cast": "Firtina/duello/doku/cast.webp",
 "metal": "Firtina/duello/doku/metal.webp",
 "blast": "Firtina/duello/doku/blast.webp",
 "kutup": "Firtina/duello/doku/kutup.webp",
 "pusula": "Firtina/duello/doku/pusula.webp",
 "kemer": "Firtina/duello/doku/kemer.webp",
 "cekirdek": "Firtina/duello/doku/cekirdek.webp",
 "bilesim": "Firtina/duello/doku/bilesim.webp",
 "bazalt": "Firtina/duello/doku/bazalt.webp",
 "puskuru": "Firtina/duello/doku/puskuru.webp",
 "icePlate": "Firtina/duello/doku/icePlate.webp",
 "seaSpray": "Firtina/duello/doku/seaSpray.webp",
 "breaker": "Firtina/duello/doku/breaker.webp",
 "iceNight": "Firtina/duello/doku/iceNight.webp",
 "fay": "Firtina/duello/doku/fay.webp",
 "yarma": "Firtina/duello/doku/yarma.webp",
 "toprakTozu": "Firtina/duello/doku/toprakTozu.webp",
 "sutunlar": "Firtina/duello/doku/sutunlar.webp",
 "yelve": "Firtina/duello/doku/yelve.webp",
 "kopuk": "Firtina/duello/doku/kopuk.webp",
 "poyraz": "Firtina/duello/doku/poyraz.webp",
 "bulut": "Firtina/duello/doku/bulut.webp",
 "ocak": "Firtina/duello/doku/ocak.webp",
 "girdap": "Firtina/duello/doku/girdap.webp",
 "cephe": "Firtina/duello/doku/cephe.webp",
 "curuf": "Firtina/duello/doku/curuf.webp",
 "tac": "Firtina/duello/doku/tac.webp",
 "kil": "Firtina/duello/doku/kil.webp",
 "kor": "Firtina/duello/doku/kor.webp"
};
const tempest=(()=>{
const ART={
 "daylight": "Firtina/duello/doku/daylight.webp",
 "night": "Firtina/duello/doku/night.webp",
 "nearIsle": "Firtina/duello/doku/nearIsle.webp",
 "farIsle": "Firtina/duello/doku/farIsle.webp",
 "tinyIsle": "Firtina/duello/doku/tinyIsle.webp",
 "stone": "Firtina/duello/doku/stone.webp",
 "city": "Firtina/duello/doku/city.webp",
 "oracle": "Firtina/duello/doku/oracle.webp",
 "lavaField": "Firtina/duello/doku/lavaField.webp"
};
const skySource=`#version 300 es
precision highp float;
uniform sampler2D daylight,night,nearIsle,farIsle,tinyIsle,stone,keeps,cloud,bolt,life;
uniform float t,wind,travel,storm,rain,flash,boltX,zoom,drift,low;
uniform vec2 size;uniform float crackX,fireL,fireR,shearL,shearR,charge,arcX,arcY,rightX,rightY,discharge,bow,bowY,twin;
out vec4 color;
float sat(float x){return clamp(x,0.,1.);}
float ramp(float a,float b,float x){float f=sat((x-a)/(b-a));return f*f*(3.-2.*f);}
float gauss(float x){return exp(-x*x);}
float glow(vec2 p,vec2 r){vec2 z=p/r;return exp(-dot(z,z));}
float noise2(vec2 q){return textureLod(cloud,q,0.).r;}
float grain(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 over(vec3 a,vec4 b){return mix(a,b.rgb,b.a);}
vec3 air;
vec3 island(vec3 bg,sampler2D tex,vec2 p,vec2 center,float w,float haze){
 vec2 uv=(p-center)/w+.5;
 if(any(greaterThan(abs(uv-.5),vec2(.5))))return bg;
 vec4 c=textureLod(tex,uv,low*.65+.85);
 vec3 albedo=c.rgb;
 float lit=ramp(.05,.4,c.r-c.b);
 float rim=1.-textureLod(tex,uv+vec2(.003,-.005),1.4).a;
 vec3 sun=vec3(1.,.83,.6)*ramp(.55,.24,uv.y)*(1.-storm);
 c.rgb*=mix(vec3(1.12,1.09,1.),vec3(.43,.56,1.),storm);
 c.rgb+=sun*(albedo*.32+.084)+lit*vec3(.4,.18,.03);
 c.rgb+=vec3(.66,.64,1.)*(flash*(albedo.b+rim*.75)+.22*rim*storm);
 c.rgb=mix(c.rgb,air,haze);
 return over(bg,c);
}
// Layered turbulent density sampled at successively higher slices of the cloud bank.
vec3 sky(vec2 uv) {
 vec2 toCell=uv-vec2(arcX,arcY);
 float bank=charge*glow(toCell,vec2(.208,.148));
 vec2 pull=bank*toCell;
 if(twin>0.){
   vec2 other=uv-vec2(rightX,rightY);
   float second=charge*glow(other,vec2(.208,.148));
   pull+=second*other;
   bank+=second*(1.-bank);
 }
 uv+=pull*.155+vec2(-pull.y*.087,pull.x*.29);
 vec3 day=textureLod(daylight,uv,low*.45).rgb;
 vec3 dusk=textureLod(night,uv,low*.45).rgb;
 float city=ramp(.06,.26,day.r-day.b)*ramp(.24,.37,uv.y);
 vec2 q=uv*vec2(1.78,1.);
 vec2 eye=q-vec2(1.28,.265);
 float shelf=ramp(.423,.268,uv.y)*ramp(.02,.17,uv.x)*ramp(1.02,.93,uv.x);
 float front=storm+.085*(noise2(q*.68+vec2(.09,t*.004))-.5)*4.*storm*(1.-storm);
 vec3 c=mix(day,dusk*vec3(.79,.926,.89),ramp(-.02,.99,front));
 if(shelf>.001){
   float radius=length(eye*vec2(1.,1.95));
   float spin=.046*t+.58*radius;
   vec2 flow=mat2(cos(spin),-sin(spin),sin(spin),cos(spin))*eye*vec2(.84,1.52);
   float density=0.,rim=0.;
   vec2 f=flow*.58+vec2(-travel*.002,t*.0013);
   for(int i=0;i<5;i++){
     float layer=float(i);
     vec2 pt=f+vec2(.17,.13)*layer+vec2(.009,-.002)*layer*sin(t*.13+radius*4.);
     float g=noise2(pt)+.09*cos(27.*radius+layer*.28-t*.23);
     float d=ramp(.37,.72,g)*(1.-density)*.54;
     rim+=d*(g-noise2(pt+vec2(-.01,.018)));
     density+=d;
     if(low>.5 && i==2)break;
   }
   vec3 shadow=mix(vec3(.043,.082,.143),vec3(.034,.057,.121),storm);
   vec3 edge=mix(vec3(.86,.85,.96),vec3(.64,.52,1.),storm);
   c=mix(c,shadow,density*shelf*.69);
   c+=edge*shelf*(max(0.,rim)*1.17+.092*density);
   // Backlit spiral billows under the shelf, advancing independently of the base paintings.
   vec2 A=flow*vec2(.86,.94)+vec2(t*.003,.0);
   float billow=noise2(A)+.37*noise2(A*2.8+vec2(.0,.017*t))+.16*noise2(A*7.2);
   float cover=ramp(.61,.98,billow+.07*sin(radius*43.-t*.48));
   float silver=ramp(.45,.72,billow)*(1.-ramp(.7,.98,billow));
   vec3 halo=mix(vec3(.43,.52,.71),vec3(.326,.343,.81),storm)*silver;
   c=mix(c,shadow+halo*.47,cover*shelf*.32);
   c+=halo*.112*shelf;
   c*=1.-bank*.55;
   c+=vec3(.47,.31,.98)*bank*(silver*.47+max(0.,rim)*2.1);
   c+=vec3(.64,.46,1.)*discharge*bank*(.19+.58*silver);
   c+=storm*vec3(.042,.05,.119)*shelf*gauss((radius-.38)/.23)*(.58+.42*sin(t*1.33+flow.x*16.));
   c+=vec3(.4,.28,.89)*flash*shelf*(.21+density*.25);
 }
 float shaft=noise2(vec2((uv.x+uv.y*.63)*2.9-t*.009,.172+t*.001));
 float bloom=glow(q-vec2(1.28,.24),vec2(.37,.48));
 c+=vec3(1.,.894,.77)*bloom*(1.-storm)*shaft*.22;
 c+=vec3(.99,.64,.22)*city*(.28+.13*sin(t*3.+q.x*260.));
 c+=vec3(.69,.6,1.)*flash*(.45*glow(q-vec2(1.78*boltX,.315),vec2(.31,.19))+.12*c.b);
 return c;
}
float rainBand(vec2 p,float scale,float v){
 // Integrate wind displacement. A turn cannot teleport drops across the frame.
 vec2 b=(p-vec2(travel*.85,t)*v)*scale;
 b.x-=(mod(b.y,22.22222)-11.11111)*wind*.85;
 b*=vec2(.39,.045);
 vec2 cell=floor(b);
 float seed=grain(cell);
 vec2 w=fract(b);
 float x=abs(w.x-.09-seed*.82);
 return ramp(.047,.002,x)*ramp(.0,.29,w.y)*ramp(.92,.4,w.y)*ramp(.48,.91,fract(seed*643.17));
}
// The painted skyline stays fixed. Transport soot and heat in separate layers.
uniform sampler2D city,oracle;
uniform highp sampler3D ashCells;
uniform float ash,eruption;
float sootField(vec2 p){
 float f=noise2(p);
 f=.67*f+.33*noise2(p*2.13+vec2(.213,.32));
 return low>.5?f:.81*f+.19*noise2(p*4.73);
}
uniform sampler2D lavaField;
// Transported column density and directional lighting. The ash slows down
// away from the throat. The edge curls outward as the leading head rises.
float ashNoise(vec3 p){
 return textureLod(ashCells,p/64.,0.).r;
}
float pressure(float t0){
 return .78*gauss((t0-.19)/.24)+.41*gauss((t0-.63)/.24)
       +.21*gauss((t0-1.)/.23)+.61*gauss((t0-1.42)/.25)+.35*gauss((t0-1.86)/.27);
}
vec4 ashColumn(vec2 q,float age,float power){
 float h=max(q.y,0.);
 float front=470.*(1.-exp(-1.48*age));
 float head=h-front+62.;
 float cap=gauss(head/65.);
 float climb=age*100.+65.*(1.-exp(-3.*age));
 float drive=pressure(age-h*.004);
 float radius=25.+.415*h+50.*cap+drive*27.;
 float axis=q.x+.065*h-21.*sin(.018*h-age*1.7)*ramp(10.,225.,h);
 if(abs(axis)>1.58*radius||h>front+97.||q.y<0.)return vec4(0.);
 float scale=1./(31.+.103*h);
 vec4 plume=vec4(0.);
 int layers=low>.5?5:11;
 for(int i=0;i<11;i++){
  if(i>=layers||plume.a>.986)break;
  float z=(float(i)+.5)/float(layers)*2.-1.;
  vec2 section=vec2(axis/radius,z);
  float r2=dot(section,section);
  float roll=.29*sin(age*1.46+h*.019);
  vec3 parcel=vec3(axis,z*radius,h-climb*(1.-.145*r2));
  parcel.xy+=vec2(-z,axis/radius)*roll*radius;
  vec3 u=parcel*scale;
  float f=ashNoise(u);
  float m=ashNoise(u*2.12+vec3(f,-f,age*.41));
  float d=ashNoise(u*4.81+vec3(-m,.36*f,m));
  float fine=ashNoise(u*11.51+vec3(d,m,f));
  float cell=.47*f+.28*m+.16*d+.09*fine;
  float shell=.68-r2+(cell-.5)*2.76;
  float leading=ramp(front+37.,front-51.,h+(cell-.5)*117.);
  float density=ramp(-.28,.38,shell)*leading*ramp(0.,48.,h);
  float thickness=1.-exp(-density*7.9/float(layers));
  float rim=ramp(.21,1.12,r2)*ramp(-.56,.82,section.x-z*.42);
  float scatter=(.12+.25*cell+.39*rim)*(.37+.47*d+.29*fine);
  vec3 soot=vec3(.032,.025,.032)+vec3(.74,.63,.56)*scatter;
  float ember=power*gauss(h/158.)*ramp(.27,.83,d+.3*m);
  soot+=vec3(.76,.119,.009)*ember*(.12+.66*ramp(.19,.62,cell));
  plume+=(1.-plume.a)*thickness*vec4(soot,1.);
 }
 return plume;
}
// Each 336x240 sample covers 420x300 units around the mouth. R is the
// projected mass, G radiance, B indirect light. Clamp each sample to its
// own texel centers so the neighboring phase cannot leak into the sky.
vec3 lavaSlice(vec2 uv,float idx){
 vec2 cell=vec2(mod(idx,10.),floor(idx*.1));
 return textureLod(lavaField,(cell+uv)*.1,0.).rgb;
}
vec3 liquid(vec2 q,float age){
 if(age>=3.3||abs(q.x)>=210.||q.y< -10.)return vec3(0.);
 vec2 p=vec2(.5+q.x/420.,(289.-q.y)/300.);
 vec2 guard=vec2(.5/336.,.5/240.);
 vec2 uv=clamp(p,guard,1.-guard);
 float t0=age*30.,k=floor(t0);
 vec3 v=mix(lavaSlice(uv,k),lavaSlice(uv,k+1.),fract(t0));
 return max(vec3(0.),v-.009)*ramp(210.,184.,abs(q.x))*ramp(288.,268.,q.y)*ramp(3.3,2.98,age);
}
vec3 caldera(vec3 c,vec2 uv,float age){
 vec2 at=uv*vec2(1672.,941.);
 vec2 q=vec2(at.x-574.,286.-at.y);
 if(abs(q.x)>435.||q.y< -181.)return c;
 float hot=ramp(-.54,.02,age)*ramp(3.36,2.12,age);
 float flash=ramp(0.,.083,age)*exp(-max(0.,age-.067)*4.7);
 float surge=pressure(age);
 float lip=q.y+q.x*.145-1.+3.5*(noise2(at*.022)-.5);
 float lamp=glow(q,vec2(157.,69.))*(.12*hot+.31*flash+.19*surge);
 c+=vec3(1.,.265,.046)*lamp*(.5+c.r);
 c+=vec3(.38,.097,.012)*glow(q,vec2(50.,13.))*hot;
 if(age<=0.)return c;
 float settle=ramp(3.9,2.61,age);
 float h=max(0.,q.y);
 float slope=ramp(-174.,-48.,q.y)*ramp(314.,154.,abs(q.x));
 float occlude=ramp(-1.6,1.9,lip);
 float bounce=glow(q-vec2(0.,138.),vec2(304.,230.))*ramp(435.,324.,abs(q.x))*ramp(-181.,-83.,q.y);
 c*=1.-.32*bounce*ramp(.0,.48,age)*settle;
 c+=vec3(.49,.217,.065)*flash*bounce*(.26+c.r);
 if(abs(q.x)>312.||q.y< -174.)return c;
 vec3 rock=textureLod(oracle,uv,.21*low).rgb;
 float rough=noise2(at*.0037);
 float flank=ramp(253.,121.,abs(q.x+12.*(rough-.5)))*slope;
 float buried=flank*ramp(3.,-2.,lip)*ramp(.0,.19,age)*settle;
 float seam=ramp(.26,.62,rock.r-rock.b)*ramp(.49,.94,rock.r);
 float runoff=ramp(0.,.4,age+q.y*.008)*ramp(3.84,2.38,age);
 vec3 wall=rock*(.87+.098*surge)+vec3(.05,.046,.04);
 wall+=vec3(.48,.18,.04)*seam*runoff*noise2(at*vec2(.031,.008)-vec2(0.,age*.44));
 c=mix(c,wall,buried);
 if(q.y< -47.)return c;
 // Painted distant ash is partly eclipsed by the rolling near plume.
 // None of the fountain is sampled from the original illustration.
 // The downwind rim releases first. Rising pockets shade and then
 // uncover the distant cloud without moving the underlying painting.
 vec3 billow=vec3(q.x*.016,h*.016-age*1.42,age*.27);
 float fold=ashNoise(billow);
 float swelling=.6*fold+.4*ashNoise(billow*2.75+fold);
 float cloudHeight=h+74.*(swelling-.5);
 float cover=ramp(62.,171.,cloudHeight)*ramp(213.,110.,abs(q.x));
 float rising=ramp(h-42.,h+41.,470.*(1.-exp(-1.48*age)));
 float cool=ramp(.84,.38,rock.r-rock.b);
 vec3 ambient=mix(vec3(.28,.094,.049),rock,cool);
 float underside=cover*ramp(316.,124.,h);
 ambient*=.79+.42*swelling;
 ambient+=vec3(.38,.081,.014)*underside*surge*ramp(.36,.72,swelling);
 float drift=ramp(2.13,2.87,age);
 float detach=ramp(236.*drift-59.,236.*drift+49.,cloudHeight);
 c=mix(c,ambient,cover*rising*settle*detach);
 float glowPower=hot*(.36+surge);
 vec4 fog=ashColumn(q,age,glowPower);
 float air=settle*occlude*detach*(1.-(.41+.54*swelling)*cover*hot);
 c=c*(1.-air*fog.a)+fog.rgb*air;
 vec3 v=liquid(q,age);
 // Opaque scoria move with the hot plume and cast broken shadows.
 // Close to the vent the mixture is dense and coherent. At the top
 // its thin strands entrain ash at a much higher rate.
 float slip=q.x/(.49*h+22.);
 float flight=(644.-sqrt(max(64.,414736.-1544.*h)))/772.;
 float phase=age-flight;
 vec3 parcel=vec3(3.4*slip,-6.1*phase,age*.34+slip*.45);
 float pockets=ashNoise(parcel);
 float scoria=ashNoise(parcel*2.68+vec3(pockets,-pockets,pockets));
 float grain=ashNoise(parcel*7.1+scoria);
 float peel=.40*pockets+.37*scoria+.23*grain;
 float mass=v.r,halo=v.b;
 float flux=v.g*mix(1.02,.24+1.43*ramp(.32,.74,peel),ramp(2.,100.,h));
 float crust=ramp(.1,.74,mass)*ramp(.52,.16,flux);
 float tip=glow(q,vec2(34.,16.))*hot;
 float transmission=occlude*settle;
 c=mix(c,vec3(.109,.057,.039),crust*.85*transmission);
 float ashLight=glow(q,vec2(113.+.31*h,126.))*glowPower;
 c+=vec3(.42,.083,.007)*ashLight*(.32+.39*rough)*ramp(-47.,0.,q.y);
 c+=vec3(.63,.113,.004)*halo*transmission*(.41+.74*scoria);
 vec3 lava=mix(vec3(.18,.046,.013),vec3(1.,.293,.033),ramp(.16,.69,flux));
 lava=mix(lava,vec3(1.,.921,.437),ramp(.61,1.15,flux));
 float core=glow(q,vec2(52.,57.));
 float luminous=flux*(.31+.69*ramp(.07,.52,flux));
 float weight=ramp(.03,.69,flux)*transmission;
 c=mix(c,lava,weight);
 c+=vec3(.44,.158,.024)*luminous*core*transmission;
 // At high pressure, a second, hotter phase entrains small drops inside
 // the dark folds. A cooler stream slows down and disappears into the ash.
 float gas=ramp(.05,.65,halo)*ramp(.37,.81,peel)*ramp(.01,.28,flux);
 c+=vec3(.59,.189,.016)*gas*transmission;
 c+=vec3(.69,.29,.047)*tip*(.27+.72*surge);
 return c;
}
vec3 ashValley(vec2 uv){
 vec3 base=textureLod(city,uv,.43*low).rgb;
 vec2 p=uv*vec2(1.77778,1.);
 float heat=storm, pulse=.5+.5*sin(.94*t);
 float street=ramp(.87,.83,uv.y);
 // Through the eclipse the sky progressively darkens; stone holds a warm rim.
 vec2 sun=p-vec2(1.211,.086);
 float corona=gauss((length(sun)-.025)/.016);
 float skyMask=ramp(.34,.13,p.y)*ramp(.25,.53,p.x)*ramp(1.57,1.31,p.x);
 float shaft=sootField(vec2(p.x+.72*p.y-t*.012,p.y*.11+t*.003));
 float shade=sootField(p*vec2(.73,1.3)-vec2(travel*.008,t*.001));
 vec3 c=base*mix(vec3(1.),vec3(.92,.775,.677),heat*(.73+.27*skyMask));
 float late=ramp(.54,.98,heat);
 c*=1.+skyMask*((shade-.5)*.39-.34*heat);
 c+=vec3(.39,.12,.033)*skyMask*heat*(.1+base.r*.39)*ramp(.06,.3,p.y);
 c+=vec3(1.,.49,.12)*corona*(.08+.12*pulse+.14*heat);
 if(dot(sun,sun)<.026){
  float r=length(sun);
  vec2 dir=sun/max(r,.0001);
  float flame=noise2(dir*.42+t*.025)+.39*noise2(dir*1.8-t*.061);
  float fire=gauss((r-.025)/(.004+.007*flame));
  c*=1.-(.18+.67*heat)*ramp(.026,.021,r);
  c+=vec3(1.,.23,.029)*late*(.28*gauss(r/.065)+fire*.44)*ramp(.019,.025,r);
  c+=vec3(1.,.6,.17)*gauss((r-.0249)/.0015)*(.4+.39*flame);
 }
 c+=vec3(1.,.72,.43)*glow(p-vec2(.809,.222),vec2(.233,.267))*
    (shaft-.45)*(.33-.14*heat);
 // Lava pours over the terraces, then runs along the valley floor. The
 // luminance and chroma mask excludes sky, banners, roads and stone.
 float molten=ramp(.59,.92,base.r)*ramp(.25,.52,base.r-base.b)*ramp(.09,.22,p.y);
 if(heat>.015&&p.y>.22&&base.r>.32){
  vec2 d=vec2(1.6+heat*2.6,1.1+heat*1.7)/vec2(1672.,941.);
  vec3 nearLava=max(texture(city,uv+vec2(d.x,0)).rgb,texture(city,uv-vec2(d.x,0)).rgb);
  nearLava=max(nearLava,max(texture(city,uv+vec2(0,d.y)).rgb,texture(city,uv-vec2(0,d.y)).rgb));
  float spread=ramp(.68,.96,nearLava.r)*ramp(.32,.63,nearLava.r-nearLava.b);
  c+=heat*spread*vec3(.37,.083,.01)*(.65+.35*shade);
 }
 if(molten>.003){
  float river=ramp(.67,.8,p.y);
  vec2 speed=mix(vec2(.0,.33),vec2(.3,.032),river);
  vec2 flow=p*mix(vec2(12.,3.2),vec2(3.,18.),river)-speed*t;
  float stream=noise2(flow)+.44*noise2(flow*1.91-vec2(.012,.13)*t);
  c+=vec3(.84,.51,.115)*molten*(1.26*(stream-.69)+.56*heat+.094*pulse);
 }
 float stone=glow(p-vec2(.346,.357),vec2(.206,.154));
 float fissure=ramp(.28,.54,base.r-base.g)*ramp(.54,.92,base.r);
 c+=vec3(1.,.17,.025)*stone*fissure*(.13+.78*heat+.22*sin(2.4*t+p.y*22.));
 // Before the pressure breaks, the only smoke is the plume in the landscape.
 if(eruption>-.54&&eruption<3.9)c=caldera(c,uv,eruption);
 float shelf=ramp(.27,.57,p.y)*street;
 float dust=sootField(p*vec2(1.21,4.7)+vec2(.035*t,.008*t));
 float bank=gauss((p.y-.63-.054*sin(6.*p.x+t*.22)-.069*(shade-.5))/.112);
 c=mix(c,mix(vec3(.86,.75,.675),vec3(.68,.562,.512),heat),
       shelf*ramp(.31,.72,dust)*(.05+.17*bank+.045*heat));
 float basin=gauss((p.y-.85)/.118);
 c+=vec3(.89,.204,.028)*basin*(.025+.105*heat)*(.53+.48*shade);
 // Elemental overlays still light the volcanic rock.
 c+=vec3(.52,.34,.93)*charge*glow(uv-vec2(arcX,.19),vec2(.17,.145))*(.32+.45*discharge);
 c+=vec3(.59,.41,.88)*discharge*glow(uv-vec2(arcX>.5?.935:.065,.845),vec2(.121,.06));
 c+=vec3(1.,.22,.025)*(uv.x<.5?fireL:fireR)*glow(vec2(abs(uv.x-.5),uv.y)-vec2(.175,.713),vec2(.056,.144));
 c*=1.-.45*gauss((uv.x*1600.-crackX)/86.)*ramp(.815,.862,p.y);
 return over(c,texture(life,uv));
}

void main(){
 vec2 uv=gl_FragCoord.xy/size;uv.y=1.-uv.y;
 vec2 p=(uv-.5)*vec2(19.2,10.8);
 if(fireL+fireR>0. && uv.y>.26 && uv.y<.87){
   float hot=(uv.x<.5?fireL:fireR)*gauss((abs(uv.x-.5)-.175)/.041)*ramp(.26,.54,uv.y);
   p.x+=hot*(noise2(vec2(uv.x*1.6,uv.y*.9+t*.15))-.5)*.17;
 }
 vec2 original=p;
 vec2 deflectRain=vec2(0.);
 if(shearL+shearR>0. && uv.y>.29 && uv.y<.88){
   float h=(.88-uv.y)*1.75;
   float sideFlow=uv.x<.5?1.:-1.;
   float d=sideFlow*(uv.x-.5)+.2-bow*gauss((uv.y-bowY)/.13);
   d+=(48.*(h-.35)*(h-.35)+41.*h*h*h*h-8.-6.*sin(h*9.-t*3.1))/1600.;
   float weight=(uv.x<.5?shearL:shearR)*ramp(.01,.12,h)*(1.-ramp(.77,1.,h));
   if(abs(d)<.115&&weight>0.){
    float ripple=noise2(vec2(d*4.7,h*.77-.38*t))-.5;
    float lane=d+.009*ripple+.003*sin(19.*h-4.*t);
    float front=weight*gauss(lane/.031);
    p.xy+=front*vec2(sideFlow*(lane*15.+.124*sin(198.*lane+11.*h-t*3.)),.36*ripple);
    deflectRain=weight*gauss(d/.059)*vec2(-sideFlow*(.46+.21*sin(h*5.1)),.24*ripple);
   }
 }
 vec2 q=p/(1.+(zoom-1.)*.35)+vec2(9.6,5.4+drift*.18);
 if(ash>.5){color=vec4(ashValley(uv),1.);return;}
 vec3 c=sky(q/vec2(19.2,10.8));
 float beams=noise2(vec2(.16*(q.x-.81*q.y)-.013*t,.73+t*.0018));
 float breakLight=glow(vec2(q.x-.81*q.y-1.76,q.y-.54),vec2(2.62,4.2));
 float rays=ramp(.23,.74,beams)*breakLight*(1.-storm);
 c+=vec3(.98,.82,.54)*rays*.23;
 vec4 arc=texture(bolt,q/vec2(19.2,10.8));
 c+=arc.rgb*arc.a;
 air=mix(vec3(.604,.66,.794),vec3(.22,.306,.533),storm)+flash*vec3(.15,.12,.26);
 vec2 m=p/(1.+(zoom-1.)*.69)+vec2(9.6,5.4+drift*.41);
 c=island(c,tinyIsle,m,vec2(14.61,3.76+.036*sin(t*.27)),1.426,.59);
 c=island(c,farIsle,m,vec2(16.95,2.87+.073*sin(t*.38+1.)),3.036,.34);
 vec2 mist=q*vec2(.046,.11)-vec2(travel*.008,t*.003);
 float fog=noise2(mist)+.38*noise2(mist*2.45-vec2(.082,t*.006));
 float veil=ramp(.5,.98,fog)*ramp(2.5,7.,q.y);
 float fogline=q.y+deflectRain.y*2.7-7.73-.59*sin(.73*q.x+t*.174)-.27*sin(1.52*q.x-t*.28);
 float curl=noise2(.11*q-vec2(travel*.023,t*.008))+.46*noise2(.23*q-vec2(travel*.037,t*.013));
 vec3 mistLight=mix(vec3(.83,.841,.91),vec3(.36,.43,.667),storm);
 c=mix(c,mistLight,gauss(fogline/.56)*ramp(.42,.92,curl)*.57);
 c=mix(c,air,veil*(.48+.33*storm));
 c=island(c,nearIsle,m,vec2(3.05,2.145+.052*sin(t*.51)),3.608,.174);
 c+=vec3(1.,.86,.61)*rays*.19;
 c=mix(c,air,ramp(.63,1.,fog)*ramp(.2,4.,q.y)*.14);
 if(rain>.0){
   float curtains=noise2(vec2((q.x-q.y*wind*.37)*.152-travel*.067,t*.005));
   c=mix(c,air,rain*ramp(.28,.88,curtains)*ramp(1.,4.7,q.y)*.32);
   c+=vec3(.76,.85,1.)*rain*rainBand(q+deflectRain,20.,5.)*.16;
 }
 vec2 z=original+vec2(9.6,5.4);
 float mid=clamp((z.x-5.16)/8.88,0.,1.);
 z.y-=.012*(38.*sin(3.14159*mid)+(mid>0.&&mid<1.?7.*sin(mid*14.):0.))+.225;
 float quake=gauss((z.x-crackX)/1.19);
 z.y+=quake*(.49+.1*sin(18.*z.x)+.08*sin(32.*z.x));
 if(z.y>8.55){
   vec2 st=(z-vec2(9.6,9.9))/vec2(21.,2.7)+.5;
   vec4 rock=textureLod(stone,st,.33+low*.6);
   float pool=noise2(z*vec2(.31,2.81)+vec2(.0,.03*sin(t*1.5)))*.58+.42*noise2(z*vec2(.91,7.52));
   float wet=ramp(8.94,9.08,z.y)*ramp(9.44,9.31,z.y)*ramp(.5-.05*rain,.72-.057*rain,pool)*ramp(.064,.31,rock.b);
   float shade=gauss((z.x-1.56)/1.59)+gauss((z.x-17.62)/1.63);
   float gate=gauss((z.x-1.56)/.38)+gauss((z.x-17.62)/.38);
   rock.rgb*=mix(vec3(.85,.94,1.),vec3(.32,.433,.764),storm)*(1.-shade*.68);
   rock.rgb+=wet*(vec3(.58,.66,1.)*(.21+.23*rain+.52*flash)*(.33+.67*gauss((z.x-19.2*boltX)/2.5))+vec3(1.,.26,.04)*gate*.64);
   rock.rgb+=vec3(.49,.57,.92)*flash*min(.3,rock.b)*.65;
   rock.rgb+=vec3(.49,.46,.94)*discharge*gauss((z.x-(arcX>.5||(twin>0.&&z.x>9.6)?17.5:1.7))/2.1)*(wet*.84+rock.b*.73); rock.rgb*=1.-.47*quake; rock.rgb+=vec3(.18,.21,.22)*quake*gauss((z.y-9.12)/.07); c=over(c,rock);
 }

 if(z.y>9.62){
   float depth=z.y-9.59;
   float stream=0.;
   for(int j=0;j<4;j++){
     float id=float(j);
     float h=z.x-(4.44+id*3.81+wind*depth*depth*.43+.013*sin(depth*7.-t*3.+id));
     if(abs(h)>.19)continue;
     float d=noise2(vec2(h*1.37,id*.371+depth*.28-t*.83));
     stream+=gauss(h/(.036+depth*.041))*ramp(.3,.73,d)*ramp(1.32,.06,depth);
   }
   c+=vec3(.37,.49,.77)*stream*(.34+.57*rain+flash*.42);
 }
 vec4 living=texture(life,uv);
 c=over(c,living);
 c=mix(c,air,.52*ramp(9.6,11.,z.y)*ramp(.18,.96,fog));
 if(rain>.0){
    float drops=rainBand(q+deflectRain,10.,8.6)*.155+rainBand(q+deflectRain+4.5,6.,11.4)*.113;
    c+=vec3(.73,.83,1.)*rain*drops*(.72+.5*flash);
 }
 c*=1.-.23*dot(uv-.5,uv-.5)*1.65;
 c+=.012*(grain(gl_FragCoord.xy)-.5);
 color=vec4(c,1.);
}
`;
const $=id=>document.getElementById(id), canvas=$('world'), gl=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:false,powerPreference:"low-power"});
const {sin,cos,exp,abs,floor,PI}=Math, tau=PI*2, mix=(a,b,q)=>a+(b-a)*q, sat=x=>Math.max(0,Math.min(1,x)), fract=x=>x-floor(x);
const smooth=(a,b,x)=>{let f=sat((x-a)/(b-a));return f*f*(3-2*f)};
function rng(seed){return ()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}}
function makeNoise(n){
 const rnd=rng(1351),a=new Float32Array(n*n);
 let weight=.48;
 for(let e=4;e<=n;e*=2){
   const l=Float32Array.from({length:e*e},()=>rnd()-.5);
   for(let y=0;y<n;y++){
     const j=y*e/n,b=floor(j)*e,c=(b+e)%(e*e),v=smooth(0,1,fract(j));
     for(let x=0;x<n;x++){
       const i=x*e/n,h=floor(i),k=(h+1)%e,u=smooth(0,1,fract(i));
       a[y*n+x]+=mix(mix(l[b+h],l[b+k],u),mix(l[c+h],l[c+k],u),v)*weight;
     }
   }
   weight*=.635;
 }
 return Uint8Array.from(a,x=>255*sat(.5+x*1.38));
}
const plane=()=>document.createElement('canvas'), skyFx=plane(), groundFx=plane(), brush=groundFx.getContext('2d'), thunder=skyFx.getContext('2d');
skyFx.width=1920;skyFx.height=1080;
const textures={}, locs={};
let program,low=0;
function bind(name){
 const x=textures[name];gl.activeTexture(gl.TEXTURE0+x.unit);gl.bindTexture(gl.TEXTURE_2D,x.obj)
}
function upload(name,source,initial=false){
 if(initial){
   textures[name]={unit:Object.keys(textures).length,obj:gl.createTexture()};bind(name);
   gl.uniform1i(gl.getUniformLocation(program,name),textures[name].unit);
   const repeat=name==='cloud',mip=!repeat&&!['life','bolt','lavaField'].includes(name);
   for(let p of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,p,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
   if(repeat){gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,512,512,0,gl.RED,gl.UNSIGNED_BYTE,source);return}
 }else bind(name);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,source);
 if(initial&&!['life','bolt','lavaField'].includes(name))gl.generateMipmap(gl.TEXTURE_2D)
}
async function setup(){
 if(!gl)throw Error('Bu sahne için WebGL 2 ve donanım hızlandırması gerekli.');
 program=gl.createProgram();
 for(let [type,code] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}'],[gl.FRAGMENT_SHADER,skySource.trim()]]){
   const shader=gl.createShader(type);gl.shaderSource(shader,code);gl.compileShader(shader);
   if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
   gl.attachShader(program,shader)
 }
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);
 await Promise.all(Object.entries(ART).map(async([name,url])=>{
   upload(name,imgs[name]||emptyTile,true)
 }));
 upload('cloud',makeNoise(512),true);installAshVolume();upload('life',groundFx,true);upload('bolt',skyFx,true);
 for(let k of 'size t storm rain wind travel zoom drift low flash boltX crackX fireL fireR shearL shearR charge arcX arcY rightX rightY discharge bow bowY twin ash eruption'.split(' '))locs[k]=gl.getUniformLocation(program,k);
}
function resize(w){
 w=Math.round(w/16)*16;
 if(w===canvas.width)return;

 canvas.width=w;canvas.height=w*9/16;
 groundFx.width=16*Math.round(w*.8/16);groundFx.height=groundFx.width*9/16;
 gl.viewport(0,0,w,w*9/16);gl.uniform2f(locs.size,w,w*9/16)
}
const rnd=rng(827), range=(a,b)=>mix(a,b,rnd());
const motes=Array.from({length:920},()=>[rnd(),range(-1,1),range(-1,1),rnd()]);
const tufts=Array.from({length:24},()=>[range(315,1600),range(902,937),range(6,22)]);
let wind=.42,storm=0,travel=0,clock=0,impact=null,wait=0,serial=0,skyFrame=0,target=0;
let drawnRain=0;
function visibleStorm(){return Math.max(storm,paint.signals?.twin||0)}
function weather(t){
 const age=impact?t-impact.start:99,hit=age<1.4?{...impact,age}:null;
 const storm=visibleStorm(),pulse=paint.signals?.twin?paint.signals.discharge*.55:0;
 if(iceMap)return {t,wind,storm,ice:true,flash:0,hit:null,zoom:1,drift:0};
 if(groveMap)return {t,wind,storm,flash:0,hit:null,zoom:1,drift:0};
 return {...paint.signals,t,wind,storm,travel,shearL:paint.shearL||0,shearR:paint.shearR||0,fireL:paint.fireL||0,fireR:paint.fireR||0,crackX:window.valleyState?.().crackX??-20,rain:drawnRain,zoom:1,drift:0,low,
    ash:ashMap?1:0,boltX:hit?.x??.65,flash:hit?hit.force*(.68*exp(-age*6)+.32*exp(-age*2)):pulse,hit}
}

let arcActive=false;
function lightning({hit}){
 if(!hit&&!arcActive)return;
 let ctx=thunder;ctx.clearRect(0,0,1920,1080);arcActive=!!hit;
 if(hit&&hit.age<1.3){
   let {age,x,y,force,i}=hit,random=rng(103+i*988),amp=force*exp(-age*4.6);
   ctx.save();ctx.globalCompositeOperation='lighter';
   const lines=[];
   function branch(x1,y1,x2,y2,w,depth){
     const len=Math.hypot(x2-x1,y2-y1),nodes=Math.max(4,Math.ceil(len/3.9)),p=new Path2D();
     p.moveTo(x1,y1);
     let ang=random()*6,side=random()>.5?1:-1;
     for(let j=1;j<=nodes;j++){
       let m=j/nodes,v=Math.sin(m*PI)*(len*.061*sin(m*10+ang)+len*.048*sin(m*4)+len*.021*sin(m*35+ang)+len*.027*(random()-.5));
       let X=mix(x1,x2,m)+v*(y2-y1)/len,Y=mix(y1,y2,m)-v*(x2-x1)/len;
       p.lineTo(X,Y);
       if(depth>0&&random()<.064&&j<nodes*.84){
         let l=len*(.15+.25*random()),a=Math.atan2(y2-y1,x2-x1)+side*(random()+.31);
         branch(X,Y,X+l*cos(a),Y+l*sin(a),w*.51,depth-1);side*=-1
       }
     }
     lines.push([p,w])
   }
   let ex=x*1920,ey=y*1080,sx=ex+(random()-.5)*301,sy=ey-224;
   branch(sx,sy,ex,ey,1.79,2);
   for(let k=0;k<4;k++)branch(sx,sy,sx+(k%2?1:-1)*(125+random()*373),sy-random()*180,.93,2);
   for(const [spread,opacity,col] of [[22,.065,'#7451ff'],[8,.23,'#8269ff'],[3,.39,'#bc96ff'],[1,1,'#fffcff']]){
     ctx.strokeStyle=col;ctx.globalAlpha=opacity*amp;ctx.lineJoin='round';
     for(const [path,w] of lines){ctx.lineWidth=w*spread;ctx.stroke(path)}
   }
   for(const [X,Y,r] of [[ex,ey,100],[sx,sy,220]]){
     const g=ctx.createRadialGradient(X,Y,0,X,Y,r);
     g.addColorStop(0,'#ffffff');g.addColorStop(.22,'#a084ff88');g.addColorStop(1,'#7766ff00');
     ctx.globalAlpha=amp;ctx.fillStyle=g;ctx.fillRect(X-r,Y-r,r*2,r*2)
   }
   ctx.restore()
 }
 upload('bolt',skyFx)
}
function waterfall(ctx,{t,wind,storm,flash}){
 ctx.save();ctx.translate(378,225+5.2*sin(.51*t));
 ctx.globalCompositeOperation='lighter';
 ctx.fillStyle=storm>.68?'#bbdcff':'#e3f4ff';
 const gust=wind*1.16;
 for(let i=0;i<(low?510:920);i++){
   const [phase,h,k,s]=motes[i],v=fract(phase+t*(.418+.093*s)),d=v*v;
   const stream=d*(.4+.6*v),direction=gust;
   let x=h*(8+16*d)+stream*(direction*338+k*52)+8*v+sin(t*4-v*8)*v*7+cos(t*7-v*14)*v*3;
   let y=v*273-d*106+v*4*sin(h*12+t)+k*d*55+h*d*28-abs(wind)*d*68;
   ctx.globalAlpha=sat((.060+flash*.032)*(1.-v)*(1.-v*.12)*(low?1.62:1.));
   const w=.68+s*2.14+5*d;
   ctx.beginPath();ctx.ellipse(x,y,w,5+v*6,-Math.atan(direction*d*5.6),0,tau);ctx.fill();
 }
 for(let i=0;i<250;i++){
   const [phase,h,k,s]=motes[i],q=fract(phase+t*.32),direction=gust;
   ctx.globalAlpha=.65*sin(q*PI);
   ctx.fillRect(h*9+q*q*(direction*296+72*k)+q*17,q*278-q*q*(95+abs(wind)*71-h*65)+k*13,1+s,.83+s)
 }
 ctx.restore()
}
function flock(g,{t}){
 for(let i=0;i<13;i++){
   let [v,h,j,w]=motes[i],f=(t-6-v*6)/25;
   if(f<0||f>1)continue;
   const x=320+1300*f+40*j,y=445+124*sin(PI*f)+41*h+8*cos(t*.93+v*4);
   let wing=sin(t*(9+v*5)+v*43)*3.9-1.2;
   g.save();g.translate(x,y);g.scale(.5+w*.72,.5+w*.72);
   g.globalAlpha=.78*smooth(0,.24,f)*smooth(1,.85,f);g.strokeStyle='#132139';g.lineWidth=1.45;
   g.beginPath();g.moveTo(-7,wing);g.quadraticCurveTo(-2,wing*.36-1,0,1.3);g.quadraticCurveTo(3,wing*.51-1,7,wing);g.stroke();g.restore()
 }
}
const silkColors=Array.from({length:4},()=>new Map());
function standard(g,x,y,dir,{wind,t,storm,flash}){
 g.save();g.translate(x,y);
 const metal=g.createLinearGradient(-2,0,2,0);
 ['#241520','#ffdb8f','#9a5c1e','#281c13'].forEach((c,j)=>metal.addColorStop(j/3,c));
 g.fillStyle=metal;g.fillRect(-2,-8,4,dir?89:76);g.fillStyle='#efbe63';g.beginPath();g.arc(0,-9,3,0,tau);g.fill();
 g.strokeStyle='#eeb764';g.lineWidth=2;g.beginPath();g.arc(0,-14,7,.36,5.58);g.stroke();
 const L=(dir?161:174),lift=abs(wind),f=t*(4.6+lift*2.13)+dir*1.2;
 const breeze=wind;
 function pt(u,v){
    if(!lift){
      const fall=1-Math.exp(-6*u),sway=1.8*u*sin(t*1.4+dir-u*3);
      return [fall*(36-23*v)+sway,82*u+v*(31-21*u)+3*sin(u*6)]
    }
    let w=breeze;let ext=w/Math.sqrt(.035+w*w);
    let phase=f-u*8+v*.52;
    let width=(35-19*u)*(1-.42*u*u);
    let X=L*(u*(.9+.085*lift)-.16*v*u**3+.008*sin(phase))*ext+v*u*6*sin(phase);
    let Y=u*(12+(1.-lift)*18+u**2*116*Math.sqrt(1.-ext*ext))+u*14*sin(phase)+u*4*sin(phase*2.14)+4*sin(f*1.2)*u+v*width;
    return [X,Y]
 }
 const col=dir===2?[17,155,211]:dir===3?[153,87,225]:dir?[12,112,76]:[211,47,17];
 for(let j=0;j<90;j++){
   const u=j/90,h=(j+1.6)/90,d=f-u*8;
   let fac=(.61+.28*cos(d)+.29*sin(d+1.8)**4+.13*cos(2*d))*(1-.26*storm)+flash*.26;

   const id=Math.round(fac*512),cache=silkColors[dir];
   let swatch=cache.get(id);
   if(!swatch){
    swatch=[[1.15,32],[1,12],[.84,0],[.51,9]].map(([m,c])=>'rgb('+col.map(v=>Math.round(v*id*m/512+c)).join(',')+')');
    cache.set(id,swatch)
   }
   const coat=g.createLinearGradient(0,pt(u,0)[1],0,pt(u,1)[1]);
   coat.addColorStop(0,swatch[0]);coat.addColorStop(.14,swatch[1]);coat.addColorStop(.72,swatch[2]);coat.addColorStop(1,swatch[3]);

   g.fillStyle=coat;
   for(let [a,b] of u>.61?[[0,.45],[.45+(u-.61)*.61,1]]:[[0,1]]){
     g.beginPath();g.moveTo(...pt(u,a));g.lineTo(...pt(h,a));g.lineTo(...pt(h,b));g.lineTo(...pt(u,b));g.fill()
   }
 }
 g.strokeStyle='#eab65bb0';g.lineWidth=.9;
 for(let v of [.055,.94]){
   g.beginPath();for(let i=0;i<=88;i++)g.lineTo(...pt(i/90,v));g.stroke()
 }
 const [cx,cy]=pt(.13,.46);
 g.translate(cx,cy);g.scale(lift?Math.min(1,lift*3):.74,1);g.rotate(.785);
 g.fillStyle='#fabf5a';g.fillRect(-5,-5,10,10);g.fillStyle='#602b21';g.fillRect(-2,-2,4,4);
 g.restore()
}


function render(t){
 let state=weather(t);lightning(state);const g=brush,sc=groundFx.width/1920;
 if(ashMap&&ashBatch===null)ashBatch=createAshBatch();
 if(!ashMap||!ashBatch){
 g.setTransform(sc,0,0,sc,0,0);g.clearRect(0,0,1920,1080);
 function cam(scale,y){g.translate(960,540);g.scale(scale,scale);g.translate(-960,-540-y)}
 g.save();cam(1+(state.zoom-1)*.69,state.drift*41);
 if(ashMap)ashFlight(g,state);else{waterfall(g,state);flock(g,state)}g.restore();
 g.save();cam(state.zoom,state.drift*100);
 g.restore();
 upload('life',groundFx);}
 for(const k in state)if(k!=='hit')gl.uniform1f(locs[k],state[k]);
 gl.drawArrays(gl.TRIANGLES,0,3);if(ashMap&&ashBatch)drawAshBatch(state)
}


// A small, periodic 3D noise lattice. The camera samples the rising column
// at several depths. Keep the volume on its own unit on context restoration.
function installAshVolume(){
 const n=64,seed=rng(791),unit=Object.keys(textures).length;
 const obj=gl.createTexture(),target=gl.TEXTURE_3D;
 textures.ashCells={unit,obj};
 gl.activeTexture(gl.TEXTURE0+unit);
 gl.bindTexture(target,obj);
 gl.texParameteri(target,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.texParameteri(target,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 const data=Uint8Array.from({length:n*n*n},()=>seed()*256);
 gl.texImage3D(target,0,gl.R8,n,n,n,0,gl.RED,gl.UNSIGNED_BYTE,data);
 gl.uniform1i(gl.getUniformLocation(program,'ashCells'),unit)
}
// Fixed world emitters. Cinders rise from lava, cool, and fall back into the valley.
const vents=[[.037,.431],[.355,.30],[.473,.477],[.811,.642],[.965,.601],[.273,.818],[.732,.838]];
const ashSeed=rng(501);
const ashMotes=Array.from({length:365},(_,j)=>{
 const [x,y]=vents[j%vents.length],depth=.43+.75*ashSeed();
 return {x:x*1920,y:y*1080,depth,phase:ashSeed(),span:2.2+ashSeed()*3.8,
  vx:(ashSeed()-.65)*47,vy:65+ashSeed()*89,spin:ashSeed()*tau,
  drift:ashSeed(),fall:ashSeed(),size:.74+ashSeed()*1.65}
});
function ashFlight(g,{t,storm,low}){
 const count=Math.round((low?53:95)*(1+2.8*storm));
 g.save();
 for(let i=0;i<count;i++){
  const p=ashMotes[i],s=p.depth*p.size*(1+.55*storm);
  const u=fract(t/p.span+p.phase),age=p.span*u;
  const x=p.x+age*p.vx+13*sin(3*age+p.spin)+p.vx*.47;
  const y=p.y+age*(18*age-p.vy)*p.depth;
  g.globalAlpha=sin(u*PI)*.85;
  g.fillStyle=u<.35?'#ffdb73':'#ff8136';
  g.fillRect(x,y,s*.81,s*1.23);
  if(i%3===0){
   g.globalAlpha*=.23;g.fillStyle='#ff4a11';
   g.beginPath();g.arc(x,y,s*2.4,0,tau);g.fill()
  }
  // Cold flakes tumble past the camera at different depths.
  const speed=p.depth*(1+.38*storm);
  const X=2020*fract(p.drift-t*.017*speed)-50+26*sin(p.spin+t*.53);
  const Y=1130*fract(p.fall+t*.05*speed)-25+11*sin(p.spin+1.72*t);
  g.globalAlpha=(.34+.29*storm)*p.depth;
  g.fillStyle=i%3?'#362726':'#fff1cc';
  g.beginPath();g.ellipse(X,Y,s*1.07,s*(.14+.47*abs(cos(t*3+p.spin))),t*1.33+p.spin,0,tau);g.fill()
 }
 g.restore()
}

// Each instance is one ember, its halo and a tumbling flake. One static upload.
let ashBatch=null;
function createAshBatch(){
 const vs=`#version 300 es
 precision highp float;
 layout(location=0) in vec4 source;
 layout(location=1) in vec4 motion;
 layout(location=2) in vec4 detail;
 uniform vec2 clockHeat;
 out vec2 uv;
 flat out vec4 rgba;
 flat out int kind;
 void main(){
  int j=gl_VertexID%6;kind=gl_VertexID/6;
  uv=vec2(j==0||j==3||j==5?-1.:1.,j==0||j==1||j==3?-1.:1.);
  float t=clockHeat.x,s=detail.w*source.z*(1.+.55*clockHeat.y);
  float u=fract(t/motion.x+source.w),age=u*motion.x,spin=motion.w;
  vec2 pos=source.xy+vec2(age*motion.y+13.*sin(3.*age+spin)+motion.y*.47,age*(18.*age-motion.z)*source.z);
  float a=sin(3.141593*u)*.85;
  if(kind==0){
   pos+=(.5+.5*uv)*s*vec2(.81,1.23);
   rgba=vec4(u<.35?vec3(1.,.859,.451):vec3(1.,.505,.212),a);
  }else if(kind==1){
   pos+=uv*s*2.4;
   rgba=vec4(1.,.29,.067,gl_InstanceID%3==0?a*.23:0.);
  }else{
   float speed=source.z*(1.+.38*clockHeat.y),angle=t*1.33+spin;
   vec2 local=uv*s*vec2(1.07,.14+.47*abs(cos(t*3.+spin)));
   pos=vec2(2020.*fract(detail.x-t*.017*speed)-50.+26.*sin(spin+t*.53),
      1130.*fract(detail.y+t*.05*speed)-25.+11.*sin(spin+1.72*t));
   pos+=mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*local;
   rgba=vec4(gl_InstanceID%3==0?vec3(1.,.945,.8):vec3(.212,.153,.149),(.34+.29*clockHeat.y)*source.z);
  }
  gl_Position=vec4(pos/vec2(960.,-540.)+vec2(-1.,1.),0.,1.);
 }`;
 const fs=`#version 300 es
 precision highp float;
 in vec2 uv;
 flat in vec4 rgba;
 flat in int kind;
 out vec4 color;
 void main(){
  float r=length(uv);
  color=rgba;
  if(kind!=0)color.a*=1.-smoothstep(.72,1.,r);
 }`;
 const prog=gl.createProgram();
 for(const [type,code] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
  const sh=gl.createShader(type);gl.shaderSource(sh,code);gl.compileShader(sh);
  gl.attachShader(prog,sh);gl.deleteShader(sh)
 }
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){
  console.warn('Kül',gl.getProgramInfoLog(prog));gl.deleteProgram(prog);return false
 }
 const vao=gl.createVertexArray(),buf=gl.createBuffer();
 gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 const data=new Float32Array(ashMotes.flatMap(p=>[p.x,p.y,p.depth,p.phase,p.span,p.vx,p.vy,p.spin,p.drift,p.fall,0,p.size]));
 gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
 for(let i=0;i<3;i++){
  gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,48,16*i);gl.vertexAttribDivisor(i,1)
 }
 gl.bindVertexArray(null);gl.bindBuffer(gl.ARRAY_BUFFER,null);
 upload('life',emptyTile);
 return {prog,vao,buf,u:gl.getUniformLocation(prog,'clockHeat')}
}
function drawAshBatch(state){
 gl.useProgram(ashBatch.prog);gl.bindVertexArray(ashBatch.vao);
 gl.uniform2f(ashBatch.u,state.t,state.storm);
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
 gl.drawArraysInstanced(gl.TRIANGLES,0,18,Math.round((state.low?53:95)*(1+2.8*state.storm)));
 gl.disable(gl.BLEND);gl.bindVertexArray(null);gl.useProgram(program)
}
function freeAshBatch(){
 if(ashBatch){
  gl.deleteVertexArray(ashBatch.vao);gl.deleteBuffer(ashBatch.buf);gl.deleteProgram(ashBatch.prog)
 }
 ashBatch=null
}

const iceSource=`#version 300 es
precision highp float;
uniform sampler2D icePlate,iceNight,cloud,breaker;
uniform vec4 frontL,frontR;
uniform vec2 power;
uniform vec2 size;
uniform float airPath,clock,storm,awake,age,quiet;
out vec4 color;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float n(vec2 q){return textureLod(cloud,q,0.).r;}
float bell(float x){return exp(-x*x);}
void main(){
 vec2 uv=gl_FragCoord.xy/size;
 uv.y=1.-uv.y;
 vec2 p=uv*vec2(1600.,900.);
 float t=clock*(1.-quiet);
 float fog=n(vec2(uv.x*1.7-airPath*.024,uv.y*4.1+t*.008));
 float plume=n(vec2(uv.x*3.3-airPath*.038,uv.y*10.+.27*fog));
 float night=S(.02,.99,storm+.32*storm*(1.-storm)*(1.-2.*uv.y+1.7*(fog-.5)));
 // Register the thin snow cap with gy(x) without shifting distant landmarks.
 float u=clamp((p.x-430.)/740.,0.,1.);
 float dip=38.*sin(3.14159*u)+7.*sin(14.*u);
 float slope=1.-S(.0,435.,abs(p.x-800.));
 float top=772.+dip;
 uv.y+=(766.+19.*slope-top)*bell((p.y-top)/78.)/900.;
 float sea=S(620.,664.,p.y)*(1.-S(top-41.,top-14.,p.y));
 float rip=0.,glow=0.,foam=0.;
 if(sea>0.){
  // A low swell over the water. Perspective increases the wavelength near shore.
  float d=(p.y-620.)/170.;
  vec2 q=vec2(p.x*.0026,log(1.+d)*5.4);
  rip=n(q+vec2(t*.05,-t*.14))-.5;
  float rough=n(q*1.91+vec2(t*.09,t*.19))-.5;
  if(age>-.2&&age<3.5){
   // Two pressure fronts projected from wrecks at (435,646) and (1216,643).
   float x=p.x<800.?p.x:1600.-p.x;
   float start=p.x<800.?435.:384.;
   float radius=length(vec2((x-start)*.39,p.y-643.));
   float travel=age-(p.x<800.?0.:.077);
   float progress=.25*travel/2.1+.75*travel*travel/4.41;
   float front=radius-length(vec2((start-143.)*.39,119.))*progress;
   float curl=front+9.*rip+5.8*rough+15.*(plume-.5);
   float toward=bell((x-mix(start,143.,progress))/(66.+161.*progress));
   float wake=toward*S(-.2,.2,travel)*(1.-S(.32,1.62,travel)*.84)*(1.-S(2.05,2.65,travel))*S(633.,657.,p.y);
   glow=bell(curl/32.)*wake;
   foam=(bell(curl/4.)+.49*bell((curl+16.)/3.))*wake;
   uv.y-=sea*glow*(.005+.004*rip);
  }
  uv.y+=sea*d*(rip*.004+rough*.0012);
  uv.x+=sea*d*rip*.003;
 }
 vec2 sky=uv;
 float veil=(1.-S(.14,.32,uv.y))*S(.33,.55,uv.x)*(1.-S(.82,.99,uv.x));
 sky.x+=veil*.009*sin(16.*uv.x+.49*t);
 sky.y+=veil*.013*sin(24.*uv.x+.68*t+fog*.7);
 float lod=max(0.,log2(1672./size.x));
 vec3 a=textureLod(icePlate,uv,lod).rgb,b=textureLod(iceNight,sky,lod).rgb;
 vec3 c=mix(a,b,night);
 c+=night*veil*vec3(.038,.39,.34)*max(0.,b.g-b.r)*(.6+.57*sin(uv.x*27.+t*.91));
 c*=1.+(.047+.064*night)*(fog-.5);
 float mist=bell((p.y-596.-31.*(fog-.5))/44.)*S(.25,.76,.54*plume+.46*fog);
 c=mix(c,mix(vec3(.94,.72,.62),vec3(.41,.68,.79),night),mist*(.17+.27*awake));
 // A rotating Fresnel lens: the beam foreshortens when aimed at the viewer.
 vec2 v=p-vec2(1388.-1.5*night,313.);
 float angle=1.04*t+.8,axis=cos(angle),face=sin(angle);
 float reach=-v.x*sign(axis);
 if(reach>0.&&reach<740.){
  float k=abs(axis),range=reach/(k+.055);
  float cone=(v.y-range*(.092+.046*face))/(2.+range*.074);
  float beam=bell(cone)*exp(-range*.004)*(1.-S(455.,745.,range));
  c+=vec3(1.,.68,.32)*beam*(.10+.43*night+.17*awake)*(.31+fog+.61*plume);
 }
 c+=vec3(1.,.65,.28)*bell(length(v)/23.)*(.07+.25*night+.53*pow(max(face,0.),20.)*night);
 c+=sea*vec3(.27,.73,.81)*(glow*.46+foam*.68)*max(.12,.7+1.7*rip);
 c+=sea*vec3(1.,.79,.6)*rip*.16*S(.25,.58,c.r);
 // Track the trough and curl in local water coordinates. The painted
 // breaker occupies the top 646 rows of the 1536 x 1024 spray atlas.
 if(age>.04&&age<2.74&&p.y>512.&&p.y<top){
  bool right=p.x>800.;
  vec4 f=right?frontR:frontL;
  float strength=right?power.y:power.x;
  float a=age-(right?.077:0.);
  float x=right?1600.-p.x:p.x;
  vec2 st=vec2(.79+(f.x-x)/f.z,1.+(p.y-f.y)/f.w);
  if(strength>0.&&st.x>-.15&&st.x<1.19&&st.y>-.4&&st.y<1.55){
   float phase=right?1.64:.21;
   float depth=S(.0,1.,a/2.1);
   float curl=S(.52,2.32,a);
   // Let the lip overtake the foot, then turn down into the hollow.
   vec2 radial=(st-vec2(.882,.588))*vec2(2.37,1.);
   float turn=(.61-.95*curl)*bell(length(radial)/.57);
   vec2 fold=mat2(cos(turn),sin(turn),-sin(turn),cos(turn))*radial;
   vec2 uvw=vec2(.882,.588)+fold/vec2(2.37,1.);
   float skirt=S(.05,.57,st.x)*(1.-S(.78,1.14,st.x));
   uvw.y+=skirt*(1.-st.y)*(.062*sin(11.*st.x-3.6*a+phase)+.048*sin(19.*st.x-4.9*a+phase));
   // Two scales of flow, advected with the crest rather than with the sky.
   vec2 stream=vec2(st.x-.19*a+phase,st.y*.47+.16*a);
   float roll=n(stream*.97)-.5;
   float froth=n(stream*2.6+vec2(-.18*a,.06*a))-.5;
   uvw+=vec2(.022*roll+.01*froth,.065*roll+.025*froth)*(.35+.65*depth);
   uvw.y+=.045*(1.-S(.06,.7,st.x))-.011;
   float edge=S(.0,.07,uvw.x)*(1.-S(.966,1.,uvw.x))*S(.0,.04,uvw.y)*(1.-S(.875,1.,uvw.y));
   float footprint=max(1536./f.z,646./f.w)*1600./size.x;
   float level=max(0.,log2(footprint)-.51);
   vec4 wave=textureLod(breaker,clamp(uvw,.0,1.)*vec2(1.,646./1024.),level);
   // Reflected crest below the toe, followed by the deeper trough.
   float wet=bell((st.x-.59)/.37)*strength*sea;
   c*=1.-wet*.46*bell((st.y-.98)/.17);
   c+=vec3(.085,.38,.46)*wet*bell((st.y-1.045+.078*rip)/.092)*(.7+1.25*rip);
   float foamLight=.92+.22*roll+.17*froth+.095*sin(15.*st.x+8.*st.y-6.*a+phase);
   wave.rgb*=vec3(.86,.99,1.)*foamLight;
   wave.rgb+=vec3(.025,.16,.17)*wave.a*max(0.,wave.b-wave.r);
   float density=strength*edge*(.79+.21*depth);
   c=c*(1.-wave.a*density)+wave.rgb*density;
  }
 }
 float hit=bell((age-2.17)/.37);
 float shelf=bell((p.y-top-24.)/81.)*bell(min(p.x,1600.-p.x)/285.);
 c+=vec3(.11,.68,.84)*shelf*(.15*awake+hit)*(c.b*1.47+.19);
 color=vec4(c,1.);
}
`;
// Independent pass: don't add a single sampler to the existing storm/volcano program.
// Reuse inactive storm texture units, restoring them on gate navigation.
let icePass=null,iceFailed=false;
// The crest and the breaking spray meet at the castle foot at 2.10 s.
// Project the path from the ship's waterline, not from the top of the wave.
function waveFront(age,side){
 const a=age-.077*side,k=sat(a/2.1),q=k*(.25+.75*k);
 const fall=smooth(2.02,2.54,a),power=smooth(.04,.59,a)*(1-smooth(2.19,2.65,a));
 const w=132+354*q+fall*39,h=(18+q*(67+q*102))*(1-.81*fall);
 return [mix(side?384:435,143,q)-42*fall,644+121*q,w,h,power]
}
function releaseFjord(){
 if(!icePass)return;
 for(const [key,tex] of icePass.tiles){gl.deleteTexture(tex);bind(key)}
 gl.deleteProgram(icePass.prog);icePass=null
}
function createFjord(){
 const prog=gl.createProgram(),tiles=[],u={};
 icePass={prog,tiles,u};
 for(const [type,code] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}'],[gl.FRAGMENT_SHADER,iceSource]]){
  const shader=gl.createShader(type);
  gl.shaderSource(shader,groveMap&&type===gl.FRAGMENT_SHADER?canyonSource:code);gl.compileShader(shader);
  if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
  gl.attachShader(prog,shader);gl.deleteShader(shader)
 }
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
 gl.useProgram(prog);
 const bindings=[['daylight','icePlate'],['stone','iceNight']];
 if(!groveMap)bindings.push(['nearIsle','breaker']);
 for(const [key,id] of bindings){
  const unit=textures[key].unit,tex=gl.createTexture();
  tiles.push([key,tex]);gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,tex);
  const target=gl.TEXTURE_2D;
  gl.texParameteri(target,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  for(const p of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(target,p,gl.CLAMP_TO_EDGE);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  // Filter premultiplied foam so transparent edges stay free of dark fringes.
  if(id==='breaker')gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
  try{gl.texImage2D(target,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,imgs[groveMap?(id==='icePlate'?'fay':'yarma'):id])}
  finally{gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false)}
  gl.generateMipmap(target);gl.uniform1i(gl.getUniformLocation(prog,id),unit)
 }
 gl.uniform1i(gl.getUniformLocation(prog,'cloud'),textures.cloud.unit);
 if(!groveMap)for(const name of ['frontL','frontR','power'])u[name]=gl.getUniformLocation(prog,name);
 for(const name of ['size','clock','airPath','storm','awake','age','quiet','damage','level'])u[name]=gl.getUniformLocation(prog,name)
}
function drawFjord(ice,calm){
 if(iceFailed)return;
 try{
  if(!icePass)createFjord();
  const {prog,u}=icePass;
  gl.useProgram(prog);gl.uniform2f(u.size,canvas.width,canvas.height);
  gl.uniform1f(u.clock,clock);gl.uniform1f(u.airPath,calm?0:window.valleyState().lab?clock:travel);gl.uniform1f(u.storm,storm);
  gl.uniform1f(u.awake,ice?.awake||0);gl.uniform1f(u.age,ice?.age??-10);
  if(groveMap){gl.uniform1f(u.damage,ice?.damage||0);gl.uniform1f(u.level,ice?.level||0)}
  else{
   const l=waveFront(ice?.age??-10,0),r=waveFront(ice?.age??-10,1);
   gl.uniform4f(u.frontL,l[0],l[1],l[2],l[3]);gl.uniform4f(u.frontR,r[0],r[1],r[2],r[3]);
   gl.uniform2f(u.power,l[4],r[4])
  }
  gl.uniform1f(u.quiet,calm?1:0);gl.drawArrays(gl.TRIANGLES,0,3)
 }catch(e){
  console.warn('Sahne · 2B',e);iceFailed=true;releaseFjord();setScene(groveMap?'kanyon':'buz')
 }finally{gl.useProgram(program)}
}

const canyonSource=`#version 300 es
precision highp float;
// Shared terrain bindings: intact escarpment, exposed slip plane, cloud noise.
uniform sampler2D icePlate,iceNight,cloud;
uniform vec2 size;
uniform float airPath,clock,storm,age,quiet,damage;
out vec4 color;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float N(vec2 q){return textureLod(cloud,q,0.).r;}
float veil(vec2 q){return exp(-dot(q,q));}
float band(float x){return exp(-x*x);}
void main(){
 vec2 uv=gl_FragCoord.xy/size;uv.y=1.-uv.y;
 vec2 p=uv*vec2(1600.,900.);
 float t=clock*(1.-quiet);
 float u=clamp((p.x-430.)/740.,0.,1.);
 float floorY=772.+38.*sin(3.141593*u)+7.*sin(u*14.);
 float bed=778.+23.*(1.-S(0.,428.,abs(p.x-800.)));
 uv.y+=(bed-floorY)*band((p.y-floorY)/86.)/900.;
 float sky=1.-S(121.,423.,p.y);
 float gust=N(vec2(uv.x*1.55-.028*airPath,uv.y*3.2+.008*t));
 float mist=N(vec2(uv.x*3.8-.053*airPath,uv.y*10.+gust*.44));
 float grain=N(uv*7.2)*.58+N(uv*25.)*.29+N(uv*58.)*.13-.50;
 float flight=veil((p-vec2(341.,282.))/vec2(32.,18.))+veil((p-vec2(392.,443.))/vec2(40.,26.))
            +veil((p-vec2(341.,614.))/vec2(35.,20.));
 uv.y+=flight*sin(t*2.55+uv.x*27.)*(.0016+.0027*storm);
 float lod=max(0.,log2(1672./size.x));
 vec3 stone=textureLod(icePlate,uv,lod).rgb,c=stone;
 float z=p.x+.92*p.y;
 float rising=1.-S(floorY-26.,floorY-2.,p.y);
 float release=S(.103,.17,damage);
 if(damage>0.&&p.x>590.&&rising>0.){
  // First break runs diagonally down the ledge. Aftershocks strip the
  // upper cornice, then the edge below the shrine. Keep the river intact.
  float edge=72.*grain;
  float width=125.+S(.27,.57,damage)*97.+S(.58,.99,damage)*132.;
  float tear=(1.-S(width,width+48.,abs(z-1513.+edge)))*S(70.,235.,p.y+131.*damage);
  float distanceDown=clamp((p.y-179.)/479.,0.,1.);
  float slip=S(.104,.15,damage-.043*distanceDown+.02*grain);
  vec3 raw=textureLod(iceNight,uv,lod).rgb;
  // Confine even the last aftershock to the near scarp. Extending the
  // fault band across the valley would score the distant mist and river.
  float ridge=1180.-.62*p.y+18.*sin(.013*p.y)-65.*S(686.,788.,p.y);
  float cut=slip*tear*rising*S(ridge-8.,ridge+45.,p.x);
  float cleft=N(vec2(p.x*.004,(p.y+.69*p.x)*.034+grain*.27));
  raw*=.84+.28*cleft+grain*.33;
  raw+=vec3(.18,.115,.052)*S(.66,.88,cleft)*(grain+.54);
  c=mix(c,raw,cut);
  float split=abs(z-1532.-63.*sin(p.y*.009)-grain*45.);
  float warn=S(.0,.068,damage)*(1.-release)*S(.1,.95,damage*11.-distanceDown*.55);
  float seam=warn*band((p.y-380.)/194.)*rising;
  c*=1.-.77*seam*(1.-S(.3,3.3,split));
  c+=vec3(.39,.22,.085)*seam*band((split-3.)/1.3);
 }
 // Broken light travels over the river, cloud shelves and drifting valley fog.
 float beam=N(vec2((uv.x-.44*uv.y)*4.9-t*.044,.13+t*.008));
 float shafts=veil((p-vec2(288.,184.))/vec2(413.,418.))*S(.23,.84,beam);
 float bank=S(.0,.97,storm+.19*(gust-.5));
 float sun=veil((p-vec2(354.,176.))/vec2(310.,233.));
 float weather=bank*(.17+.39*sky)*(1.-sun*.72);
 float mineral=S(.15,.58,c.r-c.b)*S(.25,.88,c.r);
 c*=mix(vec3(1.),vec3(.94,.98,1.04),bank)*(1.-weather*(1.-.91*mineral));
 c*=1.+.17*(gust-.5)+.09*(mist-.5)*sky;
 c+=vec3(.132,.099,.052)*shafts*(1.-.49*bank);
 float canyon=veil((p-vec2(677.,499.))/vec2(408.,270.));
 float fog=canyon*.45+band((p.y-674.)/83.)*.63;
 c=mix(c,mix(vec3(.86,.89,.77),vec3(.68,.69,.62),bank),fog*S(.24,.81,.56*gust+.58*mist)*.49*rising);
 if(p.x>590.&&p.x<834.&&p.y>534.&&p.y<754.){
  // Feather the banks and exclude fog from the river reflection.
  float water=S(.60,.83,stone.g)*(1.-S(.02,.105,abs(stone.g-stone.r)));
  float banks=S(590.,647.,p.x)*(1.-S(777.,834.,p.x));
  banks*=S(534.,552.,p.y)*(1.-S(713.,754.,p.y));
  float sparkle=N(vec2(p.x*.011-t*.096,p.y*.046-t*.22));
  c+=vec3(.18,.147,.069)*water*banks*S(.26,.78,sparkle);
 }
 if(age>-.06&&age<4.84&&rising>0.){
  float a=max(0.,age);
  float pulse=S(.06,.75,a)*(1.-S(1.44,4.76,a));
  float plane=band((z-1506.)/199.)*S(70.,293.,p.y);
  float front=veil(vec2((p.x-1055.+79.*a)/436.,(p.y-869.+116.*a)/191.));
  vec2 q=vec2(uv.x*3.7+.24*a,uv.y*4.7-.27*a);
  float dirt=N(q+.37*gust);
  float turb=dirt*.54+N(q*2.37+.7*dirt)*.34+N(q*7.4)*.12;
  float body=clamp((.63*plane+.79*front)*turb,0.,1.)*pulse*rising;
  c=mix(c,mix(vec3(.23,.179,.14),vec3(1.,.832,.56),turb),body);
  c+=vec3(.18,.11,.041)*pulse*mineral*plane;
 }
 color=vec4(c,1.);
}
`;
let active=false,fallback=false,canvasWidth=0,ashMap=false,iceMap=false;
const winterKeys=['icePlate','seaSpray','iceNight','breaker'];
const groveKeys=['fay','yarma','toprakTozu','sutunlar'];
let groveMap=false,scene='firtina',generation=0,pendingArt,loadedScene;
const sceneArt={firtina:['daylight','night','nearIsle','farIsle','tinyIsle','stone'],
 kul:['city','oracle','lavaField','puskuru','bazalt'],buz:winterKeys,kanyon:groveKeys};
const privateKeys=new Set(Object.values(sceneArt).flat());
const emptyTile=document.createElement('canvas');
emptyTile.width=emptyTile.height=1;
const loadArt=async src=>{
 const im=new Image();im.src=src;
 try{await im.decode()}catch(error){
  if(src.startsWith('data:'))throw error;
  im.src=src+'?retry';await im.decode()
 }
 return im
};
function warmScene(assets){
 if(pendingArt)return pendingArt;
 const map=scene,token=generation,keys=sceneArt[map];
 return pendingArt=Promise.all(keys.map(k=>assets?assets[k]:loadArt(ART[k]||artLab[k]))).then(images=>{
  if(generation!==token)return;
  for(let i=0;i<keys.length;i++){
   const name=keys[i];
   imgs[name]=images[i];
   if(active&&!fallback&&ART[name]){
    upload(name,imgs[name]);bind(name);
    if(name!=='lavaField'){gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)}
   }
  }
  if(map==='firtina')imgs.valley=imgs.daylight;
  loadedScene=map;skyFrame=0
 })
}
// A battle cannot return to the gate without a page reload. Retain decoded
// sprites and the selected fallback, but not the unused embedded data URLs.
function commitScene(){
 if(scene!==loadedScene)return;
 for(const k of Object.keys(ART))if(!sceneArt[scene].includes(k))ART[k]='';
 for(const k of privateKeys)if(k in artLab&&!sceneArt[scene].includes(k))artLab[k]='';
 for(const m of Object.keys(sceneArt))if(m!==scene){
  const key='snd/muzik_'+m+'.mp3';soundBank[key]=''
 }
 if(scene!=='firtina')for(const k of Object.keys(soundBank))if(k.startsWith('ortam/'))soundBank[k]=''
}
function setScene(map){
 if(map!==scene){
  paint.signals=null;paint.detailedUntil=0;
  generation++;pendingArt=null;loadedScene=null;freeAshBatch();
  releaseFjord();
  for(const k of sceneArt[scene]||[]){
   if(active&&!fallback&&ART[k]&&imgs[k]){
    // Recreate the texture to release its full mip chain, retaining the sampler slot.
    const tex=textures[k];gl.deleteTexture(tex.obj);tex.obj=gl.createTexture();
    bind(k);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    for(const p of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,p,gl.CLAMP_TO_EDGE);
    upload(k,emptyTile)
   }
   delete imgs[k]
  }
  delete imgs.valley;scene=map;storm=target=travel=0
 }
 if(!map){canvas.style.background='';canvas.parentElement.style.backgroundImage='';return}
 ashMap=map==='kul';impact=null;wait=0;drawnRain=0;skyFrame=0;
 iceMap=map==='buz';groveMap=map==='kanyon';
 releaseFjord();
 const backdrop=groveMap?artLab.fay:iceMap?artLab.icePlate:ashMap?ART.city:ART.daylight;
 if(fallback||iceFailed)canvas.style.background='center/cover url('+backdrop+')'
 if(iceFailed){
  canvas.style.opacity=iceMap||groveMap?'0':'1';
  canvas.parentElement.style.backgroundImage=iceMap||groveMap?'url('+backdrop+')':'';
  canvas.parentElement.style.backgroundSize=iceMap||groveMap?'cover':''
 }
}
const imgs={};
const shared=Object.keys(artLab).filter(k=>!privateKeys.has(k));
function clearShared(){for(const k of shared)delete imgs[k]}
async function init(assets){
 // The offline range supplies embedded URLs. The game already decoded its selection.
 if(assets){
  clearShared();
  for(const k of shared)if(assets[k])imgs[k]=assets[k]
 }
 const results=await Promise.allSettled([warmScene(assets),...(assets?[]:shared.map(async k=>imgs[k]=await loadArt(artLab[k])))]);
 if(!scene)return;
 const failed=results.find(r=>r.status==='rejected');
 if(failed)throw failed.reason;
 while(scene&&loadedScene!==scene)await warmScene();
 if(!scene||active)return;
 try{await setup()}catch(e){console.warn('Gök katmanı',e.message);fallback=true}
 if(fallback)setScene(groveMap?'kanyon':iceMap?'buz':ashMap?'kul':'firtina');
 active=true
}
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fallback=true;icePass=null;ashBatch=null;if(scene)setScene(groveMap?'kanyon':iceMap?'buz':ashMap?'kul':'firtina')});
canvas.addEventListener('webglcontextrestored',async()=>{
 try{
  for(const key of Object.keys(textures))delete textures[key];
  iceFailed=false;await setup();canvas.style.opacity='';canvas.parentElement.style.backgroundImage='';canvas.width=16;canvasWidth=0;skyFrame=0;fallback=false
 }catch(e){console.warn('Sahne düşük kaliteyle devam ediyor',e)}
});
function tick(dt,dir,lv,calm,aim,thunder,mode,signals){
 if(!active||document.hidden||loadedScene!==scene)return;
 clock+=dt;wind=dir;travel+=wind*dt;storm+=Math.min(1,dt*.71)*(target-storm);
 if(iceMap){storm=mode?.winter.storm||0;if(mode?.lab)wind=.27+storm*.53}
 else if(groveMap){storm=mode?.grove.storm||0;if(mode?.lab)wind=.24+storm*.63}
 else if(ashMap)storm=mode?.heat||0;
 // Run only on the live map, never on the selection screen or a paused frame.
 if(signals?.twin){
  wait=clock+6;impact=null
 }else if(thunder&&dt>0){
  if(!wait)wait=clock+5+Math.random()*5;
  if(clock>=wait&&!signals?.charge){
   wait=clock+12-4*storm+Math.random()*10;
   if(!calm&&!aim&&!fallback){
    const xy=[[.675,.467],[.535,.405],[.36,.53],[.576,.445]][serial%4];
    impact={start:clock,x:xy[0],y:xy[1],i:serial++,force:.18+storm*.57}
   }
   thunder(storm)
  }
 }
 if(fallback)return;
 low=lv===0?1:0;
 const mobile=mode?.phone??(navigator.maxTouchPoints>0);
 // Reserve the battery-saving backdrop for quiet intervals, never a shot.
 if(mode?.action)paint.detailedUntil=clock+1.3;
 const idleLong=mode?.long&&clock>(paint.detailedUntil||0);
 const cap=iceMap||groveMap?1672:mobile?(idleLong?1024:1256):1808;
 const width=Math.round(Math.min(cap,(iceMap||groveMap?[960,1392,1680]:[736,1104,1808])[lv],Math.max(640,canvas.clientWidth*devicePixelRatio))/8)*8;
 if(width!==canvasWidth){canvasWidth=width;resize(width);skyFrame=0}
 if(calm||signals?.charge)impact=null;
 if(iceMap||groveMap){
  if((groveMap?groveKeys:winterKeys).some(k=>!imgs[k]))return;
  const ice=groveMap?mode?.grove:mode?.winter,live=ice&&ice.age>-.55&&ice.age<4.6;
  const playing=!!ice&&ice.age!==-10;
  if(clock>=skyFrame-.001||live||playing!==paint.playingIce){
   drawFjord(ice,calm);
   paint.playingIce=playing;skyFrame=clock+1/(mode?24:14)-.003
  }
  return
 }
 const erupting=ashMap&&paint.signals?.eruption>=0&&paint.signals.eruption<3.92;
 const hz=calm?10:paint.signals?.twin&&paint.signals.discharge>.02?60:erupting?(lv?30:20):!mode?15:!mobile?[12,20,30][lv]:lv===0?12:mode.action?20:idleLong?12:15;
 if(paint.pulse||erupting!==paint.erupting)skyFrame=clock;
 paint.erupting=erupting;
 if(clock>=skyFrame-.001||clock===impact?.start){
  drawnRain=ashMap?0:smooth(.23,.88,visibleStorm());
  skyFrame=Math.max(clock+.5/hz,skyFrame+1/hz);render(clock)
 }
}
function paint(d,dt,c){
 const v=window.valleyState();if(!d?.P)return;
 target=Math.max(target,sat((d.turnNo-1)/17),sat((1-Math.min(...d.P.map(p=>p.castle/p.cmax)))*1.33));
 const previous=paint.signals;
 const {streamL,streamR,...signals}=window.stormSignals();
 paint.signals=signals;
 paint.pulse=paint.signals.discharge>0&&!previous?.discharge;
 paint.shearL=!v.calm&&d.P[0].windWall?streamL:0;paint.shearR=!v.calm&&d.P[1].windWall?streamR:0;

 paint.fireL=d.P[0].curtain>0?1:0;paint.fireR=d.P[1].curtain>0?1:0;
 tick(dt,d.wind,v.lv,v.calm,v.aim,d.map==='firtina'?v.thunder:null,v,signals);
 v.rainSound(fallback||d.map!=='firtina'?0:drawnRain);
 if(groveMap&&(fallback||iceFailed)){
   c.drawImage(imgs.fay,0,0,1600,900);
   const g=v.grove;
   c.save();c.globalAlpha=sat((g.damage-.1)*7);
   c.drawImage(imgs.yarma,0,0,1600,900);
   c.globalAlpha=.13*g.storm;c.fillStyle='#081624';c.fillRect(0,0,1600,900);c.restore()
 }else if(iceMap&&(fallback||iceFailed)){
   c.drawImage(imgs.icePlate,0,0,1600,900);
   c.save();c.globalAlpha=storm;c.drawImage(imgs.iceNight,0,0,1600,900);c.restore();
   for(let side=0;side<2;side++){
    const [x,y,w,h,opacity]=waveFront(v.winter.age,side);
    if(!opacity)continue;
    c.save();c.globalAlpha=opacity;c.translate(side?1600-x:x,y);
    c.scale(side?1:-1,1);c.imageSmoothingQuality='high';
    c.drawImage(imgs.breaker,0,0,1536,646,-w*.79,-h,w,h);c.restore()
   }
 }else if(fallback&&ashMap){
   c.drawImage(imgs.city,0,0,1600,900);
   c.save();c.scale(1600/1920,1600/1920);ashFlight(c,weather(clock));c.restore()
 }else if(fallback){
   c.drawImage(imgs.valley,0,0,1600,900);c.globalAlpha=Math.max(target,signals.twin);c.drawImage(imgs.night,0,0,1600,900);c.globalAlpha=1;
   c.fillStyle='#1a2433';c.beginPath();c.moveTo(0,900);for(let x=0;x<=1600;x+=4)c.lineTo(x,v.gy(x));c.lineTo(1600,900);c.fill()
 }else{
   const a=c.getTransform(),f=v.scale;
   const tx=a.e===0&&a.f===0&&Math.abs(a.a-f)<.0001?'none':'matrix('+[a.a/f,0,0,a.d/f,a.e/f*canvas.clientWidth/1600,a.f/f*canvas.clientHeight/900]+')';
   if(tx!==paint.last){canvas.style.transformOrigin='0 0';canvas.style.transform=tx;paint.last=tx}
 }
}
function padMissingArt(){
  for(const key of Object.keys(artLab))if(!privateKeys.has(key)&&!imgs[key])imgs[key]=emptyTile
 }
return{init,sceneArt,clearShared,setScene,padMissingArt,get active(){return active},commitScene,warmScene,imgs,tick,paint,standard,get state(){return weather(clock)},get fallback(){return fallback||((iceMap||groveMap)&&iceFailed)}}

})();
