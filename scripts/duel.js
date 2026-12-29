'use strict';
const SEG=[[0,41.3,'n1'],[41.3,69.7,'z1'],[69.7,96.8,'t1'],[96.8,127.2,'n2'],[127.2,148,'z2'],[148,151.5,'t2'],[151.5,178.3,'n3'],[178.3,189.4,'z3'],[189.4,191.1,'t3'],[191.1,221.7,'n4']];
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>{x=clamp(x);return x*x*(3-2*x)},mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const C={copper:'#b8713f',copper2:'#8a4f2c',green:'#1f8a5a',gold:'#e5b84a',iron:'#5b626d',iron2:'#3c414a',coat:'#2b2e38',blue:'#3aa0ff',stone:'#8b857d',stone2:'#6c6761'};
// ---- original characters ----
function fighter(who,o,t){const s0=LIST.length,R=I(),Z=who==='z';const body=Z?C.copper:C.coat,leg=Z?C.copper2:'#22242c',skin=Z?'#a8714e':'#d9a27a';
 const run=o.run||0,br=.015*Math.sin(t*2.2+(Z?1:3)),crouch=o.crouch||0,hip=1.0-crouch;
 for(const s of[-1,1]){const u=Math.sin(t*13+(s>0?Math.PI:0));const f=[s*.3,.14+(run?Math.max(0,Math.cos(t*13+(s>0?Math.PI:0)))*.35*run:0),run?u*.6*run:s*(o.stance??.16)];const[k,e]=ik([s*.22,hip,0],f,.47,.47,[0,0,1]);
  limb([s*.22,hip,0],k,.3,leg);limb(k,e,.27,leg);box(R,[e[0],e[1]-.04,e[2]+.08],[.38,.22,.56],Z?C.copper:C.iron2,.08);box(R,k,[.33,.22,.33],Z?C.gold:C.iron,.08)}
 const iU=LIST.length,y=hip+br;
 box(R,[0,y+.02,0],[.72,.24,.46],leg,.08);
 box(R,[0,y+.52,0],[.92,.8,.56],body,.2);
 if(Z){box(R,[0,y+.62,.27],[.66,.42,.1],C.copper2,.05);box(R,[0,y+.62,.34],[.18,.18,.05],'#7dffc0',.08,0);box(R,[0,y+.13,0],[.98,.2,.62],C.green,.07);box(R,[0,y+.13,.32],[.24,.17,.05],C.gold,.03);box(R,[0,y-.2,.3],[.28,.46,.07],C.green,.03);for(const q of[-1,1])box(R,[q*.33,y-.08,.27],[.24,.28,.1],C.copper,.05);for(const q of[-1,1])box(R,[q*.58,y+.88,0],[.46,.26,.6],C.copper,.12);box(R,[0,y+.93,0],[.56,.12,.58],C.gold,.05)}
 else{box(R,[0,y+.14,0],[.96,.18,.6],C.iron2,.05);box(R,[0,y+.6,.28],[.5,.4,.08],C.iron,.05);box(R,[0,y+.6,.34],[.3,.07,.03],C.blue,.02,0);box(R,[0,y+.93,0],[.6,.14,.6],C.iron2,.06)}
 // arms
 const P={rest:[.82,.0,.12],talk:[.74,.46+.12*Math.sin(t*3.1),.56],point:[.4,.82,.95],guard:[.34,.55,.66],spread:[1.25,.7,.25],up:[.55,1.6,.1],thrust:[.3,.62,1.05],low:[.78,-.1,.35],back:[.8,.3,-.6]};
 const names=Array.isArray(o.arms)?o.arms:[o.arms||'rest',o.arms||'rest'];let fists=[];
 [-1,1].forEach((s,i)=>{let p=P[names[i]].slice();if(run&&names[i]==='rest')p=[.78,.25,-.55*(run)+.2*Math.sin(t*13+i*3)];const sh=[s*.55,y+.8,0],h=[s*p[0],y+p[1],p[2]];const[el,hd]=ik(sh,h,.55,.55,[s*.8,-.3,-.7]);
  limb(sh,el,.27,body);limb(el,hd,.24,Z?C.copper2:C.coat);
  if(Z){box(R,hd,[.32,.32,.32],C.gold,.11)}else{box(R,hd,[.78,.74,.8],C.iron,.2);box(R,[hd[0],hd[1]+.02,hd[2]+.4],[.6,.42,.1],C.iron2,.05);for(let k=-1;k<=1;k++)box(R,[hd[0]+k*.21,hd[1]+.2,hd[2]+.44],[.14,.16,.12],'#9aa3b0',.04);box(R,[hd[0],hd[1]-.14,hd[2]+.47],[.44,.07,.03],C.blue,.02,0);const w=[(el[0]+hd[0])/2,(el[1]+hd[1])/2,(el[2]+hd[2])/2];box(R,w,[.44,.44,.44],C.iron2,.14)}
  fists.push(hd)});
 // head
 let M=mul(tr(0,y+1.42,.02),ry(o.look||0));M=mul(M,rx(o.nod||0));const B=(p,sz,col,r=.05,ol=.012)=>box(M,p,sz,col,r,ol);
 B([0,0,0],[.76,.76,.68],skin,.19,.022);
 const talk=o.talk?Math.abs(Math.sin(t*11)*Math.sin(t*4.3)):0;
 if(Z){B([0,.34,-.04],[.84,.24,.76],'#201815',.1);B([0,.04,-.33],[.82,.6,.14],'#201815',.06);B([.1,.47,.14],[.5,.16,.4],'#201815',.07);
  B([0,.07,.36],[.7,.19,.06],'#ffb13b',.04);B([-.17,.09,.395],[.13,.05,.01],'#fff0c0',.004,0);B([0,-.23,.345],[.24,.05+.1*talk,.03],'#5a2a24',.015,0);B([0,-.31,.33],[.36,.1,.06],'#201815',.03)}
 else{B([0,.04,0],[.9,.92,.82],C.iron2,.24,.022);B([0,.47,-.02],[.2,.14,.74],C.iron,.05);B([0,.1,.4],[.78,.24,.08],'#12161f',.04);
  for(const q of[-1,1]){B([q*.19,.11,.447],[.25,.075,.02],'#8fe0ff',.008,0);B([q*.47,-.02,0],[.08,.34,.34],C.iron,.03)}
  B([0,-.22,.4],[.66,.34,.1],C.iron,.05);for(let i=-2;i<=2;i++)B([i*.1,-.24,.455],[.035,.2,.02],'#171b24',.008,0)}
 const lean=o.lean||0;if(lean){const L=mul(tr(0,hip,0),mul(rx(lean),tr(0,-hip,0)));for(let i=iU;i<LIST.length;i++)LIST[i].M=mul(L,LIST[i].M);fists=fists.map(f=>xf(L,f))}
 // placement: ground lock (feet at page_surface_z0 unless leaping / downed)
 let W_=mul(tr(o.x,o.y||0,o.z||0),ry(o.yaw));
 if(o.fx_){}if(o.fall){const piv=ease(o.fall);W_=mul(W_,mul(tr(0,.36*piv,0),rx(-1.45*piv)))}
 moveItems(s0,W_);return{fists:fists.map(f=>xf(W_,f)),chest:xf(W_,[0,y+.55,0]),head:xf(W_,[0,y+1.42,0])}}
