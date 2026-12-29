'use strict';
let J=null;const sceneAt3=g=>J.adegan.find(a=>g<a.mulai+a.durasi)||J.adegan[J.adegan.length-1];
const OTHER={penjaga:'penguasa',penguasa:'penjaga'};
function setup3(j){J=j;document.fonts.load('66px Os')}
function base(a,l){const k=a.posisi;for(let i=1;i<k.length;i++)if(l<=k[i].t){const u=clamp((l-k[i-1].t)/((k[i].t-k[i-1].t)||1));return{x:lerp(k[i-1].x,k[i].x,u),z:lerp(k[i-1].z,k[i].z,u),y:lerp(k[i-1].y,k[i].y,u)}}return{...k[k.length-1]}}
// actor state at global time g, after beats + collision guard
function state(g){const out={};for(const n of['penjaga','penguasa']){
  const sc=sceneAt3(g),a=sc.aktor.find(a=>a.nama===n),p=base(a,g-sc.mulai),ag=applyAgileIdle({seed:n==='penjaga'?1:3},g);
  const st={nama:n,x:p.x,z:p.z+Math.sin(g*.9+(n==='penjaga'?0:2))*.06,y:p.y,radius:J.character_costume_lock[n].radius_m,arms:n==='penjaga'?'low':'rest',run:0,lean:0,crouch:ag.pose.kneeFlex,pose:ag.pose};
  // latest beat (may have started in the previous shot)
  let b=null,bt=0;for(const s of J.adegan){if(s.mulai>g)break;for(const x of s.aktor.find(a=>a.nama===n).aksi)if(s.mulai+x.mulai<=g){b=x;bt=s.mulai+x.mulai}}
  if(b){const t=g-bt,d=b.durasi,an=b.anticipation_sec;
   if(t<an)st.crouch+=.13*Math.sin(Math.PI*t/an);
   else if(t<an+d){const u=(t-an)/d,env=Math.sin(Math.PI*u);st.x+=b.dx*(n==='penjaga'?1:-1)*env;st.z+=b.dz*env;st.run=(b.dx||b.dz)?.35*env:0;st.lean=b.lean_deg*Math.PI/180*env;if(b.lengan)st.arms=b.lengan;if(b.jenis==='land_crouch')st.crouch+=.3*env;if(b.jenis==='sidestep_evade')st.crouch+=.08*env}
   else if(t<an+d+.3){const u=(t-an-d)/.3;st.crouch+=.06*Math.sin(Math.PI*u)*(1-u)}}
  if(n==='penguasa'&&g>=173.6){st.crouch=.6+ag.pose.kneeFlex;st.stance=.5;st.nod=.22;if(!st.lean)st.lean=.1}
  if(n==='penjaga'){st.stance=.34;if(g>=151.5&&g<157.5)st.crouch+=.18}
  if(sc.dialog.some(d=>g-sc.mulai>=d.mulai&&g-sc.mulai<d.selesai&&d.nama===J.character_costume_lock[n].label))st.talk=1;
  out[n]=st}
 // collision guard (skill script); it forces y=0, so keep the scripted leap height
 const list=[out.penjaga,out.penguasa],ys=list.map(s=>s.y),C_=J.collision_policy,W_=C_.batas_dinding;
 for(let k=0;k<3;k++){clampActorsAwayFromPillars(list,C_.pilar,C_.pillar_clearance_m);for(const s of list){const m=s.radius+C_.pillar_clearance_m;s.x=Math.max(-W_.x+m,Math.min(W_.x-m,s.x));s.z=Math.max(W_.z_belakang+m,Math.min(W_.z_depan-m,s.z))}}
 list.forEach((s,i)=>s.y=ys[i]);
 for(const n in out){const s=out[n],o=out[OTHER[n]];s.yaw=Math.atan2(o.x-s.x,o.z-s.z)*.92+(n==='penjaga'?.12:-.12)+s.pose.torsoTwistY;s.look=Math.max(-.5,Math.min(.5,Math.atan2(o.x-s.x,o.z-s.z)-s.yaw))}
 return out}
