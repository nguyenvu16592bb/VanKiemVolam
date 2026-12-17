// Engine dùng chung cho 20 trang vùng luyện cấp Lv1-200 (Galacean isometric 45°).
import { WebGLEngine, Camera, Color, DirectLight, MeshRenderer, PBRMaterial, PrimitiveMesh, Script, Vector3, BackgroundMode, Texture2D, TextureFormat } from "@galacean/engine";
import { ZONES, zoneRange, bossLevel, loadSave, storeSave } from "./zone-data.js";

const ZI = window.ZONE_INDEX;                       // 0..19, đặt trong từng trang zone-XX.html
const Z = ZONES[ZI], [LV_MIN, LV_MAX] = zoneRange(ZI), BOSS_LV = bossLevel(ZI);
const $ = id => document.getElementById(id);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), dist=(x1,z1,x2,z2)=>Math.hypot(x2-x1,z2-z1);
let seed = 1234 + ZI*777; const rnd=()=>{ seed=(seed*1103515245+12345)%2147483648; return seed/2147483648; };

const save = loadSave();
const P = { x:0, z:26, yaw:Math.PI, lv:save.lv, xp:save.xp, gold:save.gold,
  maxHp:100+(save.lv-1)*45, maxMp:50+(save.lv-1)*12, atk:20+save.lv*7, speed:9.0,
  atkCd:0, atkAnim:0, dead:0 };
P.hp=P.maxHp; P.mp=P.maxMp;
const xpNext = () => Math.round(60*Math.pow(P.lv,1.25));
const G = { time:0, zoom:68, zoomTarget:68, camX:0, camZ:20, dest:null, keys:{},
  joy:{x:0,y:0,active:false}, auto:false, cd:{qi:0,aoe:0,heal:0}, mobs:[], projs:[], fx:[], portalCd:3 };
const WORLD = 42;
window.__zone = { index:ZI, lvMin:LV_MIN, lvMax:LV_MAX, bossLv:BOSS_LV, get zoom(){return G.zoom;},
  get playerLv(){return P.lv;}, mobs:()=>G.mobs.map(m=>({name:m.name,lv:m.lv,boss:!!m.boss,hp:Math.ceil(m.hp),maxHp:m.maxHp})) };

let engine, scene, camEntity, camera, root, playerEnt, rig={};
const MATS={};
const hexColor=h=>new Color(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,1);
function mat(hex,rough=0.9,emis=0){ const k=hex+"_"+emis; if(MATS[k])return MATS[k];
  const m=new PBRMaterial(engine); const c=hexColor(hex); m.baseColor=c; m.roughness=rough; m.metallic=0;
  if(emis){ m.emissiveColor=c; m.emissiveIntensity=emis; } MATS[k]=m; return m; }
function mesh(parent,geo,material,x=0,y=0,z=0,ry=0){ const e=parent.createChild("m");
  const r=e.addComponent(MeshRenderer); r.mesh=geo; r.setMaterial(material);
  e.transform.setPosition(x,y,z); if(ry)e.transform.setRotation(0,ry,0); return e; }
const box=(p,w,h,d,m,x,y,z,ry)=>mesh(p,PrimitiveMesh.createCuboid(engine,w,h,d),m,x,y,z,ry);
const sph=(p,r,m,x,y,z)=>mesh(p,PrimitiveMesh.createSphere(engine,r,12),m,x,y,z);
const cyl=(p,rt,rb,h,m,x,y,z,seg=10)=>mesh(p,PrimitiveMesh.createCylinder(engine,rt,rb,h,seg),m,x,y,z);
const cone=(p,r,h,m,x,y,z,seg=10)=>mesh(p,PrimitiveMesh.createCone(engine,r,h,seg),m,x,y,z);