const xf=(M,p)=>[0,1,2].map(j=>M[j]*p[0]+M[4+j]*p[1]+M[8+j]*p[2]+M[12+j]);
// ---- ruined iron castle standing on a storybook page ----
function arena(broken,pillars){const R=I();box(R,[0,-.45,0],[90,.6,90],'#3b2f2a',0,0);box(R,[0,-.22,0],[19,.3,22],'#e8d9b5',.05,.03);box(R,[0,-.34,0],[20,.22,23],'#8a2f2a',.05,.03);
 for(let i=-4;i<=4;i++)for(let j=-5;j<=5;j++){const h=H1(i*7+j*13);box(R,[i*1.9,-.085+h*.012,j*1.9],[1.82,.14,1.82],h>.5?'#a39a8a':'#968d80',.04,0)}
 const wall=(x,z,yaw,h,w,k)=>{const M=mul(tr(x,0,z),ry(yaw));for(let i=0;i<w;i++){const hh=Math.max(1,Math.round(h*(.45+.55*H1(i*3+k))));for(let r=0;r<hh;r++)box(M,[(i-(w-1)/2)*1.25+(r%2)*.18,.42+r*.82,0],[1.2,.78,.8],(i+r)%3?C.stone:C.stone2,.08)}};
 wall(0,-9.5,0,7,13,1);wall(-9,-2,Math.PI/2,5,9,5);wall(9,-2,-Math.PI/2,5,9,9);if(!window.NOFRONT)wall(0,11,Math.PI,3,13,4);
 for(const{x,z}of pillars){box(R,[x,2.6,z],[1.1,5.2,1.1],C.iron2,.12);box(R,[x,5.4,z],[1.5,.4,1.5],C.iron,.1);box(R,[x,5.95,z],[.4,.7,.4],'#ffb347',.18,0)}
 for(let i=0;i<34;i++){const x=(H1(i)-.5)*16,z=(H1(i+50)-.5)*16;if(Math.abs(z)<2.2&&Math.abs(x)<7)continue;const s=.2+H1(i+9)*.55;box(mul(tr(x,s*.35,z),mul(ry(i),rz(H1(i+3)-.5))),[0,0,0],[s,s*.7,s],i%3?C.stone2:C.iron,.06)}
 if(broken){const M=mul(tr(7.7,0,.0),ry(Math.PI/2));for(let i=0;i<22;i++)box(mul(M,mul(tr((H1(i)-.5)*3,H1(i+2)*.5,H1(i+4)*1.6),rz(H1(i+6)*3))),[0,0,0],[.6,.4,.5],i%2?C.stone:C.stone2,.06)}}