function camOf(sc,g,S){const tp=sc.kamera.tipe,f=sc.kamera.focus_lock_target,l=g-sc.mulai,k=ease(l/sc.durasi);
 if(f==='arena'){const a=-.35+l*.045+(sc.mulai%2?.2:0),mx=(S.penjaga.x+S.penguasa.x)/2,d=19-k*2.5+Math.abs(S.penjaga.x-S.penguasa.x)*.9;return{e:[mx+Math.sin(a)*d,5.2,Math.cos(a)*d],c:[mx,1.3+S.penjaga.y*.4,0],fv:36}}
 const s=S[f],o=S[OTHER[f]],side=f==='penjaga'?1:-1,at=(ang,d,h)=>[s.x+side*Math.cos(ang)*d,h+s.y,s.z+Math.sin(ang)*d],c=[s.x,1.6+s.y,s.z];
 if(tp==='dolly_in_dramatic')return{e:at(.68,11.5-2.6*(1-Math.pow(1-clamp(l/sc.durasi),3)),2.7),c,fv:31};
 if(tp==='orbit_hero')return{e:at(.35+l*.14,11,3.2),c,fv:32};
 if(tp==='low_angle_track')return{e:at(.65+l*.03,11.5,.7),c:[s.x,1.75+s.y,s.z],fv:33};
 if(tp==='whip_pan_focus')return{e:at(.55,10-k,2.7),c,fv:31};
 // over_the_shoulder: from behind the opponent, focus locked on the target
 const dx=s.x-o.x,dz=s.z-o.z,L=Math.hypot(dx,dz)||1,ux=dx/L,uz=dz/L;return{e:[o.x-ux*6.5-uz*side*-3.2,3.9+s.y*.6,o.z-uz*6.5+ux*side*-3.2],c:[s.x-ux*.6,1.55+s.y,s.z],fv:30}}
function camera3(sc,g,S){let c=camOf(sc,g,S);const l=g-sc.mulai,i=J.adegan.indexOf(sc);
 if(sc.kamera.tipe==='whip_pan_focus'&&i>0&&l<CAMERA_PRESETS.whip_pan_focus.transitionSec){const p=camOf(J.adegan[i-1],sc.mulai-.001,state(sc.mulai-.001)),u=1-Math.pow(1-l/.35,4);c={e:mix(p.e,c.e,u),c:mix(p.c,c.c,u),fv:lerp(p.fv,c.fv,u)}}return c}