function groundTexture(){ return new Promise(res=>{
  const c=document.createElement("canvas"); c.width=c.height=1024; const g=c.getContext("2d");
  const finish=()=>{ const t=new Texture2D(engine,1024,1024,TextureFormat.R8G8B8A8,true,true);
    t.setImageSource(c); t.generateMipmaps(); res(t); };
  if(Z.theme==="canyon"){ const img=new Image();
    img.onload=()=>{ // ảnh 2.5D doanh trại hẻm núi làm nền vùng 1
      const s=Math.max(1024/img.width,1024/img.height);
      g.drawImage(img,(1024-img.width*s)/2,(1024-img.height*s)/2,img.width*s,img.height*s); finish(); };
    img.onerror=()=>{ procedural(g); finish(); }; img.src="../assets/canyon-camp.jpg"; }
  else { procedural(g); finish(); }
  function procedural(g){ const cols=Z.ground; g.fillStyle=cols[0]; g.fillRect(0,0,1024,1024);
    for(let i=0;i<2600;i++){ g.fillStyle=cols[i%3]; g.globalAlpha=0.25+rnd()*0.4;
      g.beginPath(); g.ellipse(rnd()*1024,rnd()*1024,8+rnd()*46,5+rnd()*26,rnd()*3,0,7); g.fill(); }
    g.globalAlpha=0.5; g.strokeStyle=cols[1]; g.lineWidth=26;   // đường mòn uốn
    g.beginPath(); g.moveTo(0,760); g.bezierCurveTo(300,560,620,820,1024,420); g.stroke();
    g.beginPath(); g.moveTo(240,1024); g.bezierCurveTo(420,700,560,420,820,0); g.stroke();
    g.globalAlpha=1; }
});}
function texMat(tex){ const m=new PBRMaterial(engine); m.baseTexture=tex; m.roughness=0.95; return m; }

function prop(x,z){ const g=root.createChild("prop"); g.transform.setPosition(x,0,z);
  const s=0.55+rnd()*0.6, a=Z.accent;
  switch(Z.prop){
    case "tent": cone(g,1.35*s,1.7*s,mat(rnd()<0.4?0x7a3428:0x8a6a42),0,0.85*s,0,4);
      box(g,0.08,2.6*s,0.08,mat(0x6a4a2a),0,1.3*s,0); break;
    case "bamboo": for(let i=0;i<6;i++){ const bx=(rnd()-0.5)*1.6,bz=(rnd()-0.5)*1.6;
      cyl(g,0.07,0.09,4.6*s,mat(0x3e9c4e),bx,2.3*s,bz,6); sph(g,0.55*s,mat(0x57b84e),bx,4.4*s,bz); } break;
    case "pine": cyl(g,0.16,0.24,1.4*s,mat(0x5a3d24),0,0.7*s,0,7);
      cone(g,1.25*s,2.6*s,mat(0x2e6a4e),0,2.6*s,0,9); cone(g,0.9*s,2.0*s,mat(0x38805c),0,3.9*s,0,9);
      sph(g,0.7*s,mat(0xffffff),0,4.9*s,0); break;
    case "palm": cyl(g,0.14,0.22,3.4*s,mat(0x8a6a42),0,1.7*s,0,7);
      for(let i=0;i<6;i++){ const an=i/6*Math.PI*2; const lf=box(g,2.4*s,0.08,0.5*s,mat(0x2e9c5e),Math.cos(an)*1.1*s,3.6*s,Math.sin(an)*1.1*s,-an*57); } break;
    case "cactus": cyl(g,0.34*s,0.4*s,2.6*s,mat(0x3e8a4e),0,1.3*s,0,9);
      cyl(g,0.2*s,0.2*s,1.1*s,mat(0x3e8a4e),0.62*s,1.9*s,0,8); break;
    case "lava": cone(g,1.5*s,2.2*s,mat(0x3a2a28),0,1.1*s,0,7);
      sph(g,0.55*s,mat(a,0.6,1.6),0,2.3*s,0); cyl(g,1.1*s,1.3*s,0.14,mat(a,0.5,1.2),1.6*s,0.07,0.8*s,14); break;
    case "ice": cone(g,0.8*s,3.2*s,mat(0xbfe4f8,0.35,0.25),0,1.6*s,0,6);
      cone(g,0.5*s,2.0*s,mat(0x9fd0f0,0.35,0.25),0.9*s,1.0*s,0.4*s,6); break;
    case "crystal": cone(g,0.45*s,2.2*s,mat(a,0.3,0.45),0,1.1*s,0,6);
      cone(g,0.3*s,1.4*s,mat(a,0.3,0.35),0.8*s,0.7*s,0.3*s,6); break;
    case "grave": box(g,0.8*s,1.5*s,0.22*s,mat(0x8a8a92),0,0.75*s,0,rnd()*30);
      box(g,1.1*s,0.3*s,0.7*s,mat(0x6e6e76),0,0.15*s,0); break;
    case "pillar": cyl(g,0.55*s,0.65*s,4.4*s,mat(0xc8b898),0,2.2*s,0,10);
      box(g,1.7*s,0.5*s,1.7*s,mat(a),0,4.6*s,0); box(g,1.6*s,0.5*s,1.6*s,mat(0xa89878),0,0.25*s,0); break;
    case "dead": cyl(g,0.12,0.26,2.8*s,mat(0x4a3a2c),0,1.4*s,0,7);
      cyl(g,0.05,0.09,1.6*s,mat(0x4a3a2c),0.6*s,2.6*s,0,6); break;
    case "cherry": cyl(g,0.18,0.3,2.0*s,mat(0x5a3d24),0,1.0*s,0,7);
      sph(g,1.5*s,mat(0xf2a8c8),0,3.2*s,0); sph(g,1.1*s,mat(0xf8c0d8),1.0*s,2.7*s,0.4*s); break;
    default: cyl(g,0.18,0.3,1.8*s,mat(0x5a3d24),0,0.9*s,0,7);
      sph(g,1.5*s,mat(0x3e8a3e),0,3.0*s,0); sph(g,1.05*s,mat(0x4e9c46),1.0*s,2.4*s,0.4*s);
  }
  if(Z.prop==="rock"||rnd()<0.35){ const rk=sph(g,0.65*s,mat(0x7a6a58),1.6*s,0.3*s,1.1*s); rk.transform.setScale(1,0.55,1); }
}
function portal(x,z,label,color){ const g=root.createChild("portal"); g.transform.setPosition(x,0,z);
  cyl(g,2.1,2.3,0.22,mat(color,0.5,0.9),0,0.11,0,24);
  cyl(g,0.16,0.16,4.6,mat(0x6a4a2a),-2.0,2.3,0,8); cyl(g,0.16,0.16,4.6,mat(0x6a4a2a),2.0,2.3,0,8);
  box(g,4.8,0.5,0.5,mat(color,0.6,0.5),0,4.7,0);
  const el=document.createElement("div"); el.className="nlabel portal-label"; el.textContent=label;
  $("labels").appendChild(el); return {x,z,label:el}; }