// ---- 2D effects ----
function prj(p){const x=VP[0]*p[0]+VP[4]*p[1]+VP[8]*p[2]+VP[12],y=VP[1]*p[0]+VP[5]*p[1]+VP[9]*p[2]+VP[13],w=VP[3]*p[0]+VP[7]*p[1]+VP[11]*p[2]+VP[15];return w>.2?[(x/w+1)*W/2,(1-y/w)*H/2,w]:null}
const unit=(p)=>{const a=prj(p),b=prj([p[0],p[1]+1,p[2]]);return a&&b?Math.min(900,Math.abs(a[1]-b[1])):0};
function glow(p,r,col,al){const q=prj(p);if(!q)return;const rr=Math.max(2,Math.min(230,unit(p)*r)),g=out.createRadialGradient(q[0],q[1],0,q[0],q[1],rr);g.addColorStop(0,`rgba(${col},${al})`);g.addColorStop(.45,`rgba(${col},${al*.45})`);g.addColorStop(1,`rgba(${col},0)`);out.save();out.globalCompositeOperation='lighter';out.fillStyle=g;out.fillRect(q[0]-rr,q[1]-rr,rr*2,rr*2);out.restore()}
function aura(f,t,power){for(const h of f.fists){glow(h,.6+power*.55+.06*Math.sin(t*17),'40,140,255',.22+power*.22);const n=Math.round(5+power*9);for(let i=0;i<n;i++){const u=(t*(.9+H1(i))+H1(i*3))%1;glow([h[0]+(H1(i+1)-.5)*.9,h[1]-.3+u*(1+power),h[2]+(H1(i+2)-.5)*.9],.09*(1-u)+.02,'120,200,255',.75*(1-u))}}}
function bolt(a,b,t,seed,col,w){const p=prj(a),q=prj(b);if(!p||!q)return;const k=Math.floor(t*14);out.save();out.globalCompositeOperation='lighter';out.lineJoin='round';for(const[lw,c]of[[w*3.5,`rgba(${col},.28)`],[w,'rgba(245,255,255,.95)']]){out.strokeStyle=c;out.lineWidth=lw;out.beginPath();out.moveTo(p[0],p[1]);for(let i=1;i<9;i++){const u=i/9;out.lineTo(p[0]+(q[0]-p[0])*u+(H1(seed+k*11+i)-.5)*110,p[1]+(q[1]-p[1])*u+(H1(seed+k*7+i+40)-.5)*70)}out.lineTo(q[0],q[1]);out.stroke()}out.restore()}
function beam(a,b,t,seed){const u=(t*1.7+H1(seed))%1,p=mix(a,b,u),q=mix(a,b,Math.max(0,u-.22));const A=prj(p),B=prj(q);if(!A||!B)return;out.save();out.globalCompositeOperation='lighter';out.lineCap='round';for(const[lw,c]of[[46,'rgba(40,255,150,.25)'],[20,'rgba(90,255,180,.75)'],[7,'#f0fff8']]){out.strokeStyle=c;out.lineWidth=lw;out.beginPath();out.moveTo(A[0],A[1]);out.lineTo(B[0],B[1]);out.stroke()}out.restore();glow(p,.45,'90,255,180',.8)}
function dome(c,r,t,crack){const q=prj(c);if(!q)return;const R_=unit(c)*r;out.save();out.globalCompositeOperation='lighter';const g=out.createRadialGradient(q[0],q[1],R_*.55,q[0],q[1],R_);g.addColorStop(0,'rgba(60,255,170,0)');g.addColorStop(1,'rgba(90,255,190,.33)');out.fillStyle=g;out.beginPath();out.arc(q[0],q[1],R_,0,7);out.fill();out.strokeStyle='rgba(160,255,215,.85)';out.lineWidth=5;out.stroke();out.lineWidth=2;out.strokeStyle='rgba(160,255,215,.35)';for(let i=1;i<4;i++){out.beginPath();out.ellipse(q[0],q[1],R_*Math.abs(Math.cos(t*.5+i*.8)),R_,0,0,7);out.stroke();out.beginPath();out.ellipse(q[0],q[1]-R_*(i-2)*.45,R_*Math.sqrt(1-((i-2)*.45)**2),R_*.13,0,0,7);out.stroke()}
 if(crack){out.strokeStyle='#fff';out.lineWidth=4;for(let i=0;i<Math.ceil(crack*11);i++){let x=q[0],y=q[1]-R_*.2,a=i*2.4;out.beginPath();out.moveTo(x,y);for(let k=0;k<5;k++){a+=(H1(i*9+k)-.5)*1.2;x+=Math.cos(a)*R_*.19*crack;y+=Math.sin(a)*R_*.19*crack;out.lineTo(x,y)}out.stroke()}}out.restore()}