// hide pillars standing between the camera and any actor
function blocked(P,e,S){return Object.values(S).some(s=>{const dx=s.x-e[0],dz=s.z-e[2],u=Math.max(0,Math.min(1,((P.x-e[0])*dx+(P.z-e[2])*dz)/(dx*dx+dz*dz||1)));return Math.hypot(e[0]+dx*u-P.x,e[2]+dz*u-P.z)<P.radius+s.radius+.3})||Math.hypot(P.x-e[0],P.z-e[2])<3}
function render3(f,fps){const g=f/fps,sc=sceneAt3(g),S=state(g),c=camera3(sc,g,S);
 const sh=(g>=172.1&&g<174)?18*(174-g)/1.9:(g>=101&&g<117)?3:0,j=[(H1(Math.floor(g*24))-.5)*sh*.012,(H1(Math.floor(g*24)+9)-.5)*sh*.012,0];
 eye=add(c.e,j);VP=mul(persp(c.fv*Math.PI/180,W/H,.1,160),look(eye,add(c.c,j)));window.WARM=.5;window.NOFOG=true;LIST=[];
 window.NOFRONT=eye[2]>8;
 arena(g>174,J.collision_policy.pilar.filter(P=>!blocked(P,eye,S)));LIST.forEach(d=>d.bg=1);
 const T=fighter('t',S.penjaga,g),Z=fighter('z',S.penguasa,g);
 if(g>192){const u=ease((g-197)/6),x=5-3.6*u,M=mul(tr(x,.36,1.5),rz(u*12.566));for(let i=0;i<10;i++){const a=i/10*6.283;box(M,[Math.cos(a)*.3,Math.sin(a)*.3,0],[.2,.16,.2],C.gold,.04)}}
 shadowPass();out.save();out.clearRect(0,0,W,H);const dim=g>=106&&g<172;
 const sk=out.createLinearGradient(0,0,0,1500);sk.addColorStop(0,dim?'#0b1030':'#20183f');sk.addColorStop(.55,dim?'#1d2a52':'#6a4a78');sk.addColorStop(1,dim?'#33486a':'#e79a6a');out.fillStyle=sk;out.fillRect(0,0,W,H);
 flush(1);out.drawImage(gc,0,0,W,H);flush(0);out.drawImage(gc,0,0,W,H);
 const pow=g<69.7?.2:g<96.8?.45:g<172?.85:.2;aura(T,g,pow);
 if(g>=96.8&&g<148)for(let i=0;i<3;i++)beam(Z.fists[i%2],add(T.chest,[0,H1(i)-.5,H1(i+2)*1.6-.8]),g,i*5);
 if(g>=101&&g<148&&H1(Math.floor(g*5))>.6)bolt([H1(Math.floor(g*3))*6-3,9,-3],[0,0,-2],g,31,'120,255,200',5);
 if(g>=106&&g<172.1)dome([S.penguasa.x,1.5,S.penguasa.z],2.2,g,g>133?Math.min(.7,(g-133)/30+.2):0);
 const a=g-172.1;if(a>=0&&a<2.2){ringFx([3,0,0],a,'130,200,255');shards([3,1.5,0],a);flash(.8-a*2.4)}
 for(const p of[23,101,103.2,111,140]){const q=g-p;if(q>=0&&q<.25)flash(.4*(1-q/.25))}
 const d=sc.dialog.find(d=>g-sc.mulai>=d.mulai&&g-sc.mulai<d.selesai);
 if(d){out.textAlign='center';out.textBaseline='middle';out.lineJoin='round';out.font='66px Os';const ls=wrapText(cleanVoTags(d.teks),900),bottom=H-J.subtitle_safe_bottom_px,y=bottom-40-(ls.length-1)*78;
  out.font='34px Os';const bw=out.measureText(d.nama).width+36;out.fillStyle=d.warna;out.beginPath();out.roundRect(540-bw/2,y-98,bw,50,9);out.fill();out.fillStyle='#14121c';out.fillText(d.nama,540,y-72);
  out.font='66px Os';out.strokeStyle='#17131a';out.lineWidth=12;out.fillStyle='#fff';ls.forEach((s,i)=>{out.strokeText(s,540,y+i*78);out.fillText(s,540,y+i*78)})}
 if(g>220.7){out.fillStyle=`rgba(0,0,0,${clamp(g-220.7)})`;out.fillRect(0,0,W,H)}
 out.restore();return document.getElementById('out').toDataURL('image/jpeg',.92)}
// numeric audit over the whole timeline
function audit(){const C_=J.collision_policy;let pil=1e9,wall=1e9,sep=1e9,low=0;for(let g=0;g<221.6;g+=1/15){const S=state(g),l=Object.values(S);for(const s of l){for(const P of C_.pilar)pil=Math.min(pil,Math.hypot(s.x-P.x,s.z-P.z)-P.radius-s.radius);wall=Math.min(wall,C_.batas_dinding.x-Math.abs(s.x)-s.radius,s.z-C_.batas_dinding.z_belakang-s.radius);low=Math.min(low,s.y)}
  sep=Math.min(sep,Math.hypot(l[0].x-l[1].x,l[0].z-l[1].z)-(l[0].y>2?-9:l[0].radius+l[1].radius))}return{pil,wall,sep,low}}
Object.assign(window,{setup3,render3,audit});