let portals=[];

function buildCharacter(bodyColor,scale=1,sword=true){ const g=root.createChild("char");
  const skin=mat(0xf2c49a), body=mat(bodyColor), dark=mat(0x2a2a34);
  const torso=cyl(g,0.34,0.46,0.95,body,0,1.05,0,10);
  sph(g,0.34,skin,0,1.86,0); sph(g,0.36,mat(0x1c1611),0,1.99,-0.06);      // đầu + tóc
  cyl(g,0.13,0.13,0.34,mat(0x1c1611),0,2.32,-0.05,8);                      // búi tóc
  const mkArm=sx=>{ const a=g.createChild("arm"); a.transform.setPosition(sx*0.46,1.42,0);
    cyl(a,0.13,0.11,0.85,body,0,-0.4,0,8); sph(a,0.13,skin,0,-0.86,0); return a; };
  const mkLeg=sx=>{ const l=g.createChild("leg"); l.transform.setPosition(sx*0.2,0.62,0);
    cyl(l,0.16,0.13,0.62,dark,0,-0.3,0,8); return l; };
  const armL=mkArm(-1), armR=mkArm(1), legL=mkLeg(-1), legR=mkLeg(1);
  if(sword){ const sw=armR.createChild("sword"); sw.transform.setPosition(0,-0.9,0.1);
    box(sw,0.07,1.5,0.16,mat(0xc8d8f0,0.25,0.35),0,0.85,0);
    box(sw,0.34,0.09,0.3,mat(0xd8a83a),0,0.08,0); cyl(sw,0.05,0.05,0.34,mat(0x3a2a1c),0,-0.12,0,7); }
  cyl(g,0.62,0.62,0.03,mat(0x000000),0,0.02,0,18);                          // bóng tròn
  g.transform.setScale(scale,scale,scale);
  return {g,armL,armR,legL,legR}; }