function shards(c,age){const q=prj(c);if(!q||age<0||age>2.2)return;const u=unit(c);out.save();out.globalAlpha=clamp(1-age/2.2);for(let i=0;i<46;i++){const a=H1(i)*6.283,sp=(1.5+H1(i+8)*4)*u,x=q[0]+Math.cos(a)*(u*1.4+sp*age),y=q[1]+Math.sin(a)*(u*1.4+sp*age)+age*age*u*1.6,s=14+H1(i+3)*44;out.translate(x,y);out.rotate(age*6+i);out.fillStyle='rgba(170,255,220,.6)';out.strokeStyle='#fff';out.lineWidth=2;out.beginPath();out.moveTo(0,-s);out.lineTo(s*.6,s*.5);out.lineTo(-s*.5,s*.2);out.closePath();out.fill();out.stroke();out.setTransform(1,0,0,1,0,0)}out.restore()}
function ringFx(c,age,col){if(age<0||age>1.2)return;const r=.5+age*9;out.save();out.globalCompositeOperation='lighter';out.strokeStyle=`rgba(${col},${1-age/1.2})`;out.lineWidth=26*(1-age/1.3);out.beginPath();let on=false;for(let i=0;i<=64;i++){const a=i/64*6.2832,p=prj([c[0]+Math.cos(a)*r,.12,c[2]+Math.sin(a)*r]);if(!p){on=false;continue}on?out.lineTo(p[0],p[1]):out.moveTo(p[0],p[1]);on=true}out.stroke();out.restore();for(let i=0;i<20;i++){const a=i*.314*1;glow([c[0]+Math.cos(a)*r*.8,.3+age*H1(i)*2,c[2]+Math.sin(a)*r*.8],.8+age,'200,185,160',.3*(1-age/1.2))}}
function smoke(c,n,t,sp){for(let i=0;i<n;i++){const u=(t*.12+H1(i))%1;glow([c[0]+(H1(i+5)-.5)*sp,c[1]+(H1(i+9)-.5)*2+u,c[2]+(H1(i+13)-.5)*sp],1.4,'120,115,130',.16)}}
function flash(a){if(a>0){out.fillStyle=`rgba(230,240,255,${Math.min(.8,a)})`;out.fillRect(0,0,W,H)}}
// ---- shots ----
// z (armored ruler) stands at +x facing -x; t (iron-hand guard) at -x facing +x
const Zb=()=>({x:3,z:0,yaw:-Math.PI/2,arms:'rest'}),Tb=()=>({x:-3,z:0,yaw:Math.PI/2,arms:'low',stance:.34});
const cam=(e,c,fv=32)=>({e,c,fv});
// each shot returns {z,t,cam,fx,broken,shake,sky}
function shot(id,l,d,g){const z=Zb(),t=Tb(),o={z,t,fx:[],power:.15,shake:0};const k=l/d;
 const faceZ=(dist,a=.5,fv=30)=>cam([z.x-Math.cos(a)*dist,2.5,z.z+Math.sin(a)*dist],[z.x,1.95,z.z],fv),faceT=(dist,a=.5,fv=30)=>cam([t.x+Math.cos(a)*dist,2.5,t.z+Math.sin(a)*dist],[t.x,1.8,t.z],fv);
 const wide=(a,dist,h=3.6)=>cam([Math.sin(a)*dist,h,Math.cos(a)*dist],[0,1.5,0],36);
 const overT=(p=0)=>cam([-9.2+p,3.7,3.6-p*.4],[1.2,1.55,-.1],31),overZ=(p=0)=>cam([9.2-p,3.7,3.6-p*.4],[-1.2,1.5,-.1],31);
 if(id==='n1'){if(l<9){o.cam=wide(1.5-.11*l,26-l*.9,9-l*.45);}else if(l<18){t.arms='guard';o.power=.2+(l-9)/14;o.cam=faceT(8.5-(l-9)*.22,.75)}else if(l<28){z.arms=l<23?'rest':'spread';o.cam=faceZ(9-(l-18)*.22,.75);if(l>23)o.fx.push('orbs')}else{const a=1.55-(l-28)*.1;o.cam=cam([Math.sin(a)*13.5,3.4,Math.cos(a)*13.5],[0,1.5,0],38);o.power=.35}}
 else if(id==='z1'){z.talk=1;z.arms=l<7?['rest','talk']:l<14?['rest','point']:l<21?['talk','talk']:'spread';z.look=.12*Math.sin(l*.7);
  o.cam=l<7?faceZ(8.6-l*.15,.55):l<14?overT(l*.1):l<18?faceZ(5.2,.2):l<23?cam([-1,.6,5.5-(l-18)*.2],[3,2,0],34):faceZ(9-(l-23)*.3,.9);if(l>22)o.fx.push('orbs')}
 else if(id==='t1'){t.talk=1;o.power=.3+.6*k;t.arms=l<8?'low':l<16?['low','guard']:'guard';if(l>18){t.crouch=.14*ease((l-18)/3);t.stance=.45}
  o.cam=l<6?faceT(8.8-l*.15,.5):l<12?overZ((l-6)*.15):l<17?faceT(5.2,.15):l<22?cam([.6,.5,5.6-(l-17)*.18],[-3,1.7,0],34):faceT(9.5-(l-22)*.4,1.0)}
 else if(id==='n2'){o.power=.55+.4*k;z.arms='spread';t.arms='guard';o.fx.push('dome');
  if(l<14){t.x=-5+l*.2;t.run=.25;o.fx.push('beams','bolts');o.cam=l<4.5?wide(.05,15.5,5):l<9?overZ((l-4.5)*.3):cam([-9.5,2.6,4],[0,1.7,0],34);o.shake=5}
  else if(l<21){t.x=-2.2+(l-14)*.12;t.run=.3;t.lean=.25;o.fx.push('bolts','beams','cracks');o.cam=cam([3.2,.8,6.8-(l-14)*.15],[-1.2,1.4,0],34);o.shake=8}
  else{t.x=-1.35+(l-21)*.05;t.run=.3;t.lean=.18;o.power=1;o.fx.push('beams','cracks','dim');o.cam=l<26?faceT(7.6-(l-21)*.25,.4):wide(-.15,13,2.2);o.shake=4}}
 else if(id==='z2'){z.talk=1;t.x=-.9+l*.02;t.run=.25;t.lean=.2;o.power=1;t.arms='guard';o.fx.push('dome','beams','cracks','dim');z.arms=l<9?'guard':'up';o.crack=.2+.4*k;o.shake=5;
  o.cam=l<5?faceZ(7,1.15):l<9?overT(1.2):l<13?faceZ(5.4,1.25):l<17?cam([-7.5,1,4.5],[1,1.8,0],34):faceZ(9-(l-17)*.2,1.1)}
 else if(id==='t2'){t.x=-.4;t.talk=1;t.arms=['guard','low'];o.power=1;z.arms='guard';o.fx.push('dome','dim');o.crack=.6;o.cam=faceT(6-l*.3,.25)}
 else if(id==='n3'){o.power=1;z.arms='guard';z.nod=-.25;o.crack=.65;
  if(l<6){t.x=-.6;t.crouch=.28;t.stance=.5;t.arms='back';o.fx.push('dome','dim');o.cam=l<3.5?faceT(8-l*.5,.9):cam([2,.5,6],[-.6,1.6,0],34);o.shake=l*2}
  else if(l<14){const u=ease((l-6)/3.5);t.x=-.6+3.4*u;t.y=11*u;t.arms='up';o.fx.push('dome','smoke');o.cam=cam([-7,2+t.y*.55,11],[t.x*.6,1.8+t.y*.92,0],38);if(l>10){o.cam=cam([t.x+1.5,t.y+5.5,5.5],[t.x+.5,t.y-.5,0],46)}}
  else if(l<19){t.x=2.8;t.y=11-.6*ease((l-14)/5);t.arms='up';o.fx.push('smoke','dome');o.cam=l<16.5?cam([-3,9,8],[2.8,t.y+1.2,0],36):faceZ(9,.85);if(l>=16.5){z.nod=-.5}}
  else if(l<20.6){const u=clamp((l-19)/1.6);t.x=2.6;t.y=10.4-7.2*u*u;t.arms='thrust';t.lean=.7;o.fx.push('dome','meteor');o.cam=cam([-7.5,3.5,10],[2,3.5+2*(1-u),0],40);o.shake=8}
  else{const a=l-20.6;t.x=1.2-.5*ease(a);t.y=Math.max(0,3.2-a*9);t.arms='thrust';t.crouch=.2;t.lean=.3;z.x=3+3.6*ease(a/1.4);z.fall=a*.9;o.age=a;o.fx.push('impact');o.broken=a>1.2;o.cam=a<2.6?wide(-.25,17,5):cam([-4,4,9],[3.5,1,0],34);o.shake=Math.max(0,22-a*9)}}
 else if(id==='z3'){z.x=6.6;z.fall=.62;z.yaw=-Math.PI/2;z.arms='low';z.talk=1;z.nod=.3;t.x=.6;t.arms='rest';o.broken=true;o.power=.4;o.fx.push('smoke');o.cam=l<5.5?cam([3.2-l*.1,2.6,5.2],[6.9,.9,0],32):cam([2.4,3.8,3.4-(l-5.5)*.1],[7.1,.7,0],30)}
 else if(id==='t3'){z.x=6.6;z.fall=.75;t.x=.6;t.talk=1;t.arms='rest';o.broken=true;o.power=.45;o.cam=faceT(6,.2)}
 else{z.x=6.8;z.fall=ease(.75+l);z.arms='low';t.x=.4;t.arms='rest';t.stance=.2;o.broken=true;o.power=Math.max(0,.5-k*.5);o.circlet=l;
  if(l<8){o.age=l*.8;o.fx.push('impact','smoke');o.cam=l<4?wide(-.35,16,5):cam([1,3,8],[5.5,1,0],34)}
  else if(l<16){o.cam=cam([5.2-(l-8)*.08,2.6,8],[1.3,1.3,.4],34);o.fx.push('smoke')}
  else if(l<23){t.look=.2;o.cam=faceT(9-(l-16)*.15,.55)}
  else{const a=-.3-(l-23)*.05;o.cam=cam([Math.sin(a)*(15+(l-23)),4+(l-23)*.8,Math.cos(a)*(15+(l-23))],[3.2,1.1,0],37)}}
 return o}