function spawnMobs(){
  const cols=[0x8a4a3a,0x5a6a8a,0x6a8a4a,0x9a5a8a];
  for(let i=0;i<12;i++){ const lv=LV_MIN+Math.floor(rnd()*10);
    const near=i<4; // vài quái gần cổng vào để đánh ngay
    const x=near?(rnd()-0.5)*20:(rnd()-0.5)*70, z=near?10+rnd()*10:-30+rnd()*52;
    makeMob(Z.mobs[i%3],lv,x,z,false,cols[i%4]); }
  makeMob(Z.boss,BOSS_LV,0,-34,true,0x7a1e2e);                              // boss cuối map
}
function makeMob(name,lv,x,z,boss,color){
  const scale=boss?2.3:1.05+rnd()*0.35;
  const c=buildCharacter(color,scale,boss);
  const maxHp=Math.round((40+lv*38)*(boss?14:1));
  const el=document.createElement("div"); el.className="nlabel"+(boss?" boss-label":"");
  el.innerHTML=`<div>${boss?"👑 ":""}${name} <span class="lv">Lv.${lv}</span></div><div class="hpbar"><i></i></div>`;
  $("labels").appendChild(el);
  G.mobs.push({name,lv,boss,x,z,homeX:x,homeZ:z,yaw:0,hp:maxHp,maxHp,
    dmg:Math.round((3+lv*1.15)*(boss?3.2:1)), exp:Math.round((25+lv*9)*(boss?25:1)),
    gold:Math.round((4+lv*1.6)*(boss?40:1)), speed:boss?2.6:3.1+rnd(),
    ent:c.g, rig:c, label:el, hpFill:el.querySelector("i"), atkCd:0, anim:rnd()*9, dead:0, scale, aoeCd:4});
}

function toast(t){ const e=$("toast"); e.textContent=t; e.style.display="block";
  clearTimeout(e._t); e._t=setTimeout(()=>e.style.display="none",2800); }
function saveNow(){ storeSave({lv:P.lv,xp:P.xp,gold:P.gold}); }
function refreshHud(){ $("lvname").textContent=`Lv.${P.lv} Nguyễn Vũ`;
  $("hpfill").style.width=clamp(P.hp/P.maxHp*100,0,100)+"%";
  $("hptxt").textContent=`${Math.ceil(P.hp)} / ${P.maxHp}`;
  $("mpfill").style.width=clamp(P.mp/P.maxMp*100,0,100)+"%";
  $("mptxt").textContent=`${Math.floor(P.mp)} / ${P.maxMp}`;
  $("gold").textContent=P.gold.toLocaleString("vi-VN");
  $("xp").textContent=`EXP ${P.xp}/${xpNext()}`; }
function gainExp(n){ if(P.lv>=200){ P.xp=0; return; } P.xp+=n;
  while(P.lv<200&&P.xp>=xpNext()){ P.xp-=xpNext(); P.lv++;
    P.maxHp=100+(P.lv-1)*45; P.maxMp=50+(P.lv-1)*12; P.atk=20+P.lv*7;
    P.hp=P.maxHp; P.mp=P.maxMp; toast(`🎉 Lên cấp ${P.lv}!`); ringFx(P.x,P.z,0xffe27a,3.4); }
  if(P.lv>=200)P.xp=0; saveNow(); refreshHud(); }
function dmgText(x,y,z,txt,cls=""){ const el=document.createElement("div");
  el.className="dmg "+cls; el.textContent=txt; $("labels").appendChild(el);
  G.fx.push({el,x,y,z,life:0.95}); }
function ringFx(x,z,color,r=3){ const e=cyl(root,r,r,0.1,mat(color,0.4,1.4),x,0.12,z,28);
  G.fx.push({ent:e,life:0.45,grow:r}); }
function hurtMob(m,dmg,crit=false){ if(m.dead)return; m.hp-=dmg;
  dmgText(m.x,2.6*m.scale,m.z,(crit?"💥":"")+"-"+dmg,crit?"crit":"");
  if(m.hp<=0){ m.dead=0.001; P.gold+=m.gold; toast(`⚔️ Diệt ${m.name} Lv.${m.lv} · +${m.exp} EXP · +${m.gold} vàng`);
    gainExp(m.exp); saveNow(); refreshHud();
    setTimeout(()=>{ if(!m.boss){ m.hp=m.maxHp; m.dead=0; m.x=m.homeX; m.z=m.homeZ;
      m.ent.isActive=true; m.ent.transform.setScale(m.scale,m.scale,m.scale);
      m.ent.transform.setRotation(0,0,0); m.label.style.display="block"; } },9000); } }
function hurtPlayer(d){ if(P.dead)return; P.hp-=d; dmgText(P.x,3,P.z,"-"+d,"hurt"); refreshHud();
  if(P.hp<=0){ P.dead=0.001; toast("💀 Bạn đã ngã xuống, hồi sinh sau 3 giây..."); } }
const nearest=(r=60)=>{ let best=null,bd=r; for(const m of G.mobs){ if(m.dead)continue;
  const d=dist(P.x,P.z,m.x,m.z); if(d<bd){bd=d;best=m;} } return best; };
function faceTo(x,z){ P.yaw=Math.atan2(x-P.x,z-P.z); }
function doAttack(){ if(P.atkCd>0||P.dead)return; P.atkCd=0.42; P.atkAnim=0.28;
  const m=nearest(4.2); if(m){ faceTo(m.x,m.z);
    const crit=Math.random()<0.18; hurtMob(m,Math.round(P.atk*(0.9+Math.random()*0.3)*(crit?1.8:1)),crit); } }
function doQi(){ if(G.cd.qi>0||P.mp<8||P.dead)return; const m=nearest(26); if(!m){toast("Không có quái trong tầm Kiếm Khí.");return;}
  G.cd.qi=2.2; P.mp-=8; P.atkAnim=0.28; faceTo(m.x,m.z);
  const e=sph(root,0.34,mat(0x7ac2ff,0.3,1.8),P.x,1.5,P.z);
  G.projs.push({ent:e,x:P.x,z:P.z,target:m,life:2.2}); refreshHud(); }
function doAoe(){ if(G.cd.aoe>0||P.mp<14||P.dead)return; G.cd.aoe=5; P.mp-=14; P.atkAnim=0.3;
  ringFx(P.x,P.z,0x3aa0ff,5.2);
  for(const m of G.mobs) if(!m.dead&&dist(P.x,P.z,m.x,m.z)<5.4) hurtMob(m,Math.round(P.atk*1.5));
  refreshHud(); }
function doHeal(){ if(G.cd.heal>0||P.mp<12||P.dead)return; G.cd.heal=8; P.mp-=12;
  P.hp=Math.min(P.maxHp,P.hp+P.maxHp*0.35); ringFx(P.x,P.z,0x4ee08a,2.6);
  dmgText(P.x,3,P.z,"+Hồi máu","heal"); refreshHud(); }

const tmpV=new Vector3(), tmpS=new Vector3();
function project(x,y,z){ tmpV.set(x,y,z); camera.worldToScreenPoint(tmpV,tmpS);
  const c=$("c"); return {x:tmpS.x/(c.width/c.clientWidth), y:tmpS.y/(c.height/c.clientHeight), behind:tmpS.z<0}; }
function placeLabel(el,x,y,z){ const pr=project(x,y,z);
  if(pr.behind||pr.x<-110||pr.x>innerWidth+110||pr.y<-30||pr.y>innerHeight+30){ el.style.display="none"; return; }
  el.style.display="block"; el.style.left=pr.x+"px"; el.style.top=pr.y+"px"; }