let SUBS=[];
function setupDuel(subs){SUBS=subs;document.fonts.load('60px Os')}
function renderDuel(f,fps){const g=f/fps;const s=SEG.find(s=>g<s[1])||SEG[SEG.length-1],id=s[2],l=g-s[0],o=shot(id,l,s[1]-s[0],g);
 const c=o.cam,sh=o.shake||0,j=[(H1(Math.floor(g*24))-.5)*sh*.012,(H1(Math.floor(g*24)+9)-.5)*sh*.012,0];
 eye=add(c.e,j);VP=mul(persp(c.fv*Math.PI/180,W/H,.1,160),look(eye,add(c.c,j)));window.WARM=.5;window.NOFOG=true;LIST=[];
 arena(o.broken);LIST.forEach(d=>d.bg=1);
 const Z=fighter('z',o.z,g),T=fighter('t',o.t,g);
 if(o.circlet!==undefined){const u=ease((o.circlet-6)/6),x=5.4-4.3*u,M=mul(tr(x,.36,1.0),rz(u*12.566+ (u>=1?0:0)));for(let i=0;i<10;i++){const a=i/10*6.283;box(M,[Math.cos(a)*.3,Math.sin(a)*.3,0],[.2,.16,.2],C.gold,.04);if(i%2===0)box(mul(M,mul(tr(Math.cos(a)*.42,Math.sin(a)*.42,0),rz(a))),[0,0,0],[.14,.08,.1],C.copper,.02)}}
 shadowPass();out.save();out.clearRect(0,0,W,H);
 const sk=out.createLinearGradient(0,0,0,1500);const dim=o.fx.includes('dim');sk.addColorStop(0,dim?'#0b1030':'#20183f');sk.addColorStop(.55,dim?'#1d2a52':'#6a4a78');sk.addColorStop(1,dim?'#33486a':'#e79a6a');out.fillStyle=sk;out.fillRect(0,0,W,H);
 for(let i=0;i<16;i++){out.fillStyle='rgba(30,26,52,.22)';out.beginPath();out.ellipse((H1(i)*1500+g*(8+i))%1500-200,H1(i+4)*800,240,60,0,0,7);out.fill()}
 flush(1);out.drawImage(gc,0,0,W,H);flush(0);out.drawImage(gc,0,0,W,H);
 const zc=Z.chest,has=n=>o.fx.includes(n);
 if(dim){out.fillStyle='rgba(8,14,45,.28)';out.fillRect(0,0,W,H)}
 aura(T,g,o.power);glow(zc,.5,'90,255,180',.35);
 if(has('orbs'))for(let i=0;i<7;i++){const a=g*1.6+i*.9;glow([o.z.x+Math.cos(a)*1.6,2+Math.sin(a*1.7)*.8,o.z.z+Math.sin(a)*1.6],.28,'90,255,180',.9)}
 if(has('beams'))for(let i=0;i<4;i++)beam(Z.fists[i%2],add(T.chest,[0,(H1(i)-.5)*1.6,(H1(i+2)-.5)*2.2]),g,i*5);
 if(has('bolts')){for(let i=0;i<3;i++){const x=-2+i*2.2+H1(i+Math.floor(g*3))*2;if(H1(Math.floor(g*5)+i)>.45)bolt([x,9,-3+i*2],[x+.5,0,-2+i*1.6],g,i*31,'120,255,200',5)}}
 if(has('cracks'))for(let i=0;i<9;i++){const a=i*.7,r=1+H1(i)*2;bolt([o.t.x,.05,o.t.z],[o.t.x+Math.cos(a)*r,.05,o.t.z+Math.sin(a)*r],0,i*13,'60,150,255',3)}
 if(has('dome')&&!(id==='n3'&&l>=20.6))dome([o.z.x,1.5,0],2.3,g,o.crack||(has('cracks')?.15:0));
 if(has('smoke'))smoke(o.t.y>3?[o.t.x,o.t.y-.5,0]:[4,1,-1],o.t.y>3?22:12,g,o.t.y>3?8:6);
 if(has('meteor'))for(let i=0;i<14;i++)glow([o.t.x-.12*i*.3,o.t.y+1+i*.55,0],1.5-i*.07,'60,160,255',.6-i*.035);
 if(has('impact')){const a=o.age;const hit=id==='n3'?[3,1.5,0]:[3,.3,0];ringFx(hit,a,'130,200,255');if(id==='n3'){shards([3,1.5,0],a);if(a<.6)glow(hit,6*(1-a),'200,230,255',1);flash(.8-a*2.4)}}
 // lightning flash fallback on impacts
 for(const p of[0.05,23,100.8,103.2,111,123,140,151.6,191.15]){const a=g-p;if(a>=0&&a<.3)flash(.55*(1-a/.3))}
 const v=out.createRadialGradient(540,900,520,540,960,1250);v.addColorStop(0,'rgba(6,8,24,0)');v.addColorStop(1,'rgba(6,8,24,.55)');out.fillStyle=v;out.fillRect(0,0,W,H);
 const sub_=SUBS.find(x=>g>=x.a&&g<x.b);
 if(sub_){out.textAlign='center';out.textBaseline='middle';out.lineJoin='round';out.font='66px Os';const ls=wrapText(sub_.t,900),y=1520;
  out.font='34px Os';const bw=out.measureText(sub_.n).width+36;out.fillStyle=sub_.c;out.beginPath();out.roundRect(540-bw/2,y-98,bw,50,9);out.fill();out.fillStyle='#14121c';out.fillText(sub_.n,540,y-72);
  out.font='66px Os';out.strokeStyle='#17131a';out.lineWidth=12;out.fillStyle='#fff';ls.forEach((s,i)=>{out.strokeText(s,540,y+i*78);out.fillText(s,540,y+i*78)})}
 if(g>220.7){out.fillStyle=`rgba(0,0,0,${clamp(g-220.7)})`;out.fillRect(0,0,W,H)}
 out.restore();return document.getElementById('out').toDataURL('image/jpeg',.92)}
window.setupDuel=setupDuel;window.renderDuel=renderDuel;