function update(dt){ G.time+=dt; G.portalCd=Math.max(0,G.portalCd-dt);
  G.zoom+=(G.zoomTarget-G.zoom)*Math.min(1,dt*6);
  if(G.auto&&!P.dead){ const m=nearest(70);
    if(m){ if(dist(P.x,P.z,m.x,m.z)>2.6)G.dest={x:m.x,z:m.z};
      else{ G.dest=null; faceTo(m.x,m.z); doAttack(); if(G.cd.qi<=0)doQi(); } } }
  let ix=0,iy=0,moving=false,mx=0,mz=0;
  if(G.keys.w||G.keys.arrowup)iy-=1; if(G.keys.s||G.keys.arrowdown)iy+=1;
  if(G.keys.a||G.keys.arrowleft)ix-=1; if(G.keys.d||G.keys.arrowright)ix+=1;
  if(G.joy.active){ ix=G.joy.x; iy=G.joy.y; }
  if(ix||iy){ G.dest=null; const l=Math.hypot(ix,iy); ix/=l; iy/=l;
    mx=(ix+iy)*Math.SQRT1_2; mz=(-ix+iy)*Math.SQRT1_2; moving=true; }
  else if(G.dest){ const dx=G.dest.x-P.x,dz=G.dest.z-P.z,d=Math.hypot(dx,dz);
    if(d<0.4)G.dest=null; else{ mx=dx/d; mz=dz/d; moving=true; } }
  if(P.dead){ P.dead+=dt; moving=false;
    playerEnt.transform.setRotation(0,P.yaw*57.3,90);
    if(P.dead>3){ P.dead=0; P.hp=P.maxHp; P.mp=P.maxMp; P.x=0; P.z=26;
      playerEnt.transform.setRotation(0,0,0); toast("Đã hồi sinh ở cổng vùng."); refreshHud(); } }
  if(moving&&!P.dead){ P.x=clamp(P.x+mx*P.speed*dt,-WORLD,WORLD);
    P.z=clamp(P.z+mz*P.speed*dt,-WORLD,WORLD); P.yaw=Math.atan2(mx,mz); }
  P.atkCd=Math.max(0,P.atkCd-dt); P.atkAnim=Math.max(0,P.atkAnim-dt);
  for(const k in G.cd){ G.cd[k]=Math.max(0,G.cd[k]-dt);
    const el=$("cd-"+k); if(el){ el.style.display=G.cd[k]>0?"flex":"none";
      el.textContent=G.cd[k]>0?Math.ceil(G.cd[k]):""; } }
  P.mp=Math.min(P.maxMp,P.mp+dt*(2+P.lv*0.05)); P.hp=Math.min(P.maxHp,P.hp+dt*P.maxHp*0.004);
  const sw=Math.sin(G.time*11)*(moving?0.75:0.05);
  rig.legL.transform.setRotation(sw*57,0,0); rig.legR.transform.setRotation(-sw*57,0,0);
  rig.armL.transform.setRotation(-sw*46,0,6);
  if(P.atkAnim>0){ const t=1-P.atkAnim/0.28;
    rig.armR.transform.setRotation(-150+Math.sin(t*Math.PI)*170,0,-24); }
  else rig.armR.transform.setRotation(sw*46,0,-6);
  playerEnt.transform.setPosition(P.x,moving?Math.abs(Math.sin(G.time*11))*0.12:0,P.z);
  if(!P.dead)playerEnt.transform.setRotation(0,P.yaw*57.3,0);
  G.camX+=(P.x-G.camX)*Math.min(1,dt*4.5); G.camZ+=(P.z-G.camZ)*Math.min(1,dt*4.5);
  const cd=G.zoom, cp=Math.PI/4, yaw=Math.PI/4;
  camEntity.transform.setPosition(G.camX+Math.sin(yaw)*Math.cos(cp)*cd,Math.sin(cp)*cd,
    G.camZ+Math.cos(yaw)*Math.cos(cp)*cd);
  tmpV.set(G.camX,0.8,G.camZ); camEntity.transform.lookAt(tmpV);
  placeLabel($("plabel"),P.x,3.1,P.z);
  for(const pt of portals) placeLabel(pt.label,pt.x,5.6,pt.z);
  // Cổng dịch chuyển: bước vào là chuyển trang
  if(G.portalCd<=0&&!P.dead){ for(const pt of portals){
    if(dist(P.x,P.z,pt.x,pt.z)<2.2){ location.href=pt.href; return; } } }
  for(const m of G.mobs){
    if(m.dead){ m.dead+=dt; const s=Math.max(0.01,1-m.dead*1.4);
      m.ent.transform.setScale(m.scale*s,m.scale*s,m.scale*s);
      m.ent.transform.setRotation(0,m.yaw*57.3,Math.min(90,m.dead*200));
      if(m.dead>0.7){ m.ent.isActive=false; m.label.style.display="none"; } continue; }
    const d=dist(P.x,P.z,m.x,m.z); let mm=false;
    if(d<15&&!P.dead){ if(d>(m.boss?3.4:2.1)){ const dx=(P.x-m.x)/d,dz=(P.z-m.z)/d;
        m.x+=dx*m.speed*dt; m.z+=dz*m.speed*dt; m.yaw=Math.atan2(dx,dz); mm=true; }
      else{ m.yaw=Math.atan2(P.x-m.x,P.z-m.z); m.atkCd-=dt;
        if(m.atkCd<=0){ m.atkCd=1.15; hurtPlayer(m.dmg); } }
      if(m.boss){ m.aoeCd-=dt; if(m.aoeCd<=0&&d<9){ m.aoeCd=5;
        ringFx(m.x,m.z,0xff3a3a,7); toast(`🔥 ${m.name} tung AOE!`);
        if(dist(P.x,P.z,m.x,m.z)<7)hurtPlayer(Math.round(m.dmg*1.6)); } }
    } else { const hd=dist(m.x,m.z,m.homeX,m.homeZ);
      if(hd>0.7){ m.x+=(m.homeX-m.x)/hd*m.speed*0.45*dt; m.z+=(m.homeZ-m.z)/hd*m.speed*0.45*dt;
        m.yaw=Math.atan2(m.homeX-m.x,m.homeZ-m.z); mm=true; } }
    m.anim+=dt*(mm?9:2.2); const s2=Math.sin(m.anim)*(mm?0.65:0.12);
    m.rig.legL.transform.setRotation(s2*57,0,0); m.rig.legR.transform.setRotation(-s2*57,0,0);
    m.rig.armL.transform.setRotation(-s2*46,0,6); m.rig.armR.transform.setRotation(s2*46,0,-6);
    m.ent.transform.setPosition(m.x,0,m.z); m.ent.transform.setRotation(0,m.yaw*57.3,0);
    m.hpFill.style.width=clamp(m.hp/m.maxHp*100,0,100)+"%";
    placeLabel(m.label,m.x,2.75*m.scale,m.z);
  }
  for(let i=G.projs.length-1;i>=0;i--){ const pr=G.projs[i]; pr.life-=dt;
    if(pr.target.dead||pr.life<=0){ pr.ent.destroy(); G.projs.splice(i,1); continue; }
    const dx=pr.target.x-pr.x,dz=pr.target.z-pr.z,d=Math.hypot(dx,dz);
    if(d<0.9){ hurtMob(pr.target,Math.round(P.atk*1.35)); pr.ent.destroy(); G.projs.splice(i,1); continue; }
    pr.x+=dx/d*26*dt; pr.z+=dz/d*26*dt; pr.ent.transform.setPosition(pr.x,1.5,pr.z); }
  for(let i=G.fx.length-1;i>=0;i--){ const f=G.fx[i]; f.life-=dt;
    if(f.el){ f.y+=dt*1.6; placeLabel(f.el,f.x,f.y,f.z); }
    if(f.ent&&f.grow){ const s=1+(0.45-f.life)*1.6; f.ent.transform.setScale(s,1,s); }
    if(f.life<=0){ if(f.el)f.el.remove(); if(f.ent)f.ent.destroy(); G.fx.splice(i,1); } }
  if((G.time*2|0)!==((G.time-dt)*2|0))refreshHud();
}

class Tick extends Script{ onUpdate(dt){ update(Math.min(dt,0.05)); } }

async function boot(){
  engine=await WebGLEngine.create({canvas:$("c")});
  engine.canvas.resizeByClientSize();
  scene=engine.sceneManager.activeScene;
  scene.background.mode=BackgroundMode.SolidColor;
  const bg=hexColor(Z.theme==="demon"?0x241a30:Z.theme==="lava"||Z.theme==="fire"?0x3a2018:0x9fc8e8);
  scene.background.solidColor=bg;
  scene.ambientLight.diffuseSolidColor=new Color(0.75,0.78,0.82,1);
  scene.ambientLight.diffuseIntensity=1.15; scene.ambientLight.specularIntensity=0.5;
  root=scene.createRootEntity("Root");
  const sun=scene.createRootEntity("Sun"); const dl=sun.addComponent(DirectLight);
  dl.intensity=1.5; sun.transform.setRotation(-52,-38,0);
  camEntity=scene.createRootEntity("Cam"); camera=camEntity.addComponent(Camera);
  camera.fieldOfView=45; camera.nearClipPlane=0.1; camera.farClipPlane=340;
  mesh(root,PrimitiveMesh.createPlane(engine,200,200),texMat(await groundTexture()),0,0,0);
  for(let i=0;i<46;i++){ const x=(rnd()-0.5)*82,z=(rnd()-0.5)*82;
    if(Math.abs(x)<5&&z>16)continue; prop(x,z); }
  // Hàng rào gỗ quanh vùng + cổng
  for(let i=-4;i<=4;i++){ if(i!==0){ box(root,4.6,0.9,0.24,mat(0x4a3420),i*9.4,0.55,40);
    box(root,4.6,0.9,0.24,mat(0x4a3420),i*9.4,0.55,-40); } }
  portals=[
    {...portal(0,38,"🏯 Về Phố Trường An",0x3aa0ff), href:"../index.html"},
    ...(ZI>0?[{...portal(-38,30,`⬅ Vùng ${ZI} · Lv${LV_MIN-10}-${LV_MIN-1}`,0x4ee08a),
      href:`zone-${String(ZI).padStart(2,"0")}.html`}]:[]),
    ...(ZI<19?[{...portal(38,30,`Vùng ${ZI+2} · Lv${LV_MAX+1}-${LV_MAX+10} ➡`,0xffa83a),
      href:`zone-${String(ZI+2).padStart(2,"0")}.html`}]:[]),
  ];
  const pc=buildCharacter(0x2c5a9c,1,true); playerEnt=pc.g; rig=pc;
  playerEnt.transform.setPosition(P.x,0,P.z);
  spawnMobs();
  root.addComponent(Tick);
  engine.run();
  $("loading").style.display="none";
  toast(`🗺️ ${Z.n} · Quái Lv${LV_MIN}-${LV_MAX} · Boss ${Z.boss} Lv${BOSS_LV} ở cuối map`);
  refreshHud();
}

// Điều khiển
addEventListener("keydown",e=>{ G.keys[e.key.toLowerCase()]=true;
  if(e.key===" "){ e.preventDefault(); doAttack(); }
  if(e.key==="1")doQi(); if(e.key==="2")doAoe(); if(e.key==="3")doHeal(); });
addEventListener("keyup",e=>G.keys[e.key.toLowerCase()]=false);
$("c").addEventListener("wheel",e=>{ e.preventDefault();
  G.zoomTarget=clamp(G.zoomTarget+Math.sign(e.deltaY)*4.5,14,84); },{passive:false});
$("zoomin").onclick=()=>G.zoomTarget=clamp(G.zoomTarget-6,14,84);
$("zoomout").onclick=()=>G.zoomTarget=clamp(G.zoomTarget+6,14,84);
$("c").addEventListener("pointerdown",e=>{ if(e.pointerType!=="mouse")return;
  const dx=(e.clientX-innerWidth/2)/innerWidth, dy=(e.clientY-innerHeight/2)/innerHeight;
  const r=G.zoom*0.72;
  G.dest={x:clamp(P.x+(dx+dy)*r,-WORLD,WORLD), z:clamp(P.z+(-dx+dy)*r,-WORLD,WORLD)}; });
const joy=$("joy"), stick=$("joystick"); let joyId=null, pinchD=0; const touches=new Map();
addEventListener("pointerdown",e=>{ touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(e.target.closest("#joy")){ joyId=e.pointerId; joyMove(e); } });
addEventListener("pointermove",e=>{ if(touches.has(e.pointerId))touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(e.pointerId===joyId)joyMove(e);
  if(touches.size===2){ const [a,b]=[...touches.values()];
    const d=Math.hypot(a.x-b.x,a.y-b.y);
    if(pinchD>0)G.zoomTarget=clamp(G.zoomTarget-(d-pinchD)*0.12,14,84); pinchD=d; } });
const endP=e=>{ touches.delete(e.pointerId); if(touches.size<2)pinchD=0;
  if(e.pointerId===joyId){ joyId=null; G.joy.active=false; G.joy.x=G.joy.y=0;
    stick.style.left="34px"; stick.style.top="34px"; } };
addEventListener("pointerup",endP); addEventListener("pointercancel",endP);
function joyMove(e){ const r=joy.getBoundingClientRect();
  let dx=e.clientX-(r.left+r.width/2), dy=e.clientY-(r.top+r.height/2);
  const d=Math.hypot(dx,dy), max=r.width/2-8;
  if(d>max){ dx*=max/d; dy*=max/d; }
  stick.style.left=(34+dx)+"px"; stick.style.top=(34+dy)+"px";
  G.joy.x=dx/max; G.joy.y=dy/max; G.joy.active=Math.hypot(G.joy.x,G.joy.y)>0.18; }
if(matchMedia("(pointer:coarse)").matches)joy.style.display="block";
$("sk-atk").onclick=doAttack; $("sk-qi").onclick=doQi;
$("sk-aoe").onclick=doAoe; $("sk-heal").onclick=doHeal;
$("btn-auto").onclick=()=>{ G.auto=!G.auto; $("btn-auto").classList.toggle("on",G.auto);
  toast(G.auto?"🤖 Auto: tự đánh quái gần nhất":"Đã tắt Auto."); };
document.title=`${Z.n} Lv${LV_MIN}-${LV_MAX} — Phố Trường An`;
$("zonetitle").innerHTML=`${Z.n}<small>Quái Lv${LV_MIN}-${LV_MAX} · Boss Lv${BOSS_LV}</small>`;
const prev=$("btn-prev"), next=$("btn-next");
if(ZI>0)prev.href=`zone-${String(ZI).padStart(2,"0")}.html`; else prev.style.display="none";
if(ZI<19)next.href=`zone-${String(ZI+2).padStart(2,"0")}.html`; else next.style.display="none";
boot().catch(err=>{ $("loading").innerHTML="Lỗi tải game: "+err.message; console.error(err); });
