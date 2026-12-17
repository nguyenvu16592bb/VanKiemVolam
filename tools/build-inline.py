#!/usr/bin/env python3
# Đóng gói mỗi trang thành tự chứa (mở file:// là chơi) mà GIỮ cấu trúc nhiều trang:
# index.html, maps.html, maps/zone-01..20.html — mỗi trang nhúng inline Galacean
# engine (__MODS trích từ galacean-isometric-arpg-1file.html, blob importmap),
# không còn ES module file ngoài (file:// bị CORS chặn origin null).
# Chạy lại được: nếu trang đã inline, builder trích __GAME ra rồi đóng gói lại.
import base64, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

def rep(s, old, new, marker=None):
    if marker and marker in s:
        return s
    if new and new in s:  # đã patch ở lần chạy trước
        return s
    assert old in s, "PATCH NOT FOUND: " + old[:120]
    return s.replace(old, new, 1)

def extract_mods():
    s = (ROOT / "galacean-isometric-arpg-1file.html").read_text(encoding="utf-8")
    i = s.index("const __MODS=") + len("const __MODS=")
    j = s.index(";\nconst __GAME=", i)
    mods = s[i:j]
    assert "</script" not in mods
    return mods

LOADER = r"""<script>
/*__INLINE_LOADER__*/
window.__showLoadError=function(msg){
  var e=document.getElementById("loaderror"),st=document.getElementById("loadstep");
  if(st)st.textContent="⚠️ Không vào được game";
  if(e){e.style.display="block";e.innerHTML="<b>⚠️ Không vào được game</b><br>"+msg+
    "<br><b>Cách khắc phục:</b> mở file bằng <b>Chrome</b> (không mở trong panel xem file của app chat),"+
    " hoặc tải file <b>galacean-isometric-arpg.zip</b>, giải nén rồi mở <b>index.html</b> bằng Chrome."+
    "<br>Nếu vẫn lỗi: bật tăng tốc phần cứng/WebGL trong Chrome, đóng bớt tab, rồi bấm Tải lại."+
    '<br><button onclick="location.reload()" style="margin-top:10px;padding:9px 26px;font-weight:900;border-radius:9px;border:2px solid #ffd76a;background:#5a3400;color:#ffe9b0">🔄 Tải lại trang</button>';}
};
(function(){
  var fill=document.getElementById("loadfill"),stepEl=document.getElementById("loadstep");
  var prog=function(p,t){if(fill)fill.style.width=p+"%";if(stepEl)stepEl.textContent=t+" — "+p+"%";};
  var cancel=document.getElementById("loadcancel");
  if(cancel)cancel.onclick=function(){location.reload();};
  try{
    var c=document.createElement("canvas");
    if(!(c.getContext("webgl2")||c.getContext("webgl")))
      throw new Error("Trình duyệt/thiết bị không hỗ trợ WebGL nên Galacean Engine không chạy được.");
  }catch(err){window.__showLoadError(err.message);return;}
  prog(5,"Đang nạp Galacean Engine 1.6.14 (nhúng sẵn trong file)");
  const __MODS=__MODS_JSON__;
  const __GAME=__GAME_JSON__;
  (async()=>{
    try{
      await new Promise(r=>setTimeout(r,30));
      const order=["@galacean/engine-math","@galacean/engine-core","@galacean/engine-rhi-webgl","@galacean/engine-loader","@galacean/engine","@galacean/editor-decorators"];
      const urls={};
      for(const k of order){let code=__MODS[k];
        for(const dep in urls){code=code.split("'"+dep+"'").join("'"+urls[dep]+"'").split('"'+dep+'"').join('"'+urls[dep]+'"');}
        urls[k]=URL.createObjectURL(new Blob([code],{type:"text/javascript"}));}
      prog(22,"Đã nạp engine, đang khởi động game");
      const im=document.createElement("script");im.type="importmap";
      im.textContent=JSON.stringify({imports:urls});document.head.appendChild(im);
      const gameUrl=URL.createObjectURL(new Blob([__GAME],{type:"text/javascript"}));
      await import(gameUrl);
    }catch(err){console.error(err);
      window.__showLoadError("Lỗi nạp engine/game: "+(err&&err.message||err));}
  })();
  setTimeout(function(){
    var l=document.getElementById("loading");
    if(l&&l.style.display!=="none"&&!window.__gameReady)
      window.__showLoadError("Nạp quá lâu (hơn 45 giây) — máy/trình duyệt có thể không chạy nổi WebGL, hoặc file bị cắt cụt khi tải. Hãy tải lại file zip và mở bằng Chrome.");
  },45000);
})();
</script></body></html>
"""

def inline_page(shell, game, mods):
    game_json = json.dumps(game, ensure_ascii=False).replace("</script", "<\\/script")
    loader = LOADER.replace("__MODS_JSON__", mods).replace("__GAME_JSON__", game_json)
    return shell + loader

def split_page(html, module_marker):
    """Trả (shell, game) từ trang gốc (module ngoài) hoặc trang đã inline."""
    if "/*__INLINE_LOADER__*/" in html:
        shell = html[:html.index("<script>\n/*__INLINE_LOADER__*/")]
        i = html.index("const __GAME=") + len("const __GAME=")
        # JSON string kết thúc tại ';\n  (async' — dùng raw_decode cho chắc
        game, _ = json.JSONDecoder().raw_decode(html[i:])
        return shell, game
    i = html.index(module_marker)
    shell = html[:i]
    rest = html[i + len(module_marker):]
    game = rest[:rest.rindex("</script>")]
    return shell, game

COMMON_CSS = r"""
#bossbar{position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:25;width:min(560px,92vw);display:none;pointer-events:none}
#bossname{text-align:center;font-weight:900;font-size:clamp(15px,2.6vw,21px);color:#ffdf8a;text-shadow:0 2px 4px #000,0 0 10px rgba(255,60,40,.8)}
#bosshpwrap{height:20px;margin-top:3px;background:rgba(20,4,4,.88);border:2.5px solid #e8c15a;border-radius:6px;overflow:hidden;position:relative;box-shadow:0 3px 10px rgba(0,0,0,.6)}
#bosshpfill{display:block;height:100%;width:100%;background:linear-gradient(#ffb3a0,#e81e1e 55%,#8f0f0f);transition:width .18s}
#bosshptext{position:absolute;inset:0;text-align:center;font-size:12.5px;font-weight:900;color:#fff;text-shadow:0 1px 2px #000;line-height:17px}
#levelup{position:fixed;top:30%;left:50%;transform:translate(-50%,-50%);z-index:35;pointer-events:none;text-align:center;
 font-size:clamp(36px,8vw,68px);font-weight:900;color:#ffe27a;letter-spacing:2px;opacity:0;
 text-shadow:0 3px 0 #a86a00,0 6px 18px rgba(0,0,0,.75),0 0 34px rgba(255,200,40,.9)}
#levelup small{display:block;font-size:clamp(16px,3.4vw,26px);color:#fff;letter-spacing:1px}
#levelup.show{animation:levelupfx 2.3s ease-out forwards}
@keyframes levelupfx{0%{opacity:0;transform:translate(-50%,-30%) scale(.6)}18%{opacity:1;transform:translate(-50%,-50%) scale(1.12)}
 32%{transform:translate(-50%,-50%) scale(1)}78%{opacity:1}100%{opacity:0;transform:translate(-50%,-78%) scale(1.02)}}
#loaderror{display:none;max-width:min(92vw,540px);background:rgba(90,16,16,.94);border:2px solid #ff8a6a;
 border-radius:12px;padding:14px 16px;line-height:1.65;font-size:14.5px;color:#ffe9e0;text-align:left}
.nlabel.fake{color:#aee2ff}
.nlabel .bubble{display:none;background:rgba(255,255,255,.94);color:#24303c;border-radius:10px;padding:3px 9px;
 font-size:12.5px;font-weight:800;margin:0 auto 4px;max-width:190px;white-space:normal;box-shadow:0 2px 7px rgba(0,0,0,.45)}
"""

BOSS_HTML = ('<div id="bossbar"><div id="bossname">👑 Boss</div>'
             '<div id="bosshpwrap"><i id="bosshpfill"></i><span id="bosshptext"></span></div></div>\n'
             '<div id="levelup">LEVEL UP!<small id="levelup-lv"></small></div>\n')

# Điều hướng thẳng giữa các trang riêng (KHÔNG gộp, KHÔNG hộp thoại trung gian):
# bấm button/link/cổng là đi ngay tới trang đích.
NAV_SNIPPET = r"""
<script>
/*__NAV_DIRECT__*/
window.__navGo=function(rawUrl){
  location.href=new URL(rawUrl,location.href).href;
};
</script>
"""

def add_nav(shell):
    # Bỏ hộp thoại hướng dẫn cũ và snippet điều hướng thẳng cũ khi chạy lại builder.
    shell = re.sub(r"\n<style>\n#navhelp\{.*?\n</script>\n", "", shell, flags=re.S)
    shell = re.sub(r"\n<script>\n/\*__NAV_DIRECT__\*/.*?\n</script>\n", "", shell, flags=re.S)
    return shell.rstrip("\n") + NAV_SNIPPET


def faction_js(save_var):
    ng = (ROOT / "newgame.html").read_text(encoding="utf-8")
    i = ng.index("const FACTIONS=[")
    j = ng.index("];", i) + 2
    arr = ng[i:j]
    return ("/*__FACTION_CHAR__*/\n" + arr + "\n"
      "const CHAR=(()=>{const f=FACTIONS.find(x=>x.id===" + save_var + ".faction)||FACTIONS[0];"
      "return {name:" + save_var + ".name||\"Nguyễn Vũ\",gender:" + save_var + ".gender||\"male\",faction:f};})();\n")

# ================= INDEX (Phố Trường An) =================
def patch_index_shell(shell):
    shell = re.sub(r'<script type="importmap">.*?</script>\n', '', shell, flags=re.S)
    if "#bossbar{" not in shell:
        shell = rep(shell, "</style>", COMMON_CSS +
            "#bossbar{top:76px}\n@media(max-width:640px){#bossbar{top:138px}}\n</style>")
    elif "#bossbar{top:76px}" not in shell:
        shell = shell.replace("</style>", "#bossbar{top:76px}\n</style>", 1)
    shell = rep(shell, '<div id="fps">FPS --</div>',
                '<div id="fps">FPS --</div>\n' + BOSS_HTML, marker='id="bossbar"')
    shell = rep(shell, '<button id="loadcancel" class="panel">Hủy nạp</button></div>',
                '<button id="loadcancel" class="panel">Hủy nạp</button><div id="loaderror"></div></div>',
                marker='id="loaderror"')
    # Bỏ hẳn bảng chat (khung tin + ô nhập + nút Gửi) theo yêu cầu user.
    shell = re.sub(r'<div id="chat">.*?</div></div>\n', '', shell, flags=re.S)
    # Sắp xếp lại cụm nút phải không chồng lấn: skillcluster trên menu dưới,
    # cụm combo (grid 4 cột trong COMBAT_JS) nằm trên skillcluster, joystick
    # hạ xuống góc trái dưới vì không còn bảng chat.
    if '#chat{display:none!important}' not in shell:
        shell = shell.replace('</style>',
            '#chat{display:none!important}\n'
            '#joy{bottom:calc(24px + env(safe-area-inset-bottom))}\n'
            '@media(max-width:640px){'
            '#skillcluster{bottom:calc(76px + env(safe-area-inset-bottom))}'
            '#joy{bottom:calc(76px + env(safe-area-inset-bottom))}'
            '#toast{bottom:calc(300px + env(safe-area-inset-bottom))}}\n</style>', 1)
    if '#sk-heal{right:92px}' not in shell:
        shell = shell.replace('</style>',
            '#skillcluster{bottom:calc(94px + env(safe-area-inset-bottom))}'
            '#sk-heal{right:92px}\n'
            '@media(max-width:640px){#sk-heal{right:74px}}\n</style>', 1)
    # Mobile: hàng icon trên bị ẩn để gọn HUD, nhưng nút Bản Đồ Vùng phải luôn
    # hiện để bấm vào thẳng maps.html.
    shell = rep(shell, '<button class="ticon" id="btn-map">',
        '<button class="ticon" id="btn-newgame"><span class="ic" '
        'style="background:radial-gradient(circle at 50% 35%,#ffd8f2,#8a2a9c)">✨</span>'
        '<small>New Game</small></button>\n<button class="ticon" id="btn-map">',
        marker='id="btn-newgame"')
    shell = rep(shell, '<div class="name"><b>Lv. <span id="lv">1</span></b> Nguyễn Vũ</div>',
        '<div class="name"><b>Lv. <span id="lv">1</span></b> <span id="charname">Nguyễn Vũ</span>'
        ' <small id="charfaction"></small></div>', marker='id="charname"')
    shell = shell.replace('@media(max-width:900px){#topicons #btn-newgame{display:block}}',
        '@media(max-width:900px){#topicons #btn-newgame{display:block}'
        '#topicons{gap:4px}.ticon{width:42px}.ticon .ic{width:36px;height:36px;font-size:18px}'
        '.ticon small{font-size:9px}}')
    if '#topicons #btn-newgame{display:block}' not in shell:
        shell = shell.replace('</style>',
            '@media(max-width:900px){#topicons #btn-newgame{display:block}'
            '#topicons{gap:4px}.ticon{width:42px}.ticon .ic{width:36px;height:36px;font-size:18px}'
            '.ticon small{font-size:9px}}\n</style>', 1)
    if '#topicons #btn-zones{display:block}' not in shell:
        shell = shell.replace('</style>',
            '@media(max-width:900px){#topicons{display:flex}'
            '#topicons .ticon{display:none}'
            '#topicons #btn-zones{display:block}}\n</style>', 1)
    return add_nav(shell)

# ===== Gameplay Hồi Ức Thiên Tuyệt: combo combat dùng chung map chính + zone =====
COMBAT_JS = r"""
/*__COMBAT_MODULE__*/
const CB={combo:0,comboT:0,best:0,rage:0,chainStep:0,chainT:0,dodgeCd:0,dashCd:0,jumpCd:0,
 invuln:0,hitStop:0,locked:null,telegraphs:[],kills:0,questStage:0,partyT:2.5,jumpT:0,speedT:0,
 equip:{sword:0,armor:0,boots:0},ad:{},
 rank(){return this.combo>=100?"SS":this.combo>=50?"S":this.combo>=25?"A":this.combo>=10?"B":"C";},
 init(ad,save,opts){ this.ad=ad||{}; this.hideBtns=!!(opts&&opts.hideButtons);
   if(save){ this.best=save.bestCombo||0; this.kills=save.kills||0;
     this.questStage=save.questStage||0;
     if(save.equip)this.equip={sword:save.equip.sword||0,armor:save.equip.armor||0,boots:save.equip.boots||0}; }
   if(document.getElementById("cb-ui"))return;
   const st=document.createElement("style"); st.textContent=
   "#cb-combo{position:fixed;left:50%;transform:translateX(-50%);top:138px;z-index:40;text-align:center;pointer-events:none;"+
   "font-family:system-ui,sans-serif;color:#fff;text-shadow:0 2px 6px #000,0 0 14px rgba(255,150,0,.8);display:none}"+
   "#cb-combo .n{font-size:44px;font-weight:900;color:#ffe27a;line-height:1}"+
   "#cb-combo .r{font-size:20px;font-weight:900;color:#ff9a3a}"+
   "#cb-combo .bar{width:110px;height:7px;background:rgba(0,0,0,.55);border:1.5px solid #ffd76a;border-radius:4px;margin:4px auto;overflow:hidden}"+
   "#cb-combo .bar i{display:block;height:100%;background:linear-gradient(90deg,#ff8a1e,#ffe27a)}"+
   "#cb-btns{position:fixed;right:10px;bottom:calc(340px + env(safe-area-inset-bottom));z-index:40;display:grid;grid-template-columns:repeat(4,54px);gap:7px;"+
   "font-family:system-ui,sans-serif}"+
   "#cb-btns button{width:54px;height:50px;border-radius:50%;border:2.5px solid #ffd76a;cursor:pointer;"+
   "background:radial-gradient(circle at 35% 30%,#5a3a8a,#241438);color:#fff;font-weight:900;font-size:10.5px;"+
   "box-shadow:0 3px 10px rgba(0,0,0,.55);padding:2px;line-height:1.15}"+
   "#cb-btns button:active{transform:scale(.93)}"+
   "#cb-ult{background:radial-gradient(circle at 35% 30%,#ffcf5a,#a83a00)!important}"+
   "#cb-ult.off{filter:grayscale(.85) brightness(.6)}"+
   "#cb-ult.ready{animation:cbpulse .7s infinite alternate}"+
   "@keyframes cbpulse{from{box-shadow:0 0 6px #ffb03a}to{box-shadow:0 0 24px #ffd76a}}"+
   "#cb-rage{position:fixed;right:10px;bottom:calc(453px + env(safe-area-inset-bottom));z-index:40;width:237px;height:9px;"+
   "background:rgba(0,0,0,.6);border:1.5px solid #ffb03a;border-radius:4px;overflow:hidden}"+
   "#cb-rage i{display:block;height:100%;width:0;background:linear-gradient(90deg,#ff5a1e,#ffe27a)}"+
   "#cb-lock{position:fixed;left:50%;top:64px;transform:translateX(-50%);z-index:40;display:none;"+
   "background:rgba(20,8,8,.85);border:2px solid #ff6a5a;border-radius:10px;color:#ffd9d0;"+
   "padding:5px 14px;font-weight:900;font-family:system-ui,sans-serif;font-size:14px}"+
   "#cb-modal{position:fixed;inset:0;z-index:60;display:none;align-items:center;justify-content:center;"+
   "background:rgba(4,10,16,.7);padding:14px;font-family:system-ui,sans-serif}"+
   "#cb-modal .box{max-width:480px;width:100%;max-height:88vh;overflow:auto;background:linear-gradient(180deg,#24344a,#141f2a);"+
   "border:2.5px solid #d8b45a;border-radius:16px;padding:18px;color:#fff;line-height:1.65}"+
   "#cb-modal h2{color:#ffe27a;margin:0 0 10px;font-size:21px}"+
   "#cb-modal button{background:linear-gradient(#ffe27a,#c8860a);color:#4a2c00;border:0;border-radius:9px;"+
   "padding:8px 14px;font-weight:900;cursor:pointer;margin:4px 4px 0 0}"+
   "#cb-modal table{width:100%;border-collapse:collapse}"+
   "#cb-modal td,#cb-modal th{padding:5px 6px;border-bottom:1px solid rgba(255,215,106,.25);text-align:left}"+
   "#cb-combo .chain{font-size:13px;font-weight:900;color:#d8b8ff}"+
   "#cb-combo.pop .n{animation:cbpop .18s ease-out}"+
   "@keyframes cbpop{0%{transform:scale(1.45)}100%{transform:scale(1)}}"+
   "@media(max-width:640px){#cb-btns{right:6px;bottom:calc(295px + env(safe-area-inset-bottom));"+
   "grid-template-columns:repeat(4,48px)}#cb-btns button{width:48px;height:46px;font-size:9.5px}"+
   "#cb-rage{right:6px;bottom:calc(400px + env(safe-area-inset-bottom));width:213px}"+
   "#cb-combo{top:210px}#cb-combo .n{font-size:34px}#cb-combo .r{font-size:16px}}";
   document.head.appendChild(st);
   const ui=document.createElement("div"); ui.id="cb-ui";
   ui.innerHTML='<div id="cb-combo"><div class="n">0</div><div class="r">COMBO</div>'+
     '<div class="bar"><i></i></div></div>'+
     '<div class="chain"></div></div>'+
     '<div id="cb-lock"></div>'+(this.hideBtns?'':'<div id="cb-rage"><i></i></div>'+
     '<div id="cb-btns">'+
     '<button id="cb-ult" class="off" title="Tuyệt chiêu (G) — đầy nộ mới dùng">⚡<br>Tuyệt chiêu<br><span id="cb-rage-n">0%</span></button>'+
     '<button id="cb-dash" title="Lướt chém (F)">🗡️<br>Lướt chém</button>'+
     '<button id="cb-dodge" title="Né/lướt (Shift)">💨<br>Né</button>'+
     '<button id="cb-jump" title="Khinh công (Space)">🪽<br>Khinh công</button>'+
     '<button id="cb-lockbtn" title="Khóa mục tiêu (T)">🎯<br>Khóa MT</button>'+
     '<button id="cb-equip" title="Trang bị">🎒<br>Trang bị</button>'+
     '<button id="cb-rank" title="Xếp hạng lực chiến">🏆<br>Xếp hạng</button>'+
     '<button id="cb-quest" title="Nhiệm vụ chuỗi">📜<br>Nhiệm vụ</button></div>')+
     '<div id="cb-modal"><div class="box"><h2 id="cb-modal-t"></h2><div id="cb-modal-b"></div>'+
     '<button id="cb-modal-x">✖ Đóng</button></div></div>';
   document.body.appendChild(ui);
   const on=(id,fn)=>{const el=document.getElementById(id);if(el)el.onclick=fn;};
   on("cb-ult",()=>this.doUlt()); on("cb-dodge",()=>this.doDodge());
   on("cb-dash",()=>this.doDash()); on("cb-jump",()=>this.doJump());
   on("cb-lockbtn",()=>this.toggleLock());
   on("cb-equip",()=>this.openPanel("equip")); on("cb-rank",()=>this.openPanel("rank"));
   on("cb-quest",()=>this.openPanel("quest"));
   on("cb-modal-x",()=>{document.getElementById("cb-modal").style.display="none";});
   document.addEventListener("keydown",e=>{
     const t=(e.target&&e.target.tagName)||"";
     if(t==="INPUT"||t==="TEXTAREA")return;
     if(e.key==="Shift")this.doDodge();
     else if(e.key==="f"||e.key==="F")this.doDash();
     else if(e.key==="g"||e.key==="G")this.doUlt();
     else if(e.key==="t"||e.key==="T")this.toggleLock();
     else if(e.key===" "){e.preventDefault();this.doJump();}
   });
   this.refresh();
 },
 saveExtra(){ return {bestCombo:this.best,kills:this.kills,questStage:this.questStage,equip:this.equip}; },
 refresh(){ const c=document.getElementById("cb-combo"); if(!c)return;
   c.style.display=this.combo>=2?"block":"none";
   c.querySelector(".n").textContent=this.combo;
   c.querySelector(".r").textContent="COMBO · Hạng "+this.rank();
   c.querySelector(".bar i").style.width=Math.max(0,this.comboT/3.5*100)+"%";
   const chEl=c.querySelector(".chain");
   if(chEl)chEl.textContent="Chuỗi đòn "+(this.chainStep+1)+"/4"+
     (this.chainStep===3?" · Phá Kiếm!":"")+" · Kỷ lục x"+this.best;
   const rf=document.querySelector("#cb-rage i"); if(rf)rf.style.width=this.rage+"%";
   const rn=document.getElementById("cb-rage-n"); if(rn)rn.textContent=Math.floor(this.rage)+"%";
   const ult=document.getElementById("cb-ult");
   if(ult){ ult.classList.toggle("off",this.rage<100); ult.classList.toggle("ready",this.rage>=100); }
   const dg=document.getElementById("cb-dodge");
   if(dg)dg.innerHTML=this.dodgeCd>0?"💨<br>Né "+this.dodgeCd.toFixed(1):"💨<br>Né";
   const jp=document.getElementById("cb-jump");
   if(jp)jp.innerHTML=this.jumpCd>0?"🪽<br>Khinh "+this.jumpCd.toFixed(1):"🪽<br>Khinh công";
   const ds=document.getElementById("cb-dash");
   if(ds)ds.innerHTML=this.dashCd>0?"🗡️<br>Lướt "+this.dashCd.toFixed(1):"🗡️<br>Lướt chém";
   const lk=document.getElementById("cb-lock");
   if(lk){ if(this.locked&&!this.locked.dead){ lk.style.display="block";
       lk.textContent="🎯 Khóa mục tiêu: "+(this.locked.name||(this.locked.t&&this.locked.t.name)||"Quái")+
         (this.locked.lv?" Lv."+this.locked.lv:""); }
     else{ lk.style.display="none"; this.locked=null; } }
 },
 hit(crit,party){ if(this.suppress)return; this.combo++;
   if(!party)this.comboT=Math.max(this.comboT,3.5); // đòn tổ đội cộng combo nhưng không kéo dài vô hạn
   if(!this.ulting)this.rage=Math.min(100,this.rage+(crit?7:4));
   if(crit)this.hitStop=Math.max(this.hitStop,0.045);
   const cEl=document.getElementById("cb-combo");
   if(cEl){cEl.classList.remove("pop");void cEl.offsetWidth;cEl.classList.add("pop");}
   const milestones={10:[60,40],25:[150,110],50:[350,260],100:[900,700],150:[1500,1200],200:[2600,2200]};
   if(milestones[this.combo]){ const [gold,xp]=milestones[this.combo];
     if(this.ad.reward)this.ad.reward(gold,xp);
     if(this.ad.toast)this.ad.toast("🔥 Combo x"+this.combo+" hạng "+this.rank()+
       "! Thưởng +"+gold+" vàng, +"+xp+" EXP");
     if(navigator.vibrate)navigator.vibrate(25); }
   this.refresh(); },
 kill(){ this.kills++;
   const stages=[10,30,60,100,200];
   if(this.questStage<stages.length&&this.kills>=stages[this.questStage]){
     const gold=200*(this.questStage+1),xp=150*(this.questStage+1);
     this.questStage++;
     if(this.ad.reward)this.ad.reward(gold,xp);
     if(this.ad.toast)this.ad.toast("📜 Hoàn thành nhiệm vụ chuỗi diệt "+stages[this.questStage-1]+
       " quái! +"+gold+" vàng, +"+xp+" EXP"); }
   if(this.ad.persist)this.ad.persist(); },
 hurt(){ this.comboT=Math.max(0,this.comboT-1); this.rage=Math.min(100,this.rage+6); this.refresh(); },
 chain(){ const now=performance.now()/1000;
   this.chainStep=(now-this.chainT<1.25)?(this.chainStep+1)%4:0; this.chainT=now;
   this.refresh();
   return {step:this.chainStep,mult:[1,1.2,1.45,1.9][this.chainStep],
     cd:[0.4,0.34,0.36,0.5][this.chainStep]}; },
 doUlt(){ if(this.rage<98){ if(this.ad.toast)this.ad.toast(
     "⚡ Nộ chưa đầy ("+Math.floor(this.rage)+"%) — đánh liên hoàn để tích nộ!"); return false; }
   this.rage=0; this.hitStop=0.14; if(navigator.vibrate)navigator.vibrate(60);
   this.ulting=true; if(this.ad.ult)this.ad.ult(); this.ulting=false;
   this.refresh(); return true; },
 doDodge(){ if(this.dodgeCd>0)return false; this.dodgeCd=2.2; this.invuln=0.5;
   let dx=null,dz=null;
   if(this.telegraphs.length&&this.ad.pos){ const p=this.ad.pos(),t=this.telegraphs[0];
     const d=Math.hypot(p.x-t.x,p.z-t.z)||1; dx=(p.x-t.x)/d; dz=(p.z-t.z)/d;
     if(Math.abs(dx)<0.2&&Math.abs(dz)<0.2){dx=0;dz=1;} }
   if(this.ad.dodge)this.ad.dodge(dx,dz); this.refresh(); return true; },
 doDash(){ if(this.dashCd>0)return false;
   const ok=this.ad.dash?this.ad.dash():false;
   if(ok){ this.dashCd=4; this.rage=Math.min(100,this.rage+10); }
   this.refresh(); return ok; },
 doJump(){ if(this.jumpCd>0)return false; this.jumpCd=5; this.jumpT=0.95; this.speedT=3;
   if(this.ad.toast)this.ad.toast("🪽 Khinh công! Tốc độ tăng trong 3 giây.");
   this.refresh(); return true; },
 jumpY(){ return this.jumpT>0?Math.sin((0.95-this.jumpT)/0.95*Math.PI)*2.6:0; },
 speedMul(){ return this.speedT>0?1.55:1; },
 toggleLock(){ if(this.locked){ this.locked=null;
     if(this.ad.toast)this.ad.toast("🎯 Đã bỏ khóa mục tiêu."); }
   else{ this.locked=this.ad.nearest?this.ad.nearest(30):null;
     if(this.ad.toast)this.ad.toast(this.locked?
       "🎯 Đã khóa mục tiêu "+(this.locked.name||(this.locked.t&&this.locked.t.name)||"quái")+"!":
       "🎯 Không có quái trong tầm khóa mục tiêu."); }
   this.refresh(); },
 telegraph(x,z,r,delay,dmg,fx,hit){ this.telegraphs.push({x,z,r,t:delay,dmg,fx,hit}); },
 tick(gdt){ const now=performance.now();
   const dt=this._last?Math.min(1,(now-this._last)/1000):gdt; this._last=now; this.rdt=dt;
   // combo/cooldown/AOE tính theo thời gian thật, không phụ thuộc FPS
   if(this.hitStop>0){ this.hitStop-=dt; return gdt*0.12; }
   this.dodgeCd=Math.max(0,this.dodgeCd-dt); this.dashCd=Math.max(0,this.dashCd-dt);
   this.jumpCd=Math.max(0,this.jumpCd-dt); this.jumpT=Math.max(0,this.jumpT-dt);
   this.speedT=Math.max(0,this.speedT-dt); this.invuln=Math.max(0,this.invuln-dt);
   if(this.combo>0){ this.comboT-=dt;
     if(this.comboT<=0){ if(this.combo>this.best)this.best=this.combo;
       if(this.combo>=10&&this.ad.toast)this.ad.toast(
         "🔥 Combo kết thúc x"+this.combo+" hạng "+this.rank()+"! Kỷ lục x"+this.best);
       this.combo=0; if(this.ad.persist)this.ad.persist(); } }
   else this.rage=Math.max(0,this.rage-dt*0.12);
   for(let i=this.telegraphs.length-1;i>=0;i--){ const t=this.telegraphs[i]; t.t-=dt;
     if(t.fx)t.fx(t);
     if(t.t<=0){ this.telegraphs.splice(i,1); if(t.hit)t.hit(t); } }
   this.partyT-=dt;
   if(this.partyT<=0){ this.partyT=2.8;
     if(this.combo>0&&this.ad.partyHit){ this.suppress=true; let did=false;
       try{ did=this.ad.partyHit(); }finally{ this.suppress=false; }
       if(did)this.hit(false,true); } }
   this.refresh(); return gdt; },
 openPanel(kind){ const m=document.getElementById("cb-modal");
   document.getElementById("cb-modal-t").textContent=
     kind==="equip"?"🎒 Trang Bị":kind==="rank"?"🏆 Xếp Hạng Lực Chiến":"📜 Nhiệm Vụ Chuỗi";
   const body=document.getElementById("cb-modal-b");
   body.innerHTML=this.ad.panelHtml?this.ad.panelHtml(kind):"";
   body.querySelectorAll("[data-act]").forEach(b=>{ b.onclick=()=>{
     if(this.ad.panelAct)this.ad.panelAct(b.getAttribute("data-act"));
     this.openPanel(kind); }; });
   m.style.display="flex"; },
};
window.__combat={get combo(){return CB.combo;},get comboT(){return CB.comboT;},
 get rage(){return CB.rage;},
 get rank(){return CB.rank();},get best(){return CB.best;},
 get ultReady(){return CB.rage>=98;},get invuln(){return CB.invuln>0;},
 get dodgeCd(){return CB.dodgeCd;},get telegraphs(){return CB.telegraphs.length;},
 get telegraphList(){return CB.telegraphs.map(t=>({x:t.x,z:t.z,t:t.t}));},
 get locked(){return CB.locked?(CB.locked.name||(CB.locked.t&&CB.locked.t.name)||"quái"):null;},
 gainRage:n=>{CB.rage=Math.min(100,CB.rage+n);CB.refresh();},
 doUlt:()=>CB.doUlt(),doDodge:()=>CB.doDodge(),doDash:()=>CB.doDash(),
 doJump:()=>CB.doJump(),toggleLock:()=>CB.toggleLock(),equip:()=>CB.equip};
"""

def strip_combat(g):
    # gỡ module combat cũ để builder luôn đóng gói bản mới nhất
    return re.sub(r"\n/\*__COMBAT_MODULE__\*/.*?(?=\$\(\"sk-atk\"\)\.onclick=doAttack;)",
                  "", g, flags=re.S)

def patch_index_game(g):
    g = strip_combat(g)
    g = rep(g, "dest:null,monsters:[],drops:[],",
            "dest:null,monsters:[],drops:[],fakes:[],", marker="fakes:[]")
    # vật liệu trong suốt cho cột sáng
    g = rep(g, "function mesh(parent,name,geo,material",
        'function matA(r,g2,b,alpha,emis){const m=new PBRMaterial(engine);'
        'm.baseColor=new Color(r,g2,b,alpha);m.isTransparent=true;m.roughness=0.4;m.metallic=0;'
        'if(emis)m.emissiveColor=new Color(emis[0],emis[1],emis[2],1);return m;}\n'
        "function mesh(parent,name,geo,material", marker="function matA")
    # kiếm tím phát sáng cho nhân vật chính (opts.purple)
    g = rep(g, '''   box(sword,"blade",0.05,1.25,0.14,mat(0.85,0.9,0.98,0.2,0.9),0,0.75,0);
   box(sword,"guard",0.3,0.07,0.2,mat(0.8,0.6,0.2,0.4,0.7),0,0.1,0);''',
        '''   if(opts.purple){box(sword,"blade",0.06,1.35,0.16,mat(0.62,0.25,0.98,0.25,0.3,[1.15,0.35,2.2]),0,0.8,0);
     const tip=cone(sword,"tip",0.09,0.34,mat(0.75,0.4,1,0.25,0.2,[1.4,0.5,2.6]),0,1.62,0,6);
     tip.transform.setScale(0.45,1,1);
     box(sword,"glowcore",0.025,1.3,0.05,mat(0.95,0.85,1,0.2,0,[1.8,1.2,2.6]),0,0.8,0);
     box(sword,"guard",0.34,0.08,0.22,mat(0.85,0.62,0.2,0.35,0.7,[0.5,0.3,0.9]),0,0.1,0);}
   else{box(sword,"blade",0.05,1.25,0.14,mat(0.85,0.9,0.98,0.2,0.9),0,0.75,0);
     box(sword,"guard",0.3,0.07,0.2,mat(0.8,0.6,0.2,0.4,0.7),0,0.1,0);}''',
        marker="opts.purple")
    g = rep(g, "playerRig=humanoid(e,mat(0.32,0.52,0.92),mat(0.96,0.8,0.64),null,true,{hair:true});",
            "playerRig=humanoid(e,mat(0.32,0.52,0.92),mat(0.96,0.8,0.64),null,true,{hair:true,purple:true});",
            marker="{hair:true,purple:true}")
    g = rep(g, """G.playerLabel=makeLabel('Nguyễn Vũ<div class="php">""",
            """G.playerLabel=makeLabel('Lv.<span id="plv">'+G.player.lv+'</span> Nguyễn Vũ<div class="php">""",
            marker='id="plv"')
    # người chơi giả lập chạy quanh phố
    g = rep(g, "const MON_TYPES={",
        r'''const FAKE_DEFS=[["TiểuLong",12,0.2,0.65,0.35],["KiếmKhách",18,0.75,0.3,0.25],
 ["Triệu Phu Nhân",25,0.85,0.45,0.7],["MộngDao",9,0.95,0.6,0.75],["VôDanh",31,0.3,0.35,0.6]];
const FAKE_CHAT=["Ai đi đánh Boss ngoài cổng không?","Kiếm tím của Nguyễn Vũ đẹp quá!",
 "Vừa lên cấp xong, sướng!","Bán bình máu giá rẻ đây!","Bang Thiên Tuyệt Môn tuyển người!",
 "Ra vùng luyện cấp Lv10 cùng tôi nhé!","Phố Trường An hôm nay đông ghê!"];
function spawnFakePlayers(){
 for(let i=0;i<FAKE_DEFS.length;i++){const [name,lv,r,gg,b]=FAKE_DEFS[i];
  const x=-14+i*7,z=-8+(i%3)*9;
  const e=root.createChild("Fake_"+name);e.transform.setPosition(x,0,z);
  const rig=humanoid(e,mat(r,gg,b),mat(0.96,0.8,0.64),null,true,{hair:true,purple:i%2===0});
  const label=makeLabel('<div class="bubble"></div>'+name+' <span style="color:#8dff6a">Lv.'+lv+'</span>',"fake");
  G.fakes.push({name,lv,x,z,yaw:0,entity:e,rig,label,bubble:label.querySelector(".bubble"),
    dest:null,wait:Math.random()*3,phase:Math.random()*9,chatCd:6+i*5,bubbleT:0});}}
function updateFakes(dt){
 for(const f of G.fakes){f.phase+=dt*10;let moving=false;
  if(f.wait>0)f.wait-=dt;
  else if(!f.dest)f.dest={x:-19+Math.random()*38,z:-15+Math.random()*31};
  else{const dx=f.dest.x-f.x,dz=f.dest.z-f.z,d=Math.hypot(dx,dz);
    if(d<0.5){f.dest=null;f.wait=1+Math.random()*3.5;}
    else{f.x+=dx/d*4.6*dt;f.z+=dz/d*4.6*dt;f.yaw=Math.atan2(dx,dz);moving=true;collide(f,0.5);}}
  const sw=Math.sin(f.phase)*0.7*(moving?1:0.06);
  f.rig.legL.transform.setRotation(sw*57,0,0);f.rig.legR.transform.setRotation(-sw*57,0,0);
  f.rig.armL.transform.setRotation(-sw*46,0,6);f.rig.armR.transform.setRotation(sw*46,0,-6);
  f.entity.transform.setPosition(f.x,moving?Math.abs(Math.sin(f.phase))*0.11:0,f.z);
  f.entity.transform.setRotation(0,f.yaw*180/Math.PI,0);
  f.chatCd-=dt;
  if(f.chatCd<=0){f.chatCd=13+Math.random()*16;f.bubbleT=3.6;
    const txt=FAKE_CHAT[Math.floor(Math.random()*FAKE_CHAT.length)];
    f.bubble.textContent=txt;f.bubble.style.display="block";
    if(Math.random()<0.55)addChat("TG",f.name+": "+txt);}
  if(f.bubbleT>0){f.bubbleT-=dt;if(f.bubbleT<=0)f.bubble.style.display="none";}
  const pr=project(f.x,3.35,f.z);
  if(pr.behind||pr.x<-90||pr.x>innerWidth+90||pr.y<-30||pr.y>innerHeight+30)f.label.style.display="none";
  else{f.label.style.display="block";f.label.style.left=pr.x+"px";f.label.style.top=pr.y+"px";}}}
const MON_TYPES={''', marker="function spawnFakePlayers")
    # boss ngoài cổng
    g = rep(g, ' ghost:{name:"Ma Trơi"',
        ' boss:{name:"Hắc Phong Trại Chủ",hp:950,dmg:14,speed:2.7,xp:240,gold:[200,360],range:2.3,scale:1.9},\n ghost:{name:"Ma Trơi"',
        marker="Hắc Phong Trại Chủ")
    g = rep(g, ''' else if(type==="swordsman"){rig=humanoid(e,mat(0.55,0.14,0.14),mat(0.92,0.74,0.58),mat(0.2,0.16,0.14));}''',
        ''' else if(type==="swordsman"){rig=humanoid(e,mat(0.55,0.14,0.14),mat(0.92,0.74,0.58),mat(0.2,0.16,0.14));}
 else if(type==="boss"){rig=humanoid(e,mat(0.32,0.1,0.45),mat(0.92,0.74,0.58),null,true,{hair:true});
   cone(rig.g,"crown",0.42,0.5,mat(0.95,0.75,0.2,0.35,0.8,[0.45,0.3,0.05]),0,2.95,0,8);
   sph(rig.g,"orb",0.17,mat(0.8,0.3,1,0.3,0,[1.3,0.4,2]),0,3.3,0);
   box(rig.g,"cape",0.85,1.5,0.08,mat(0.45,0.08,0.12),0,1.35,-0.42);}''',
        marker='type==="boss"')
    g = rep(g, "const m={type,t,entity:e,rig,x,z,homeX:x,homeZ:z,",
            "const m={type,t,boss:type===\"boss\",entity:e,rig,x,z,homeX:x,homeZ:z,",
            marker="boss:type")
    g = rep(g, '["ghost",-2,-29],["ghost",20,-24],',
            '["ghost",-2,-29],["ghost",20,-24],["boss",-2,-31],')
    # vệt kiếm tím + kiếm khí tím
    g = rep(g, "mat(0.5,0.75,1,0.3,0,[0.6,0.9,1.6]),fx,1.25,fz);",
            "mat(0.62,0.3,0.98,0.3,0,[1.2,0.45,2.3]),fx,1.25,fz);")
    g = rep(g, "G.effects.push({kind:\"slash\",entity:e,life:0.22,maxLife:0.22});}",
        """G.effects.push({kind:"slash",entity:e,life:0.22,maxLife:0.22});
 const e2=mesh(root,"slash2",PrimitiveMesh.createTorus(engine,1.05,0.08,6,24,180),
   mat(0.9,0.7,1,0.3,0,[1.6,0.9,2.4]),fx,1.45,fz);
 e2.transform.setRotation(0,p.yaw*180/Math.PI,95);e2.getComponent(MeshRenderer).castShadows=false;
 G.effects.push({kind:"slash",entity:e2,life:0.3,maxLife:0.3});}""",
        marker="slash2")
    g = rep(g, "mat(0.35,0.7,1,0.3,0,[0.5,1,1.8]),p.x+Math.sin(p.yaw),1.35,",
            "mat(0.62,0.3,0.98,0.3,0,[1.25,0.45,2.4]),p.x+Math.sin(p.yaw),1.35,")
    g = rep(g, "ringFx(p.x,p.z,[0.55,1.1,1.9],4.6,0.6);",
            "ringFx(p.x,p.z,[1.15,0.45,2.2],4.6,0.6);")
    # cột sáng + LEVEL UP + thanh HP boss
    g = rep(g, "function gainXp(n){",
        r'''function pillarFx(x,z,color,life=1.7,r=1.15,h=9.5){
 const e=mesh(root,"pillar",PrimitiveMesh.createCylinder(engine,r,r*1.25,h,18),
   matA(color[0]*0.45,color[1]*0.45,color[2]*0.45,0.34,color),x,h/2,z);
 e.getComponent(MeshRenderer).castShadows=false;e.getComponent(MeshRenderer).receiveShadows=false;
 G.effects.push({kind:"pillar",entity:e,life,maxLife:life});return e;}
function levelUpFx(){const p=G.player;
 pillarFx(p.x,p.z,[1.9,1.5,0.35],1.9,1.25,10.5);
 ringFx(p.x,p.z,[1.9,1.5,0.3],4.2,0.9);burstFx(p.x,1.8,p.z,[1.9,1.5,0.4],26);
 const el=$("levelup");$("levelup-lv").textContent="Nguyễn Vũ đạt Lv."+p.lv;
 el.classList.remove("show");void el.offsetWidth;el.classList.add("show");
 [660,880,1100,1320].forEach((f,i)=>setTimeout(()=>beep(f,.22,"triangle",.075,180),i*130));
 addChat("SYS","Nguyễn Vũ đã lên cấp "+p.lv+"!");}
function refreshBossBar(m){const bar=$("bossbar");
 if(!m||m.dead){bar.style.display="none";return;}
 bar.style.display="block";
 $("bossname").textContent="👑 "+m.t.name+" · Lv.10";
 $("bosshpfill").style.width=clamp(m.hp/m.maxHp*100,0,100)+"%";
 $("bosshptext").textContent=Math.max(0,Math.ceil(m.hp)).toLocaleString("vi-VN")+" / "+m.maxHp.toLocaleString("vi-VN");}
function gainXp(n){''', marker="function pillarFx")
    g = rep(g, '''  ringFx(p.x,p.z,[1.6,1.25,0.25],3.6,0.8);burstFx(p.x,1.6,p.z,[1.6,1.25,0.3],18);
  toast("🎉 Lên cấp "+p.lv+"! Máu và nội lực hồi đầy.");beep(880,.18,"triangle",.07,440);}''',
        '''  levelUpFx();
  toast("🎉 Lên cấp "+p.lv+"! Máu và nội lực hồi đầy.");}''')
    # đồ rớt phát sáng: cột sáng + vòng sáng
    g = rep(g, """ G.drops.push({entity:coin,x:m.x,z:m.z,kind:"gold",amount:goldAmt,anim:Math.random()*6});""",
        """ const glow1=pillarFx(m.x,m.z,[1.9,1.45,0.3],99999,0.34,3.4);
 const ring1=mesh(root,"dropring",PrimitiveMesh.createTorus(engine,0.62,0.07,8,28),
   mat(0.8,0.6,0.15,0.35,0,[1.7,1.25,0.3]),m.x,0.12,m.z);
 ring1.transform.setRotation(90,0,0);ring1.getComponent(MeshRenderer).castShadows=false;
 G.drops.push({entity:coin,glow:glow1,ring:ring1,x:m.x,z:m.z,kind:"gold",amount:goldAmt,anim:Math.random()*6});""",
        marker="dropring")
    g = rep(g, """   G.drops.push({entity:pot,x:m.x+0.8,z:m.z+0.5,kind:"potion",amount:1,anim:0});}}""",
        """   const glow2=pillarFx(m.x+0.8,m.z+0.5,[2,0.45,0.6],99999,0.3,3.1);
   const ring2=mesh(root,"dropring",PrimitiveMesh.createTorus(engine,0.55,0.07,8,28),
     mat(0.85,0.25,0.3,0.35,0,[1.9,0.4,0.5]),m.x+0.8,0.12,m.z+0.5);
   ring2.transform.setRotation(90,0,0);ring2.getComponent(MeshRenderer).castShadows=false;
   G.drops.push({entity:pot,glow:glow2,ring:ring2,x:m.x+0.8,z:m.z+0.5,kind:"potion",amount:1,anim:0});}}""",
        marker="glow2=pillarFx")
    # boss bar khi bị đánh / chết
    g = rep(g, "function hurtMonster(m,dmg,crit=false){\n if(m.dead)return;m.hp-=dmg;m.aggro=true;m.flash=0.12;",
            "function hurtMonster(m,dmg,crit=false){\n if(m.dead)return;m.hp-=dmg;m.aggro=true;m.flash=0.12;\n if(m.boss)refreshBossBar(m);",
            marker="if(m.boss)refreshBossBar")
    g = rep(g, 'if(m.hp<=0){m.dead=0.0001;m.bar.style.display="none";G.kills++;',
            'if(m.hp<=0){m.dead=0.0001;m.bar.style.display="none";G.kills++;\n   if(m.boss){refreshBossBar(null);toast("👑 Đã diệt Boss "+m.t.name+"! Nhặt đồ rớt phát sáng nhé!");addChat("SYS","Nguyễn Vũ đã diệt Boss "+m.t.name+" ngoài cổng Trường An!");}')
    # hiệu ứng cột sáng trong vòng lặp effects
    g = rep(g, '  else if(e.kind==="slash"){',
        '  else if(e.kind==="pillar"){const s=1+Math.sin(G.time*7)*0.13;'
        'e.entity.transform.setScale(s,1,s);e.entity.transform.setRotation(0,G.time*140,0);}\n'
        '  else if(e.kind==="slash"){', marker='kind==="pillar"')
    # đồ rớt nhấp nháy + hủy cột sáng khi nhặt
    g = rep(g, """  dr.entity.transform.setRotation(70,dr.anim*90,0);""",
        """  dr.entity.transform.setRotation(70,dr.anim*90,0);
  if(dr.ring){const rs=1+Math.sin(dr.anim*2.2)*0.28;dr.ring.transform.setScale(rs,rs,rs);}
  if(dr.glow){const gs=1+Math.sin(dr.anim*2.2)*0.2;dr.glow.transform.setScale(gs,1,gs);}""",
        marker="dr.ring")
    g = rep(g, "beep(1180,.1,\"sine\",.05,300);dr.entity.destroy();G.drops.splice(i,1);refreshHud();}}",
            "beep(1180,.1,\"sine\",.05,300);dr.entity.destroy();"
            "if(dr.glow){const gi=G.effects.findIndex(e=>e.entity===dr.glow);if(gi>=0)G.effects.splice(gi,1);dr.glow.destroy();}"
            "if(dr.ring)dr.ring.destroy();G.drops.splice(i,1);refreshHud();}}")
    # cập nhật fake + boss bar theo khoảng cách
    g = rep(g, " // Quái AI\n", " updateFakes(dt);\n // Quái AI\n", marker="updateFakes(dt);")
    g = rep(g, " // Đạn kiếm khí\n",
        """ {const boss=G.monsters.find(m=>m.boss);
  if(boss&&!boss.dead&&(boss.aggro||dist2(p.x,p.z,boss.x,boss.z)<17))refreshBossBar(boss);
  else if(boss&&boss.dead)refreshBossBar(null);
  else $("bossbar").style.display="none";}
 // Đạn kiếm khí\n""", marker="G.monsters.find(m=>m.boss)")
    g = rep(g, "buildPlayer();spawnNPCs();spawnMonsters();",
            "buildPlayer();spawnNPCs();spawnFakePlayers();spawnMonsters();")
    g = rep(g, 'const pf=$("phpfill");if(pf)pf.style.width=clamp(p.hp/p.maxHp*100,0,100)+"%";}',
            'const pf=$("phpfill");if(pf)pf.style.width=clamp(p.hp/p.maxHp*100,0,100)+"%";'
            'const pl=$("plv");if(pl)pl.textContent=p.lv;}', marker='$("plv")')
    g = rep(g, "G.setAuto=setAuto;G.addChat=addChat;G.sendChat=sendChat;",
            "G.setAuto=setAuto;G.addChat=addChat;G.sendChat=sendChat;"
            "G.teleport=teleport;G.gainXp=gainXp;G.hurtMonster=hurtMonster;G.levelUpFx=levelUpFx;")
    g = rep(g, "function pillarFx(x,z,color,life=1.7,r=1.15,h=9.5){",
            "function pillarFx(x,z,color,life=1.7,r=1.15,h=9.5,alpha=0.34){")
    g = rep(g, "matA(color[0]*0.45,color[1]*0.45,color[2]*0.45,0.34,color)",
            "matA(color[0]*0.45,color[1]*0.45,color[2]*0.45,alpha,color)")
    g = rep(g, "pillarFx(m.x,m.z,[1.9,1.45,0.3],99999,0.34,3.4)",
            "pillarFx(m.x,m.z,[1.9,1.45,0.3],99999,0.46,3.6,0.55)")
    g = rep(g, "pillarFx(m.x+0.8,m.z+0.5,[2,0.45,0.6],99999,0.3,3.1)",
            "pillarFx(m.x+0.8,m.z+0.5,[2,0.45,0.6],99999,0.42,3.3,0.55)")
    g = rep(g, "  G.ready=true;",
            "  G.ready=true;window.__gameReady=true;", marker="window.__gameReady=true")
    g = rep(g, ''' }catch(err){$("loadstep").textContent="Lỗi: "+(err&&err.message||err);
   console.error(err);}''',
        ''' }catch(err){console.error(err);
   if(window.__showLoadError)window.__showLoadError("Lỗi khởi tạo game (WebGL/engine): "+(err&&err.message||err));
   else $("loadstep").textContent="Lỗi: "+(err&&err.message||err);}''')
    # nút Bản Đồ Vùng: bấm là vào thẳng maps.html
    g = rep(g, '$("btn-zones").onclick=()=>{location.href="maps.html";};',
            '$("btn-zones").onclick=()=>{if(window.__navGo)window.__navGo("maps.html","Bản Đồ Vùng");'
            'else location.href="maps.html";};', marker='__navGo("maps.html"')
    # ===== Combat Hồi Ức Thiên Tuyệt (combo/ultimate/né/boss AOE/...) =====
    g = rep(g, '$("sk-atk").onclick=doAttack;',
            COMBAT_JS + r"""
function applyEquip(){ const p=G.player;
  G.atkBonus=(G.shopAtk||0)+CB.equip.sword*8;
  const armorHp=CB.equip.armor*30, delta=armorHp-(G.armorHp||0);
  G.armorHp=armorHp; p.maxHp+=delta; p.hp=Math.min(p.maxHp,p.hp+Math.max(0,delta));
  p.speed=6.2+CB.equip.boots*0.35; }
function equipCost(kind){ return {sword:300,armor:250,boots:200}[kind]*(CB.equip[kind]+1); }
CB.init({ toast,
  reward:(gold,xp)=>{ G.gold+=gold; gainXp(xp); refreshHud(); },
  persist:()=>refreshHud(),
  nearest:r=>nearestMonster(r),
  ult:()=>{ const p=G.player; p.atkAnim=0.6;
    ringFx(p.x,p.z,[1.6,0.7,2.4],9,0.9); ringFx(p.x,p.z,[2,1.5,0.4],6,0.8);
    pillarFx(p.x,p.z,[1.5,0.6,2.4],1.6,2.6,13,0.5);
    burstFx(p.x,1.6,p.z,[1.5,0.7,2.2],42); beep(180,.6,"sawtooth",.09,700);
    for(let i=0;i<22;i++){ const a=Math.random()*Math.PI*2,rr=1+Math.random()*7.5;
      const sx=p.x+Math.cos(a)*rr,sz=p.z+Math.sin(a)*rr;
      const sw=box(root,"ultsword",0.09,1.7,0.2,
        mat(0.62,0.3,0.98,0.25,0.2,[1.3,0.5,2.4]),sx,8+Math.random()*5,sz);
      sw.transform.setRotation(180,Math.random()*360,0);
      sw.getComponent(MeshRenderer).castShadows=false;
      G.effects.push({kind:"spark",entity:sw,life:0.85,vx:0,vy:-15-Math.random()*5,vz:0}); }
    toast("⚡ TUYỆT CHIÊU: VẠN KIẾM QUY TÔNG!");
    for(const m of[...G.monsters])if(!m.dead&&dist2(p.x,p.z,m.x,m.z)<9.5)
      hurtMonster(m,Math.round((70+p.lv*11+G.atkBonus*3)*(0.9+Math.random()*0.3)),Math.random()<0.3);
    refreshHud(); },
  pos:()=>({x:G.player.x,z:G.player.z}),
  dodge:(dx,dz)=>{ const p=G.player;
    p.x+=(dx===null?Math.sin(p.yaw):dx)*6.5; p.z+=(dz===null?Math.cos(p.yaw):dz)*6.5;
    collide(p,0.5); G.dest=null;
    ringFx(p.x,p.z,[0.7,1.6,2],2,0.4); beep(900,.14,"sine",.05,500);
    toast("💨 Né! Bất tử trong 0,5 giây."); },
  dash:()=>{ const p=G.player;
    const m=(CB.locked&&!CB.locked.dead)?CB.locked:nearestMonster(13);
    if(!m){ toast("🗡️ Không có quái trong tầm lướt chém."); return false; }
    faceToward(m.x,m.z);
    p.x=m.x-Math.sin(p.yaw)*1.7; p.z=m.z-Math.cos(p.yaw)*1.7; collide(p,0.5);
    p.atkAnim=0.32; slashFx(3); ringFx(p.x,p.z,[1.3,0.6,2.3],2.6,0.4);
    beep(1200,.14,"square",.05,-700);
    hurtMonster(m,Math.round((30+p.lv*4+G.atkBonus)*2.2),Math.random()<0.25);
    return true; },
  partyHit:()=>{ const m=nearestMonster(17); if(!m||!G.fakes.length)return false;
    const f=G.fakes[Math.floor(Math.random()*G.fakes.length)];
    hurtMonster(m,Math.round(7+G.player.lv*1.6),false);
    if(Math.random()<0.3)toast("🤝 "+f.name+" (tổ đội) hỗ trợ đánh "+m.t.name+"!");
    return true; },
  panelHtml:kind=>{ const p=G.player;
    if(kind==="equip")return "<p>Vàng: <b>"+G.gold+"</b> 🪙 · Lực chiến: <b>"+
      (123+(p.lv-1)*37+G.atkBonus*5+CB.equip.armor*6+CB.equip.boots*4)+"</b></p>"+
      "<p>🗡️ Kiếm Tử Điện Lv."+CB.equip.sword+" (+"+(CB.equip.sword*8)+" sát thương) "+
      '<button data-act="up-sword">Nâng cấp '+equipCost("sword")+" vàng</button></p>"+
      "<p>🛡️ Áo Giáp Trường An Lv."+CB.equip.armor+" (+"+(CB.equip.armor*30)+" máu) "+
      '<button data-act="up-armor">Nâng cấp '+equipCost("armor")+" vàng</button></p>"+
      "<p>🥾 Giày Khinh Công Lv."+CB.equip.boots+" (tốc độ +"+(CB.equip.boots*0.35).toFixed(2)+") "+
      '<button data-act="up-boots">Nâng cấp '+equipCost("boots")+" vàng</button></p>"+
      "<p>🧪 Bình máu: "+G.potions+" · Kỷ lục combo: x"+CB.best+"</p>";
    if(kind==="rank"){ const rows=[["VôDanh",31,1480],["Triệu Phu Nhân",25,1120],
        ["KiếmKhách",18,760],["TiểuLong",12,470],["MộngDao",9,330],
        ["Nguyễn Vũ (bạn)",p.lv,123+(p.lv-1)*37+G.atkBonus*5+CB.equip.armor*6+CB.equip.boots*4]]
        .sort((a,b)=>b[2]-a[2]);
      return "<table><tr><th>#</th><th>Kiếm khách</th><th>Lv</th><th>Lực chiến</th></tr>"+
        rows.map((r,i)=>"<tr><td>"+(i+1)+"</td><td>"+r[0]+"</td><td>"+r[1]+"</td><td>"+r[2]+"</td></tr>").join("")+
        "</table><p>Bảng xếp hạng local tại Phố Trường An (chưa online thật).</p>"; }
    const stages=[10,30,60,100,200];
    return "<p>📜 <b>Nhiệm vụ chuỗi diệt quái</b> — đã diệt tổng <b>"+CB.kills+"</b> quái.</p>"+
      stages.map((s,i)=>"<p>"+(i<CB.questStage?"✅":i===CB.questStage?"⬆️":"🔒")+
        " Diệt "+s+" quái — thưởng "+(200*(i+1))+" vàng, "+(150*(i+1))+" EXP"+
        (i===CB.questStage?" ("+Math.min(CB.kills,s)+"/"+s+")":"")+"</p>").join("")+
      "<p>🔥 Combo hiện tại x"+CB.combo+" · Kỷ lục x"+CB.best+" · Hạng "+CB.rank()+"</p>"; },
  panelAct:act=>{ if(!act.startsWith("up-"))return;
    const kind=act.slice(3), cost=equipCost(kind);
    if(G.gold<cost){ toast("Không đủ "+cost+" vàng để nâng cấp!"); return; }
    G.gold-=cost; CB.equip[kind]++; applyEquip(); refreshHud();
    toast("🎒 Nâng cấp trang bị thành công!"); beep(990,.2,"triangle",.06,330); },
}, SAVE,{hideButtons:true});
applyEquip();
$("sk-atk").onclick=doAttack;""", marker="__COMBAT_MODULE__")
    # combo/chain/kill hooks
    g = rep(g, 'dmgNum(m.x,2.5,m.z,(crit?"Bạo kích ":"")+"-"+dmg,crit?"crit":"");',
            'dmgNum(m.x,2.5,m.z,(crit?"Bạo kích ":"")+"-"+dmg,crit?"crit":""); CB.hit(crit);',
            marker="CB.hit(crit)")
    g = rep(g, 'if(m.hp<=0){m.dead=0.0001;m.bar.style.display="none";G.kills++;',
            'if(m.hp<=0){m.dead=0.0001;m.bar.style.display="none";G.kills++;CB.kill();',
            marker="CB.kill()")
    g = rep(g, 'function hurtPlayer(dmg){const p=G.player;if(p.dead)return;p.hp-=dmg;',
            'function hurtPlayer(dmg){const p=G.player;if(p.dead)return;'
            'if(CB.invuln>0){dmgNum(p.x,2.9,p.z,"NÉ!","heal");return;}CB.hurt();p.hp-=dmg;',
            marker="CB.invuln>0")
    g = rep(g, """ const near=nearestMonster(4.2);if(near)faceToward(near.x,near.z);
 p.atkCd=0.42;p.atkAnim=0.28;slashFx();beep(720,.09,"square",.04,-420);""",
            """ const near=(CB.locked&&!CB.locked.dead)?CB.locked:nearestMonster(4.2);
 if(near)faceToward(near.x,near.z);
 const ch=CB.chain(); p.atkCd=ch.cd;p.atkAnim=0.28;slashFx();
 beep(620+ch.step*130,.09,"square",.04,-420);
 if(ch.step===3)dmgNum(p.x,3.1,p.z,"Đòn 4: Phá Kiếm!","crit");""",
            marker="CB.chain()")
    g = rep(g, "hurtMonster(m,Math.round((16+p.lv*2+G.atkBonus)*(crit?1.8:1)*(0.9+Math.random()*0.25)),crit);hit=true;}}",
            "hurtMonster(m,Math.round((16+p.lv*2+G.atkBonus)*ch.mult*(crit?1.8:1)*(0.9+Math.random()*0.25)),crit);hit=true;}}",
            marker="ch.mult")
    # save giữ thêm trang bị/combo/nhiệm vụ, không phá save cũ
    g = rep(g, 'try{localStorage.setItem("truong-an-save-v1",JSON.stringify({lv:p.lv,xp:p.xp,gold:G.gold}))}catch(e){}',
            'try{localStorage.setItem("truong-an-save-v1",JSON.stringify(Object.assign('
            '{lv:p.lv,xp:p.xp,gold:G.gold},window.__combat?CB.saveExtra():{})))}catch(e){}',
            marker="CB.saveExtra()")
    g = rep(g, "G.gold-=200;G.atkBonus+=4;", "G.gold-=200;G.shopAtk=(G.shopAtk||0)+4;applyEquip();")
    g = rep(g, "G.gold-=120;G.atkBonus+=2;", "G.gold-=120;G.shopAtk=(G.shopAtk||0)+2;applyEquip();")
    # tick combo + hit-stop + khinh công + tốc độ
    g = rep(g, "function update(dt){\n G.time+=dt;const p=G.player;",
            "function update(dt){ dt=CB.tick(dt);\n G.time+=dt;const p=G.player;",
            marker="dt=CB.tick(dt)")
    g = rep(g, "if(moving&&!p.dead){p.x+=mx*p.speed*dt;p.z+=mz*p.speed*dt;",
            "if(moving&&!p.dead){p.x+=mx*p.speed*CB.speedMul()*dt;p.z+=mz*p.speed*CB.speedMul()*dt;",
            marker="CB.speedMul()")
    g = rep(g, "G.playerEntity.transform.setPosition(p.x,bob,p.z);",
            "G.playerEntity.transform.setPosition(p.x,bob+CB.jumpY(),p.z);",
            marker="CB.jumpY()")
    g = g.replace('setTimeout(()=>{$("loading").style.display="none";',
                  '{ $("loading").style.display="none";')
    g = g.replace('toast("🏮 Chào mừng tới Phố Trường An! Bấm nhiệm vụ trái để gặp Triệu Phu Nhân");},350);',
                  'toast("🏮 Chào mừng tới Phố Trường An! Bấm nhiệm vụ trái để gặp Triệu Phu Nhân"); }')
    # bỏ hẳn bảng chat: addChat/sendChat thành no-op, nút bang hội đổi chữ
    g = re.sub(r"// ---- Chat local ----.*?Ai có bang hội không \?\"\);\n",
               "function addChat(){} function sendChat(){}\n", g, flags=re.S)
    g = g.replace("Chào bang hội trong chat", "Chào anh em bang hội")
    g = g.replace('const gc=$("guild-chat");if(gc)gc.onclick=()=>{addChat("ME","Nguyễn Vũ: Chào anh em Thiên Tuyệt Môn!");',
                  'const gc=$("guild-chat");if(gc)gc.onclick=()=>{toast("🚩 Nguyễn Vũ: Chào anh em Thiên Tuyệt Môn!");')
    # vệt kiếm khác nhau từng nhịp combo
    g = rep(g, "function slashFx(){\n const p=G.player;",
            "function slashFx(step=0){\n const p=G.player;", marker="function slashFx(step")
    g = rep(g, "PrimitiveMesh.createTorus(engine,1.25,0.13,6,24,180)",
            "PrimitiveMesh.createTorus(engine,1.2+step*0.16,0.13+step*0.02,6,24,180)",
            marker="1.2+step*0.16")
    g = rep(g, "e.transform.setRotation(0,p.yaw*180/Math.PI,65);",
            "e.transform.setRotation(0,p.yaw*180/Math.PI,65+step*28);",
            marker="65+step*28")
    g = rep(g, "e2.transform.setRotation(0,p.yaw*180/Math.PI,95);",
            "e2.transform.setRotation(0,p.yaw*180/Math.PI,95-step*22);",
            marker="95-step*22")
    g = rep(g, "const ch=CB.chain(); p.atkCd=ch.cd;p.atkAnim=0.28;slashFx();",
            "const ch=CB.chain(); p.atkCd=ch.cd;p.atkAnim=0.28;slashFx(ch.step);"
            "if(ch.step===3)ringFx(p.x,p.z,[1.4,0.65,2.4],3.4,0.45);",
            marker="slashFx(ch.step)")
    # quái wind-up cảnh báo + boss AOE vòng đỏ né được
    g = rep(g, """    else{m.yaw=Math.atan2(p.x-m.x,p.z-m.z);m.atkCd-=dt;
      if(m.atkCd<=0){m.atkCd=1.15;m.atkAnim=0.3;hurtPlayer(m.t.dmg);}}""",
            """    else{m.yaw=Math.atan2(p.x-m.x,p.z-m.z);m.atkCd-=dt;
      if(m.windup>0){m.windup-=dt;m.flash=0.1;
        if(m.windup<=0){m.atkAnim=0.3;if(d<m.t.range+0.9)hurtPlayer(m.t.dmg);}}
      else if(m.atkCd<=0){m.atkCd=1.15;m.windup=0.55;
        dmgNum(m.x,3.2*m.t.scale,m.z,"⚠️","crit");}}
    if(m.boss&&m.aggro&&!p.dead){m.aoeCd=(m.aoeCd===undefined?2:m.aoeCd)-dt;
      if(m.aoeCd<=0&&d<15){m.aoeCd=6;const tx=p.x,tz=p.z;
        toast("🔥 "+m.t.name+" tung AOE vòng đỏ — NÉ ngay!");
        CB.telegraph(tx,tz,5.2,1.6,Math.round(m.t.dmg*1.9),
          t=>ringFx(t.x,t.z,[2.2,0.25,0.2],t.r,0.22),
          t=>{ringFx(t.x,t.z,[2.4,0.5,0.2],t.r+1,0.55);
            burstFx(t.x,1.2,t.z,[2,0.5,0.25],26);
            if(dist2(p.x,p.z,t.x,t.z)<t.r)hurtPlayer(t.dmg);
            else toast("💨 Né thành công AOE của Boss!");});}}""",
            marker="m.windup")
    g = g.replace("G.camYaw+=d*Math.min(1,dt*2.2);","G.camYaw+=d*Math.min(1,(CB.rdt||dt)*2.4);")
    # camera tự xoay sau lưng nhân vật (mặc định bật, không cần kéo tay)
    g = rep(g, "zoom:50,zoomTarget:50,",
            "zoom:50,zoomTarget:50,camYaw:Math.PI/4,camFollowT:0,lockDir:null,lockAng:0,",
            marker="camYaw:Math.PI/4")
    g = rep(g, "const yaw=Math.PI/4,pitch=Math.PI/4;",
            "const yaw=G.camYaw,pitch=Math.PI/4;", marker="const yaw=G.camYaw")
    g = rep(g, """ let mx=0,mz=0,moving=false;
 const yaw=Math.PI/4;
 // Hướng màn hình -> thế giới isometric: lên = -x-z, phải = +x-z""",
            """ let mx=0,mz=0,moving=false;
 // Hướng màn hình -> thế giới theo góc camera tự xoay""",
            marker="theo góc camera tự xoay")
    g = rep(g, """if(ix||iy){G.dest=null;const len=Math.hypot(ix,iy);ix/=len;iy/=len;
   mx=(ix+iy)*Math.SQRT1_2;mz=(-ix+iy)*Math.SQRT1_2;moving=true;}""",
            """if(ix||iy){G.dest=null;const len=Math.hypot(ix,iy);ix/=len;iy/=len;
   const ang=Math.atan2(iy,ix);
   if(!G.lockDir||Math.abs(((ang-G.lockAng+Math.PI*3)%(Math.PI*2))-Math.PI)>0.6){
     const cy=G.camYaw;
     G.lockDir={x:Math.cos(cy)*ix+Math.sin(cy)*iy,z:-Math.sin(cy)*ix+Math.cos(cy)*iy};
     G.lockAng=ang;}
   mx=G.lockDir.x;mz=G.lockDir.z;moving=true;}""", marker="G.lockDir={x:Math.cos(cy)")
    g = rep(g, """ G.camX+=(p.x-G.camX)*Math.min(1,dt*5);G.camZ+=(p.z-G.camZ)*Math.min(1,dt*5);
 const cd=G.zoom,cp=Math.PI/4;
 camEntity.transform.setPosition(G.camX+Math.sin(yaw)*Math.cos(cp)*cd,
   Math.sin(cp)*cd,G.camZ+Math.cos(yaw)*Math.cos(cp)*cd);""",
            """ G.camX+=(p.x-G.camX)*Math.min(1,dt*5);G.camZ+=(p.z-G.camZ)*Math.min(1,dt*5);
 if(!moving)G.lockDir=null;
 if(moving||p.atkAnim>0||G.auto)G.camFollowT=2.5;else G.camFollowT=Math.max(0,G.camFollowT-dt);
 if(G.camFollowT>0&&!p.dead){const target=p.yaw+Math.PI;
   const d=((target-G.camYaw+Math.PI*3)%(Math.PI*2))-Math.PI;
   G.camYaw+=d*Math.min(1,(CB.rdt||dt)*2.4);}
 const cd=G.zoom,cp=Math.PI/4,yaw=G.camYaw;
 camEntity.transform.setPosition(G.camX+Math.sin(yaw)*Math.cos(cp)*cd,
   Math.sin(cp)*cd,G.camZ+Math.cos(yaw)*Math.cos(cp)*cd);""",
            marker="G.camFollowT=2.5")
    # nhân vật 12 phái ngũ hành từ newgame.html (lưu chung localStorage)
    if "/*__FACTION_CHAR__*/" not in g:
        g = g.replace("const G={time:0,", faction_js("SAVE") + "const G={time:0,", 1)
    g = rep(g, "hp:100,maxHp:100,mp:50,maxMp:50,",
            "hp:100+CHAR.faction.hp,maxHp:100+CHAR.faction.hp,"
            "mp:50+CHAR.faction.mp,maxMp:50+CHAR.faction.mp,",
            marker="hp:100+CHAR.faction.hp")
    g = rep(g, "xp:SAVE.xp||0,xpNext:60,speed:6.2,",
            "xp:SAVE.xp||0,xpNext:60,speed:6.2+CHAR.faction.speed,",
            marker="speed:6.2+CHAR.faction.speed")
    g = rep(g, "auto:false,atkBonus:0,",
            "auto:false,atkBonus:CHAR.faction.atk,", marker="atkBonus:CHAR.faction.atk")
    g = rep(g, "G.atkBonus=(G.shopAtk||0)+CB.equip.sword*8;",
            "G.atkBonus=CHAR.faction.atk+(G.shopAtk||0)+CB.equip.sword*8;",
            marker="atkBonus=CHAR.faction.atk+")
    g = rep(g, "playerRig=humanoid(e,mat(0.32,0.52,0.92),",
            "playerRig=humanoid(e,mat(CHAR.faction.rgb[0]*0.75,CHAR.faction.rgb[1]*0.75,"
            "CHAR.faction.rgb[2]*0.75),", marker="CHAR.faction.rgb[0]*0.75")
    g = rep(g, """G.playerLabel=makeLabel('Lv.<span id="plv">'+G.player.lv+'</span> Nguyễn Vũ""",
            """G.playerLabel=makeLabel('Lv.<span id="plv">'+G.player.lv+'</span> '+CHAR.name+
     ' <span style="color:#ffd76a">'+CHAR.faction.icon+' '+CHAR.faction.n+' · '+CHAR.faction.el+'</span><div class="php">'""",
            marker="CHAR.faction.icon")
    g = g.replace("+'</span>'<div class=\"php\">","+'</span><div class=\"php\">")
    _dup='{name:CHAR.name,gender:CHAR.gender,faction:CHAR.faction.id,element:CHAR.faction.el},'
    while _dup+_dup in g: g=g.replace(_dup+_dup,_dup)
    if _dup not in g:
        g = g.replace('try{localStorage.setItem("truong-an-save-v1",JSON.stringify(Object.assign(',
                      'try{localStorage.setItem("truong-an-save-v1",JSON.stringify(Object.assign('
                      '{name:CHAR.name,gender:CHAR.gender,faction:CHAR.faction.id,element:CHAR.faction.el},')
    if "btn-newgame" not in g:
        g = g.replace('$("btn-zones").onclick=',
          '$("btn-newgame").onclick=()=>{if(window.__navGo)window.__navGo("newgame.html","New Game");'
          'else location.href="newgame.html";};\n $("btn-zones").onclick=', 1)
    _cn='{const cn=$("charname");if(cn)cn.textContent=CHAR.name;const cf=$("charfaction");if(cf)cf.textContent=CHAR.faction.icon+" "+CHAR.faction.n+" · "+CHAR.faction.el;}'
    while _cn+_cn in g: g=g.replace(_cn+_cn,_cn)
    if _cn not in g:
        g = g.replace('G.ready=true;window.__gameReady=true;',
          '{const cn=$("charname");if(cn)cn.textContent=CHAR.name;'
          'const cf=$("charfaction");if(cf)cf.textContent=CHAR.faction.icon+" "+CHAR.faction.n+" · "+CHAR.faction.el;}'
          'G.ready=true;window.__gameReady=true;', 1)
    return g

# ================= ZONE (20 vùng) =================
ZONE_LOADING_CSS = r"""
#loading{flex-direction:column;gap:14px;background:linear-gradient(#241a3e,#0b1620)}
#loading h1{font-size:26px;color:#ffd76a}
#loadbar{width:min(80vw,340px);height:18px;background:#222;border:2px solid #c9a24b;border-radius:9px;overflow:hidden}
#loadfill{height:100%;width:0;background:linear-gradient(90deg,#d99a00,#ffe27a)}
#loadstep{font-size:14.5px;font-weight:800}
#loadcancel{padding:9px 26px;font-weight:900;border-radius:9px;border:2px solid #c9a24b;background:rgba(24,16,8,.9);color:#ffe9b0}
@media(max-width:560px){#bossbar{top:126px}}
"""

def patch_zone_shell(shell):
    if '#sk-aoe{right:92px}' not in shell:
        shell = shell.replace('</style>',
            '#sk-aoe{right:92px}\n'
            '@media(max-width:560px){#sk-aoe{right:80px}}\n</style>', 1)
    shell = re.sub(r'<script type="importmap">.*?</script>\n', '', shell, flags=re.S)
    shell = rep(shell, "</style>", COMMON_CSS + ZONE_LOADING_CSS + "</style>",
                marker="#bossbar{")
    shell = rep(shell, '<div id="toast"></div><div id="loading">Đang tải vùng luyện cấp...</div>',
        '<div id="toast"></div>\n' + BOSS_HTML +
        '<div id="loading"><h1>🗺️ Vùng Luyện Cấp</h1>'
        '<div>Galacean Engine 1.6.14 · isometric 45° · kiếm tím Nguyễn Vũ</div>'
        '<div id="loadbar"><div id="loadfill"></div></div>'
        '<div id="loadstep">Đang khởi tạo… 0%</div>'
        '<button id="loadcancel">Hủy nạp</button><div id="loaderror"></div></div>',
        marker='id="loaderror"')
    return add_nav(shell)

def patch_zone_game(g):
    g = strip_combat(g)
    g = g.replace('import { ZONES, zoneRange, bossLevel, loadSave, storeSave } from "./zone-data.js";\n', '')
    g = rep(g, "mobs:[], projs:[], fx:[], portalCd:3 };",
            "mobs:[], projs:[], fx:[], fakes:[], drops:[], portalCd:3 };", marker="fakes:[]")
    # hook kiểm chứng qua code thật
    g = rep(g, """window.__zone = { index:ZI, lvMin:LV_MIN, lvMax:LV_MAX, bossLv:BOSS_LV, get zoom(){return G.zoom;},
  get playerLv(){return P.lv;}, mobs:()=>G.mobs.map(m=>({name:m.name,lv:m.lv,boss:!!m.boss,hp:Math.ceil(m.hp),maxHp:m.maxHp})) };""",
        """window.__zone = { index:ZI, lvMin:LV_MIN, lvMax:LV_MAX, bossLv:BOSS_LV, get zoom(){return G.zoom;},
  get playerLv(){return P.lv;}, get ready(){return !!G.ready;},
  get player(){return {x:P.x,z:P.z,hp:Math.ceil(P.hp),lv:P.lv};},
  get auto(){return G.auto;}, get drops(){return G.drops.length;},
  fakes:()=>G.fakes.map(f=>f.name+" Lv."+f.lv),
  bossBar:()=>{const b=document.getElementById("bossbar");
    return {visible:b.style.display!=="none"&&b.style.display!=="",
      name:document.getElementById("bossname").textContent,
      text:document.getElementById("bosshptext").textContent};},
  teleport:(x,z)=>{P.x=x;P.z=z;G.camX=x;G.camZ=z;G.dest=null;},
  teleportToBoss:()=>{const b=G.mobs.find(m=>m.boss);if(b){P.x=b.x;P.z=b.z+3;G.camX=P.x;G.camZ=P.z;G.dest=null;}},
  teleportToMob:()=>{const m=G.mobs.find(m=>!m.boss&&!m.dead);if(m){P.x=m.x;P.z=m.z+1.6;G.camX=P.x;G.camZ=P.z;G.dest=null;}},
  doAttack:()=>doAttack(), gainExp:n=>gainExp(n),
  setAuto:on=>{G.auto=!!on;document.getElementById("btn-auto").classList.toggle("on",G.auto);},
  mobs:()=>G.mobs.map(m=>({name:m.name,lv:m.lv,boss:!!m.boss,hp:Math.ceil(m.hp),maxHp:m.maxHp})) };""",
        marker="teleportToBoss")
    # âm thanh synth + vật liệu trong suốt
    g = rep(g, "function mesh(parent,geo,material",
        r'''let audioCtx=null;
function beep(f,d=0.1,type="triangle",v=0.055,slide=0){ try{
  audioCtx=audioCtx||new (window.AudioContext||window.webkitAudioContext)();
  const o=audioCtx.createOscillator(),gn=audioCtx.createGain();o.type=type;o.frequency.value=f;
  if(slide)o.frequency.exponentialRampToValueAtTime(Math.max(40,f+slide),audioCtx.currentTime+d);
  gn.gain.setValueAtTime(v,audioCtx.currentTime);
  gn.gain.exponentialRampToValueAtTime(0.001,audioCtx.currentTime+d);
  o.connect(gn).connect(audioCtx.destination);o.start();o.stop(audioCtx.currentTime+d);}catch(e){} }
function matA(hex,alpha,emis=0){ const m=new PBRMaterial(engine); const c=hexColor(hex);
  m.baseColor=new Color(c.r,c.g,c.b,alpha); m.isTransparent=true; m.roughness=0.4;
  if(emis){ m.emissiveColor=c; m.emissiveIntensity=emis; } return m; }
function mesh(parent,geo,material''', marker="function matA")
    # ảnh nền vùng 1 nhúng data URI (file:// vẽ ảnh file vào canvas sẽ bị taint)
    g = rep(g, 'img.onerror=()=>{ procedural(g); finish(); }; img.src="../assets/canyon-camp.jpg"; }',
            'img.onerror=()=>{ procedural(g); finish(); };'
            ' if(window.__CANYON_IMG)img.src=window.__CANYON_IMG; else { procedural(g); finish(); } }',
            marker="__CANYON_IMG")
    # kiếm tím cho nhân vật chính
    g = rep(g, "function buildCharacter(bodyColor,scale=1,sword=true){",
            "function buildCharacter(bodyColor,scale=1,sword=true,purple=false){",
            marker="purple=false")
    g = rep(g, """  if(sword){ const sw=armR.createChild("sword"); sw.transform.setPosition(0,-0.9,0.1);
    box(sw,0.07,1.5,0.16,mat(0xc8d8f0,0.25,0.35),0,0.85,0);
    box(sw,0.34,0.09,0.3,mat(0xd8a83a),0,0.08,0); cyl(sw,0.05,0.05,0.34,mat(0x3a2a1c),0,-0.12,0,7); }""",
        """  if(sword){ const sw=armR.createChild("sword"); sw.transform.setPosition(0,-0.9,0.1);
    if(purple){ box(sw,0.08,1.6,0.18,mat(0x9a3aff,0.25,2.1),0,0.92,0);
      const tip=cone(sw,0.11,0.4,mat(0xc07aff,0.25,2.5),0,1.9,0,6); tip.transform.setScale(0.45,1,1);
      box(sw,0.03,1.55,0.06,mat(0xf2e2ff,0.2,2.6),0,0.92,0);
      box(sw,0.4,0.1,0.32,mat(0xd8a83a,0.35,0.8),0,0.08,0); }
    else{ box(sw,0.07,1.5,0.16,mat(0xc8d8f0,0.25,0.35),0,0.85,0);
      box(sw,0.34,0.09,0.3,mat(0xd8a83a),0,0.08,0); }
    cyl(sw,0.05,0.05,0.34,mat(0x3a2a1c),0,-0.12,0,7); }""",
        marker="if(purple)")
    g = rep(g, "const pc=buildCharacter(0x2c5a9c,1,true);",
            "const pc=buildCharacter(0x2c5a9c,1,true,true); spawnFakePlayers();",
            marker="spawnFakePlayers();")
    # người chơi giả lập
    g = rep(g, "function spawnMobs(){",
        r'''const FAKE_DEFS=[["TiểuLong",2,0x2e8a5a],["KiếmKhách",5,0xb84a3a],
 ["Triệu Phu Nhân",8,0x9a5ac8],["MộngDao",1,0xe08ab8],["VôDanh",12,0x3a5a9c]];
const FAKE_CHAT=["Ai đánh Boss cuối map không?","Kiếm tím phát sáng đẹp quá!",
 "Vừa lên cấp xong!","Cẩn thận quái Lv cao nhé!","Tổ đội luyện cấp nào!",
 "Nhặt đồ rớt phát sáng kìa!","Auto đánh quái tiện ghê!"];
function spawnFakePlayers(){
 for(let i=0;i<FAKE_DEFS.length;i++){ const [name,off,color]=FAKE_DEFS[i];
  const lv=Math.min(200,LV_MIN+off), x=-16+i*8, z=14-(i%3)*10;
  const c=buildCharacter(color,1,true,i%2===0); c.g.transform.setPosition(x,0,z);
  const el=document.createElement("div"); el.className="nlabel fake";
  el.innerHTML='<div class="bubble"></div>'+name+' <span style="color:#8dff6a">Lv.'+lv+'</span>';
  $("labels").appendChild(el);
  G.fakes.push({name,lv,x,z,yaw:0,ent:c.g,rig:c,label:el,bubble:el.querySelector(".bubble"),
    dest:null,wait:Math.random()*3,phase:Math.random()*9,chatCd:5+i*6,bubbleT:0}); } }
function updateFakes(dt){
 for(const f of G.fakes){ f.phase+=dt*10; let moving=false;
  if(f.wait>0)f.wait-=dt;
  else if(!f.dest)f.dest={x:(Math.random()-0.5)*64,z:-28+Math.random()*58};
  else{ const dx=f.dest.x-f.x,dz=f.dest.z-f.z,d=Math.hypot(dx,dz);
    if(d<0.5){ f.dest=null; f.wait=1+Math.random()*3.5; }
    else{ f.x+=dx/d*5.2*dt; f.z+=dz/d*5.2*dt; f.yaw=Math.atan2(dx,dz); moving=true; } }
  const sw=Math.sin(f.phase)*0.7*(moving?1:0.06);
  f.rig.legL.transform.setRotation(sw*57,0,0); f.rig.legR.transform.setRotation(-sw*57,0,0);
  f.rig.armL.transform.setRotation(-sw*46,0,6); f.rig.armR.transform.setRotation(sw*46,0,-6);
  f.ent.transform.setPosition(f.x,moving?Math.abs(Math.sin(f.phase))*0.11:0,f.z);
  f.ent.transform.setRotation(0,f.yaw*57.3,0);
  f.chatCd-=dt;
  if(f.chatCd<=0){ f.chatCd=13+Math.random()*16; f.bubbleT=3.6;
    f.bubble.textContent=FAKE_CHAT[Math.floor(Math.random()*FAKE_CHAT.length)];
    f.bubble.style.display="block"; }
  if(f.bubbleT>0){ f.bubbleT-=dt; if(f.bubbleT<=0)f.bubble.style.display="none"; }
  placeLabel(f.label,f.x,3.15,f.z); } }
function spawnMobs(){''', marker="function spawnFakePlayers")
    # cột sáng / LEVEL UP / boss bar / đồ rớt
    g = rep(g, "function gainExp(n){",
        r'''function pillarFx(x,z,color,life=1.8,r=1.2,h=10){
  const e=cyl(root,r,r*1.25,h,matA(color,0.34,1.6),x,h/2,z,18);
  G.fx.push({ent:e,life,pillar:true}); return e; }
function levelUpFx(){
  pillarFx(P.x,P.z,0xffd76a,2.0,1.3,11); ringFx(P.x,P.z,0xffe27a,4.4);
  const el=$("levelup"); $("levelup-lv").textContent="Nguyễn Vũ đạt Lv."+P.lv;
  el.classList.remove("show"); void el.offsetWidth; el.classList.add("show");
  [660,880,1100,1320].forEach((f,i)=>setTimeout(()=>beep(f,.22,"triangle",.075,180),i*130)); }
function refreshBossBar(m){ const bar=$("bossbar");
  if(!m||m.dead){ bar.style.display="none"; return; }
  bar.style.display="block";
  $("bossname").textContent="👑 "+m.name+" · Lv."+m.lv;
  $("bosshpfill").style.width=clamp(m.hp/m.maxHp*100,0,100)+"%";
  $("bosshptext").textContent=Math.max(0,Math.ceil(m.hp)).toLocaleString("vi-VN")+
    " / "+m.maxHp.toLocaleString("vi-VN"); }
function dropLoot(m){
  const coin=cyl(root,0.34,0.34,0.08,mat(0xffc83a,0.3,1.1),m.x,0.4,m.z,16);
  const glow=pillarFx(m.x,m.z,m.boss?0xc83aff:0xffd76a,99999,0.36,3.6);
  const ring=mesh(root,PrimitiveMesh.createTorus(engine,0.66,0.08,8,28),
    mat(m.boss?0xc83aff:0xffd76a,0.35,1.7),m.x,0.12,m.z);
  ring.transform.setRotation(90,0,0);
  G.drops.push({ent:coin,glow,ring,x:m.x,z:m.z,amount:m.gold,boss:!!m.boss,anim:Math.random()*6}); }
function gainExp(n){''', marker="function pillarFx")
    g = rep(g, 'toast(`🎉 Lên cấp ${P.lv}!`); ringFx(P.x,P.z,0xffe27a,3.4); }',
            'toast(`🎉 Lên cấp ${P.lv}!`); levelUpFx(); }')
    g = rep(g, "function hurtMob(m,dmg,crit=false){ if(m.dead)return; m.hp-=dmg;",
            "function hurtMob(m,dmg,crit=false){ if(m.dead)return; m.hp-=dmg;"
            " if(m.boss)refreshBossBar(m); beep(crit?210:300,.07,\"square\",.04,-120);",
            marker="if(m.boss)refreshBossBar")
    g = rep(g, """  if(m.hp<=0){ m.dead=0.001; P.gold+=m.gold;""",
        """  if(m.hp<=0){ m.dead=0.001; P.gold+=m.gold; dropLoot(m);
    if(m.boss){ refreshBossBar(null);
      toast("👑 Đã diệt Boss "+m.name+" Lv."+m.lv+"! Nhặt đồ rớt phát sáng nhé!"); }""")
    # vệt kiếm tím khi chém + kiếm khí tím
    g = rep(g, "function doAttack(){ if(P.atkCd>0||P.dead)return; P.atkCd=0.42; P.atkAnim=0.28;",
        r'''function slashFx(){ const fx=P.x+Math.sin(P.yaw)*1.6, fz=P.z+Math.cos(P.yaw)*1.6;
  for(const [r,rot,col] of [[1.35,65,0x9a3aff],[1.1,95,0xd8a8ff]]){
    const e=mesh(root,PrimitiveMesh.createTorus(engine,r,0.13,6,24,180),
      mat(col,0.3,2.2),fx,1.35,fz);
    e.transform.setRotation(0,P.yaw*57.3,rot);
    G.fx.push({ent:e,life:0.26,slash:true}); } }
function doAttack(){ if(P.atkCd>0||P.dead)return; P.atkCd=0.42; P.atkAnim=0.28; slashFx();
  beep(720,.09,"square",.04,-420);''', marker="function slashFx")
    g = rep(g, "const e=sph(root,0.34,mat(0x7ac2ff,0.3,1.8),P.x,1.5,P.z);",
            "const e=sph(root,0.38,mat(0x9a3aff,0.3,2.3),P.x,1.5,P.z);")
    g = rep(g, "ringFx(P.x,P.z,0x3aa0ff,5.2);",
            "ringFx(P.x,P.z,0x9a3aff,5.2); pillarFx(P.x,P.z,0x9a3aff,0.7,2.2,5);")
    # vòng lặp: fake, boss bar theo khoảng cách, đồ rớt, fx cột sáng/vệt kiếm
    g = rep(g, "  placeLabel($(\"plabel\"),P.x,3.1,P.z);",
            "  placeLabel($(\"plabel\"),P.x,3.1,P.z); updateFakes(dt);",
            marker="updateFakes(dt);")
    g = rep(g, "  for(let i=G.projs.length-1;i>=0;i--){",
        r'''  { const boss=G.mobs.find(m=>m.boss);
    if(boss&&!boss.dead&&dist(P.x,P.z,boss.x,boss.z)<19)refreshBossBar(boss);
    else if(boss&&boss.dead)refreshBossBar(null);
    else $("bossbar").style.display="none"; }
  for(let i=G.drops.length-1;i>=0;i--){ const dr=G.drops[i]; dr.anim+=dt*4;
    dr.ent.transform.setPosition(dr.x,0.4+Math.sin(dr.anim)*0.13,dr.z);
    dr.ent.transform.setRotation(70,dr.anim*90,0);
    const rs=1+Math.sin(dr.anim*2.2)*0.28; dr.ring.transform.setScale(rs,rs,rs);
    const gs=1+Math.sin(dr.anim*2.2)*0.2; dr.glow.transform.setScale(gs,1,gs);
    if(!P.dead&&dist(P.x,P.z,dr.x,dr.z)<1.4){
      P.gold+=dr.amount; dmgText(P.x,2.8,P.z,"+"+dr.amount+" vàng");
      toast("🪙 Nhặt "+dr.amount+" vàng"+(dr.boss?" từ Boss!":""));
      beep(1180,.12,"sine",.055,300);
      dr.ent.destroy(); dr.ring.destroy();
      const gi=G.fx.findIndex(f=>f.ent===dr.glow); if(gi>=0)G.fx.splice(gi,1);
      dr.glow.destroy(); G.drops.splice(i,1); saveNow(); refreshHud(); } }
  for(let i=G.projs.length-1;i>=0;i--){''', marker="dr.ring.transform.setScale")
    g = rep(g, "    if(f.ent&&f.grow){ const s=1+(0.45-f.life)*1.6; f.ent.transform.setScale(s,1,s); }",
        """    if(f.ent&&f.grow){ const s=1+(0.45-f.life)*1.6; f.ent.transform.setScale(s,1,s); }
    if(f.ent&&f.pillar){ const s=1+Math.sin(G.time*7)*0.13;
      f.ent.transform.setScale(s,1,s); f.ent.transform.setRotation(0,G.time*140,0); }
    if(f.ent&&f.slash){ const s=0.7+(0.26-f.life)*2.6; f.ent.transform.setScale(s,s,s); }""",
        marker="f.pillar")
    g = rep(g, '$("xp").textContent=`EXP ${P.xp}/${xpNext()}`; }',
            '$("xp").textContent=`EXP ${P.xp}/${xpNext()}`;'
            ' $("plabel").textContent=`Lv.${P.lv} Nguyễn Vũ`; }',
            marker='$("plabel").textContent')
    # boot: thanh tải % + lỗi tiếng Việt
    g = rep(g, """async function boot(){
  engine=await WebGLEngine.create({canvas:$("c")});""",
        """const loadStep=(p,t)=>{ const f=$("loadfill"),s=$("loadstep");
  if(f)f.style.width=p+"%"; if(s)s.textContent=t+" — "+p+"%"; };
async function boot(){
  loadStep(35,"Đang khởi tạo Galacean Engine");
  engine=await WebGLEngine.create({canvas:$("c")});
  loadStep(55,"Đang dựng vùng luyện cấp");""", marker="loadStep")
    g = rep(g, """  root.addComponent(Tick);
  engine.run();
  $("loading").style.display="none";""",
        """  loadStep(88,"Đang tạo quái, Boss và người chơi");
  root.addComponent(Tick);
  engine.run();
  loadStep(100,"Vào vùng luyện cấp thôi!");
  G.ready=true; window.__gameReady=true;
  setTimeout(()=>$("loading").style.display="none",250);""", marker="loadStep(100")
    g = rep(g, "function pillarFx(x,z,color,life=1.8,r=1.2,h=10){",
            "function pillarFx(x,z,color,life=1.8,r=1.2,h=10,alpha=0.34){")
    g = rep(g, "const e=cyl(root,r,r*1.25,h,matA(color,0.34,1.6),x,h/2,z,18);",
            "const e=cyl(root,r,r*1.25,h,matA(color,alpha,1.6),x,h/2,z,18);")
    g = rep(g, "pillarFx(m.x,m.z,m.boss?0xc83aff:0xffd76a,99999,0.36,3.6)",
            "pillarFx(m.x,m.z,m.boss?0xc83aff:0xffd76a,99999,0.48,3.8,0.55)")
    g = rep(g, 'boot().catch(err=>{ $("loading").innerHTML="Lỗi tải game: "+err.message; console.error(err); });',
        'boot().catch(err=>{ console.error(err);'
        ' if(window.__showLoadError)window.__showLoadError("Lỗi khởi tạo game (WebGL/engine): "+(err&&err.message||err));'
        ' else $("loadstep").textContent="Lỗi tải game: "+err.message; });')
    # cổng dịch chuyển: bước vào là chuyển thẳng sang trang đích
    g = rep(g, "if(dist(P.x,P.z,pt.x,pt.z)<2.2){ location.href=pt.href; return; }",
            "if(dist(P.x,P.z,pt.x,pt.z)<2.2){ G.portalCd=6;"
            " if(window.__navGo)window.__navGo(pt.href,\"cổng dịch chuyển\");"
            " else location.href=pt.href; return; }",
            marker='__navGo(pt.href')
    # ===== Combat Hồi Ức Thiên Tuyệt (combo/ultimate/né/boss AOE/...) =====
    g = rep(g, '$("sk-atk").onclick=doAttack;',
            COMBAT_JS + r"""
function applyEquip(){ P.atk=20+P.lv*7+CB.equip.sword*10;
  const maxHp=100+(P.lv-1)*45+CB.equip.armor*40, delta=maxHp-P.maxHp;
  P.maxHp=maxHp; P.hp=Math.min(P.maxHp,P.hp+Math.max(0,delta));
  P.speed=9.0+CB.equip.boots*0.45; }
function equipCost(kind){ return {sword:300,armor:250,boots:200}[kind]*(CB.equip[kind]+1); }
function powerNow(){ return 123+(P.lv-1)*37+CB.equip.sword*40+CB.equip.armor*6+CB.equip.boots*4; }
CB.init({ toast,
  reward:(gold,xp)=>{ P.gold+=gold; gainExp(xp); saveNow(); refreshHud(); },
  persist:()=>saveNow(),
  nearest:r=>nearest(r),
  ult:()=>{ P.atkAnim=0.6;
    ringFx(P.x,P.z,0xc83aff,9.5); ringFx(P.x,P.z,0xffd76a,6.5);
    pillarFx(P.x,P.z,0xc83aff,1.6,2.6,13,0.5);
    beep(180,.6,"sawtooth",.09,700);
    for(let i=0;i<22;i++){ const a=Math.random()*Math.PI*2,rr=1+Math.random()*7.5;
      const sx=P.x+Math.cos(a)*rr,sz=P.z+Math.sin(a)*rr;
      const sw=box(root,0.09,1.7,0.2,mat(0x9a3aff,0.25,2.3),sx,8+Math.random()*5,sz);
      sw.transform.setRotation(180,Math.random()*360,0);
      G.fx.push({ent:sw,life:0.85,vy:-15-Math.random()*5}); }
    toast("⚡ TUYỆT CHIÊU: VẠN KIẾM QUY TÔNG!");
    for(const m of[...G.mobs])if(!m.dead&&dist(P.x,P.z,m.x,m.z)<9.5)
      hurtMob(m,Math.round(P.atk*4.2*(0.9+Math.random()*0.3)),Math.random()<0.3);
    refreshHud(); },
  pos:()=>({x:P.x,z:P.z}),
  dodge:(dx,dz)=>{ P.x=clamp(P.x+(dx===null?Math.sin(P.yaw):dx)*6.5,-WORLD,WORLD);
    P.z=clamp(P.z+(dz===null?Math.cos(P.yaw):dz)*6.5,-WORLD,WORLD); G.dest=null;
    ringFx(P.x,P.z,0x7ac2ff,2); beep(900,.14,"sine",.05,500);
    toast("💨 Né! Bất tử trong 0,5 giây."); },
  dash:()=>{ const m=(CB.locked&&!CB.locked.dead)?CB.locked:nearest(13);
    if(!m){ toast("🗡️ Không có quái trong tầm lướt chém."); return false; }
    faceTo(m.x,m.z);
    P.x=m.x-Math.sin(P.yaw)*1.7; P.z=m.z-Math.cos(P.yaw)*1.7;
    P.atkAnim=0.32; slashFx(3); ringFx(P.x,P.z,0xc83aff,2.6);
    beep(1200,.14,"square",.05,-700);
    hurtMob(m,Math.round(P.atk*2.2),Math.random()<0.25);
    return true; },
  partyHit:()=>{ const m=nearest(17); if(!m||!G.fakes.length)return false;
    const f=G.fakes[Math.floor(Math.random()*G.fakes.length)];
    hurtMob(m,Math.round(P.atk*0.35),false);
    if(Math.random()<0.3)toast("🤝 "+f.name+" (tổ đội) hỗ trợ đánh "+m.name+"!");
    return true; },
  panelHtml:kind=>{
    if(kind==="equip")return "<p>Vàng: <b>"+P.gold+"</b> 🪙 · Lực chiến: <b>"+powerNow()+"</b></p>"+
      "<p>🗡️ Kiếm Tử Điện Lv."+CB.equip.sword+" (+"+(CB.equip.sword*10)+" sát thương) "+
      '<button data-act="up-sword">Nâng cấp '+equipCost("sword")+" vàng</button></p>"+
      "<p>🛡️ Áo Giáp Trường An Lv."+CB.equip.armor+" (+"+(CB.equip.armor*40)+" máu) "+
      '<button data-act="up-armor">Nâng cấp '+equipCost("armor")+" vàng</button></p>"+
      "<p>🥾 Giày Khinh Công Lv."+CB.equip.boots+" (tốc độ +"+(CB.equip.boots*0.45).toFixed(2)+") "+
      '<button data-act="up-boots">Nâng cấp '+equipCost("boots")+" vàng</button></p>"+
      "<p>Kỷ lục combo: x"+CB.best+" · Boss vùng này: "+Z.boss+" Lv."+BOSS_LV+"</p>";
    if(kind==="rank"){ const rows=[["VôDanh",Math.min(200,LV_MAX+12),powerNow()+900],
        ["Triệu Phu Nhân",Math.min(200,LV_MAX+8),powerNow()+620],
        ["KiếmKhách",Math.min(200,LV_MAX+5),powerNow()+380],
        ["TiểuLong",Math.min(200,LV_MAX+2),powerNow()+190],
        ["Nguyễn Vũ (bạn)",P.lv,powerNow()]].sort((a,b)=>b[2]-a[2]);
      return "<table><tr><th>#</th><th>Kiếm khách</th><th>Lv</th><th>Lực chiến</th></tr>"+
        rows.map((r,i)=>"<tr><td>"+(i+1)+"</td><td>"+r[0]+"</td><td>"+r[1]+"</td><td>"+r[2]+"</td></tr>").join("")+
        "</table><p>Bảng xếp hạng local tại "+Z.n+" (chưa online thật).</p>"; }
    const stages=[10,30,60,100,200];
    return "<p>📜 <b>Nhiệm vụ chuỗi diệt quái</b> — đã diệt tổng <b>"+CB.kills+"</b> quái.</p>"+
      stages.map((s,i)=>"<p>"+(i<CB.questStage?"✅":i===CB.questStage?"⬆️":"🔒")+
        " Diệt "+s+" quái — thưởng "+(200*(i+1))+" vàng, "+(150*(i+1))+" EXP"+
        (i===CB.questStage?" ("+Math.min(CB.kills,s)+"/"+s+")":"")+"</p>").join("")+
      "<p>🔥 Combo hiện tại x"+CB.combo+" · Kỷ lục x"+CB.best+" · Hạng "+CB.rank()+"</p>"; },
  panelAct:act=>{ if(!act.startsWith("up-"))return;
    const kind=act.slice(3), cost=equipCost(kind);
    if(P.gold<cost){ toast("Không đủ "+cost+" vàng để nâng cấp!"); return; }
    P.gold-=cost; CB.equip[kind]++; applyEquip(); saveNow(); refreshHud();
    toast("🎒 Nâng cấp trang bị thành công!"); beep(990,.2,"triangle",.06,330); },
}, save,{hideButtons:true});
applyEquip();
$("sk-atk").onclick=doAttack;""", marker="__COMBAT_MODULE__")
    g = rep(g, 'dmgText(m.x,2.6*m.scale,m.z,(crit?"💥":"")+"-"+dmg,crit?"crit":"");',
            'dmgText(m.x,2.6*m.scale,m.z,(crit?"💥":"")+"-"+dmg,crit?"crit":""); CB.hit(crit);',
            marker="CB.hit(crit)")
    g = rep(g, "if(m.hp<=0){ m.dead=0.001; P.gold+=m.gold; dropLoot(m);",
            "if(m.hp<=0){ m.dead=0.001; P.gold+=m.gold; dropLoot(m); CB.kill();",
            marker="CB.kill()")
    g = rep(g, "function hurtPlayer(d){ if(P.dead)return; P.hp-=d;",
            "function hurtPlayer(d){ if(P.dead)return;"
            " if(CB.invuln>0){ dmgText(P.x,3,P.z,\"NÉ!\",\"heal\"); return; } CB.hurt(); P.hp-=d;",
            marker="CB.invuln>0")
    g = rep(g, """function doAttack(){ if(P.atkCd>0||P.dead)return; P.atkCd=0.42; P.atkAnim=0.28; slashFx();
  beep(720,.09,"square",.04,-420);
  const m=nearest(4.2); if(m){ faceTo(m.x,m.z);
    const crit=Math.random()<0.18; hurtMob(m,Math.round(P.atk*(0.9+Math.random()*0.3)*(crit?1.8:1)),crit); } }""",
            """function doAttack(){ if(P.atkCd>0||P.dead)return;
  const ch=CB.chain(); P.atkCd=ch.cd; P.atkAnim=0.28; slashFx();
  beep(620+ch.step*130,.09,"square",.04,-420);
  if(ch.step===3)dmgText(P.x,3.2,P.z,"Đòn 4: Phá Kiếm!","crit");
  const m=(CB.locked&&!CB.locked.dead)?CB.locked:nearest(4.2);
  if(m){ faceTo(m.x,m.z);
    const crit=Math.random()<0.18;
    hurtMob(m,Math.round(P.atk*ch.mult*(0.9+Math.random()*0.3)*(crit?1.8:1)),crit); } }""",
            marker="CB.chain()")
    g = rep(g, "function saveNow(){ storeSave({lv:P.lv,xp:P.xp,gold:P.gold}); }",
            "function saveNow(){ storeSave(Object.assign({lv:P.lv,xp:P.xp,gold:P.gold},"
            "window.__combat?CB.saveExtra():{})); }",
            marker="CB.saveExtra()")
    g = rep(g, "P.maxHp=100+(P.lv-1)*45; P.maxMp=50+(P.lv-1)*12; P.atk=20+P.lv*7;",
            "P.maxHp=100+(P.lv-1)*45+CB.equip.armor*40; P.maxMp=50+(P.lv-1)*12;"
            " P.atk=20+P.lv*7+CB.equip.sword*10;")
    g = rep(g, "function update(dt){ G.time+=dt; G.portalCd=Math.max(0,G.portalCd-dt);",
            "function update(dt){ dt=CB.tick(dt); G.time+=dt; G.portalCd=Math.max(0,G.portalCd-dt);",
            marker="dt=CB.tick(dt)")
    g = rep(g, "if(moving&&!P.dead){ P.x=clamp(P.x+mx*P.speed*dt,-WORLD,WORLD);",
            "if(moving&&!P.dead){ P.x=clamp(P.x+mx*P.speed*CB.speedMul()*dt,-WORLD,WORLD);",
            marker="CB.speedMul()")
    g = rep(g, "P.z=clamp(P.z+mz*P.speed*dt,-WORLD,WORLD); P.yaw=Math.atan2(mx,mz); }",
            "P.z=clamp(P.z+mz*P.speed*CB.speedMul()*dt,-WORLD,WORLD); P.yaw=Math.atan2(mx,mz); }")
    g = rep(g, "playerEnt.transform.setPosition(P.x,moving?Math.abs(Math.sin(G.time*11))*0.12:0,P.z);",
            "playerEnt.transform.setPosition(P.x,(moving?Math.abs(Math.sin(G.time*11))*0.12:0)+CB.jumpY(),P.z);",
            marker="CB.jumpY()")
    g = rep(g, "aoeCd:4});", "aoeCd:1.2});")
    g = rep(g, "P.atkCd=Math.max(0,P.atkCd-dt);",
            "P.atkCd=Math.max(0,P.atkCd-(CB.rdt||dt));", marker="CB.rdt||dt")
    g = g.replace('setTimeout(()=>$("loading").style.display="none",250);',
                  '$("loading").style.display="none";')
    # vệt kiếm khác nhau từng nhịp combo + hiệu ứng rơi (kiếm tuyệt chiêu)
    g = rep(g, "function slashFx(){", "function slashFx(step=0){",
            marker="function slashFx(step")
    g = rep(g, "for(const [r,rot,col] of [[1.35,65,0x9a3aff],[1.1,95,0xd8a8ff]]){",
            "for(const [r,rot,col] of [[1.3+step*0.16,65+step*28,0x9a3aff],"
            "[1.05+step*0.12,95-step*22,0xd8a8ff]]){", marker="65+step*28")
    g = rep(g, "const ch=CB.chain(); P.atkCd=ch.cd; P.atkAnim=0.28; slashFx();",
            "const ch=CB.chain(); P.atkCd=ch.cd; P.atkAnim=0.28; slashFx(ch.step);"
            " if(ch.step===3)ringFx(P.x,P.z,0xc83aff,3.4);", marker="slashFx(ch.step)")
    g = rep(g, "if(f.ent&&f.grow){ const s=1+(0.45-f.life)*1.6; f.ent.transform.setScale(s,1,s); }",
            "if(f.ent&&f.grow){ const s=1+(0.45-f.life)*1.6; f.ent.transform.setScale(s,1,s); }"
            " if(f.ent&&f.vy){ const pp=f.ent.transform.position;"
            " f.ent.transform.setPosition(pp.x,Math.max(0.15,pp.y+f.vy*dt),pp.z); }",
            marker="f.vy*dt")
    # quái wind-up cảnh báo + boss AOE vòng đỏ né được (thay AOE tức thời cũ)
    g = rep(g, """      else{ m.yaw=Math.atan2(P.x-m.x,P.z-m.z); m.atkCd-=dt;
        if(m.atkCd<=0){ m.atkCd=1.15; hurtPlayer(m.dmg); } }
      if(m.boss){ m.aoeCd-=dt; if(m.aoeCd<=0&&d<9){ m.aoeCd=5;
        ringFx(m.x,m.z,0xff3a3a,7); toast(`🔥 ${m.name} tung AOE!`);
        if(dist(P.x,P.z,m.x,m.z)<7)hurtPlayer(Math.round(m.dmg*1.6)); } }""",
            """      else{ m.yaw=Math.atan2(P.x-m.x,P.z-m.z); m.atkCd-=dt;
        if(m.windup>0){ m.windup-=dt;
          if(m.windup<=0&&dist(P.x,P.z,m.x,m.z)<3.2)hurtPlayer(m.dmg); }
        else if(m.atkCd<=0){ m.atkCd=1.15; m.windup=0.55;
          dmgText(m.x,3.4*m.scale,m.z,"⚠️","crit"); } }
      if(m.boss){ m.aoeCd-=dt; if(m.aoeCd<=0&&d<16){ m.aoeCd=6;
        const tx=P.x,tz=P.z;
        toast(`🔥 ${m.name} tung AOE vòng đỏ — NÉ ngay!`);
        CB.telegraph(tx,tz,5.2,1.6,Math.round(m.dmg*1.9),
          t=>ringFx(t.x,t.z,0xff3a3a,t.r),
          t=>{ ringFx(t.x,t.z,0xff6a3a,t.r+1); pillarFx(t.x,t.z,0xff5a3a,0.8,2,7,0.5);
            if(dist(P.x,P.z,t.x,t.z)<t.r)hurtPlayer(t.dmg);
            else toast("💨 Né thành công AOE của Boss!"); }); } }""",
            marker="m.windup")
    g = g.replace("G.camYaw+=d*Math.min(1,dt*2.2);","G.camYaw+=d*Math.min(1,(CB.rdt||dt)*2.4);")
    # camera tự xoay sau lưng nhân vật (mặc định bật, đồng bộ map chính)
    g = rep(g, "zoom:68, zoomTarget:68, camX:0, camZ:20,",
            "zoom:68, zoomTarget:68, camX:0, camZ:20, camYaw:Math.PI/4, camFollowT:0,"
            " lockDir:null, lockAng:0,", marker="camYaw:Math.PI/4")
    g = rep(g, "get playerLv(){return P.lv;}, get ready(){return !!G.ready;},",
            "get playerLv(){return P.lv;}, get ready(){return !!G.ready;},"
            " get camYaw(){return G.camYaw;}, get playerYaw(){return P.yaw;},",
            marker="get camYaw()")
    g = rep(g, """  if(ix||iy){ G.dest=null; const l=Math.hypot(ix,iy); ix/=l; iy/=l;
    mx=(ix+iy)*Math.SQRT1_2; mz=(-ix+iy)*Math.SQRT1_2; moving=true; }""",
            """  if(ix||iy){ G.dest=null; const l=Math.hypot(ix,iy); ix/=l; iy/=l;
    const ang=Math.atan2(iy,ix);
    if(!G.lockDir||Math.abs(((ang-G.lockAng+Math.PI*3)%(Math.PI*2))-Math.PI)>0.6){
      const cy=G.camYaw;
      G.lockDir={x:Math.cos(cy)*ix+Math.sin(cy)*iy,z:-Math.sin(cy)*ix+Math.cos(cy)*iy};
      G.lockAng=ang; }
    mx=G.lockDir.x; mz=G.lockDir.z; moving=true; }""", marker="G.lockDir={x:Math.cos(cy)")
    g = rep(g, """  G.camX+=(P.x-G.camX)*Math.min(1,dt*4.5); G.camZ+=(P.z-G.camZ)*Math.min(1,dt*4.5);
  const cd=G.zoom, cp=Math.PI/4, yaw=Math.PI/4;""",
            """  G.camX+=(P.x-G.camX)*Math.min(1,dt*4.5); G.camZ+=(P.z-G.camZ)*Math.min(1,dt*4.5);
  if(!moving)G.lockDir=null;
  if(moving||P.atkAnim>0||G.auto)G.camFollowT=2.5; else G.camFollowT=Math.max(0,G.camFollowT-dt);
  if(G.camFollowT>0&&!P.dead){ const target=P.yaw+Math.PI;
    const d=((target-G.camYaw+Math.PI*3)%(Math.PI*2))-Math.PI;
    G.camYaw+=d*Math.min(1,(CB.rdt||dt)*2.4); }
  const cd=G.zoom, cp=Math.PI/4, yaw=G.camYaw;""", marker="G.camFollowT=2.5")
    if "/*__FACTION_CHAR__*/" not in g:
        g = g.replace("const P = {", faction_js("save") + "const P = {", 1)
    g = rep(g, "maxHp:100+(save.lv-1)*45, maxMp:50+(save.lv-1)*12, atk:20+save.lv*7, speed:9.0,",
            "maxHp:100+(save.lv-1)*45+CHAR.faction.hp, maxMp:50+(save.lv-1)*12+CHAR.faction.mp,"
            " atk:20+save.lv*7+CHAR.faction.atk, speed:9.0+CHAR.faction.speed,",
            marker="CHAR.faction.hp, maxMp")
    g = rep(g, "function applyEquip(){ P.atk=20+P.lv*7+CB.equip.sword*10;",
            "function applyEquip(){ P.atk=20+P.lv*7+CHAR.faction.atk+CB.equip.sword*10;",
            marker="P.atk=20+P.lv*7+CHAR.faction.atk")
    g = rep(g, "const maxHp=100+(P.lv-1)*45+CB.equip.armor*40,",
            "const maxHp=100+(P.lv-1)*45+CHAR.faction.hp+CB.equip.armor*40,",
            marker="45+CHAR.faction.hp+CB.equip")
    g = rep(g, "P.maxHp=100+(P.lv-1)*45+CB.equip.armor*40; P.maxMp=50+(P.lv-1)*12;"
               " P.atk=20+P.lv*7+CB.equip.sword*10;",
            "P.maxHp=100+(P.lv-1)*45+CHAR.faction.hp+CB.equip.armor*40;"
            " P.maxMp=50+(P.lv-1)*12+CHAR.faction.mp;"
            " P.atk=20+P.lv*7+CHAR.faction.atk+CB.equip.sword*10;",
            marker="12+CHAR.faction.mp")
    g = rep(g, "const pc=buildCharacter(0x2c5a9c,1,true,true);",
            "const pc=buildCharacter(parseInt(CHAR.faction.color.slice(1),16),1,true,true);",
            marker="CHAR.faction.color.slice(1)")
    g = g.replace('$("lvname").textContent=`Lv.${P.lv} Nguyễn Vũ`;',
                  '$("lvname").textContent=`Lv.${P.lv} ${CHAR.name} ${CHAR.faction.icon} ${CHAR.faction.n} · ${CHAR.faction.el}`;')
    g = g.replace('$("plabel").textContent=`Lv.${P.lv} Nguyễn Vũ`;',
                  '$("plabel").textContent=`Lv.${P.lv} ${CHAR.name} · ${CHAR.faction.n}`;')
    g = rep(g, "function saveNow(){ storeSave(Object.assign({lv:P.lv,xp:P.xp,gold:P.gold},",
            "function saveNow(){ storeSave(Object.assign({name:CHAR.name,gender:CHAR.gender,"
            "faction:CHAR.faction.id,element:CHAR.faction.el,lv:P.lv,xp:P.xp,gold:P.gold},",
            marker="faction:CHAR.faction.id,element")
    return g

# ================= MÀU ĐẬM + SHADER NORMAL SẮC NÉT =================
def patch_color_index(g):
    if "__COLOR_SHADER__" in g:
        return g
    # 1) vivid(): tăng bão hòa + tương phản mọi vật liệu màu phẳng
    g = rep(g, """function mat(r,g,b,rough=0.85,metal=0,emis=null){const k=[r,g,b,rough,metal,emis].join(",");
 if(MATS[k])return MATS[k];const m=new PBRMaterial(engine);m.baseColor=new Color(r,g,b,1);""",
    """/*__COLOR_SHADER__*/function vivid(r,g,b){const mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2,s=1.55;
 const f=v=>{let x=l+(v-l)*s;x=(x-0.5)*1.14+0.5;return Math.max(0,Math.min(1.15,x));};
 return [f(r),f(g),f(b)];}
function mat(r,g,b,rough=0.85,metal=0,emis=null){const k=[r,g,b,rough,metal,emis].join(",");
 if(MATS[k])return MATS[k];const m=new PBRMaterial(engine);const v=vivid(r,g,b);
 m.baseColor=new Color(v[0],v[1],v[2],1);""")
    g = rep(g, "function matA(r,g2,b,alpha,emis){const m=new PBRMaterial(engine);m.baseColor=new Color(r,g2,b,alpha);",
            "function matA(r,g2,b,alpha,emis){const m=new PBRMaterial(engine);const v=vivid(r,g2,b);m.baseColor=new Color(v[0],v[1],v[2],alpha);")
    # 2) canvasTex: anisotropy 8 cho bề mặt sắc nét khi nhìn chếch; thêm normalTex Sobel
    g = rep(g, """ t.wrapModeU=TextureWrapMode.Repeat;t.wrapModeV=TextureWrapMode.Repeat;
 t.filterMode=TextureFilterMode.Trilinear;return t;}""",
    """ t.wrapModeU=TextureWrapMode.Repeat;t.wrapModeV=TextureWrapMode.Repeat;
 t.filterMode=TextureFilterMode.Trilinear;t.anisoLevel=8;return t;}
function normalTex(w,h,draw,strength=2.4){const c=document.createElement("canvas");c.width=w;c.height=h;
 const g=c.getContext("2d");draw(g,w,h);
 const src=g.getImageData(0,0,w,h).data,out=g.createImageData(w,h);
 const H=(x,y)=>src[(((y+h)%h)*w+((x+w)%w))*4]/255;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const dx=(H(x-1,y)-H(x+1,y))*strength,dy=(H(x,y-1)-H(x,y+1))*strength;
  const inv=1/Math.hypot(dx,dy,1),i=(y*w+x)*4;
  out.data[i]=(dx*inv*0.5+0.5)*255;out.data[i+1]=(dy*inv*0.5+0.5)*255;
  out.data[i+2]=(inv*0.5+0.5)*255;out.data[i+3]=255;}
 g.putImageData(out,0,0);
 const t=new Texture2D(engine,w,h,TextureFormat.R8G8B8A8,true,false);
 t.setImageSource(c);t.generateMipmaps();
 t.wrapModeU=TextureWrapMode.Repeat;t.wrapModeV=TextureWrapMode.Repeat;
 t.filterMode=TextureFilterMode.Trilinear;t.anisoLevel=8;return t;}""")
    # 3) texMat gắn normal map đi kèm texture màu
    g = rep(g, """function texMat(tex,tileX=1,tileY=1,rough=0.92){const m=new PBRMaterial(engine);
 m.baseTexture=tex;m.tilingOffset=new Vector4(tileX,tileY,0,0);m.roughness=rough;m.metallic=0;return m;}""",
    """function texMat(tex,tileX=1,tileY=1,rough=0.92){const m=new PBRMaterial(engine);
 m.baseTexture=tex;m.tilingOffset=new Vector4(tileX,tileY,0,0);m.roughness=rough;m.metallic=0;
 if(tex.__n){m.normalTexture=tex.__n;m.normalTextureIntensity=tex.__ni||1.45;}return m;}""")
    # 4) makeTextures: 512px, màu đậm ấm + normal map đá/ngói/gỗ/tường
    new_tex = r'''function makeTextures(){
 let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
 const speckle=(g,w,h,n,cols,aMax,sMax)=>{for(let i=0;i<n;i++){
   g.fillStyle=cols[(rnd()*cols.length)|0];g.globalAlpha=0.12+rnd()*aMax;
   g.fillRect(rnd()*w,rnd()*h,1+rnd()*sMax,1+rnd()*sMax*0.6);}g.globalAlpha=1;};
 // --- Sân/đường đá: ô đá ấm đậm, mạch sâu ---
 TEX.stone=canvasTex(512,512,(g,w,h)=>{g.fillStyle="#4c4234";g.fillRect(0,0,w,h);
  const cols=["#b39a72","#a98f68","#bda27a","#9d8663","#b1966e","#a38a64"];
  for(let y=0;y<4;y++)for(let x=0;x<4;x++){g.fillStyle=cols[(x*3+y*7)%6];
   g.fillRect(x*128+4,y*128+4,120,120);
   const gr=g.createLinearGradient(x*128,y*128,x*128+128,y*128+128);
   gr.addColorStop(0,"rgba(255,240,210,.20)");gr.addColorStop(1,"rgba(60,40,20,.22)");
   g.fillStyle=gr;g.fillRect(x*128+4,y*128+4,120,120);}
  speckle(g,w,h,3200,["#8a7350","#cbb287","#6e5a3e","#e2cda0"],0.35,5);
  g.strokeStyle="#3d3325";g.lineWidth=7;
  for(let i=0;i<=4;i++){g.beginPath();g.moveTo(i*128,0);g.lineTo(i*128,h);g.stroke();
   g.beginPath();g.moveTo(0,i*128);g.lineTo(w,i*128);g.stroke();}
  g.strokeStyle="rgba(255,244,214,.5)";g.lineWidth=2;
  for(let i=0;i<=4;i++){g.beginPath();g.moveTo(i*128+5,0);g.lineTo(i*128+5,h);g.stroke();
   g.beginPath();g.moveTo(0,i*128+5);g.lineTo(w,i*128+5);g.stroke();}
  g.fillStyle="rgba(74,116,44,.5)";
  for(let i=0;i<70;i++)g.fillRect(rnd()*w,rnd()*h,10,4);});
 TEX.stone.__n=normalTex(512,512,(g,w,h)=>{g.fillStyle="#202020";g.fillRect(0,0,w,h);
  for(let y=0;y<4;y++)for(let x=0;x<4;x++){
   const v=170+((x*37+y*53)%50);g.fillStyle=`rgb(${v},${v},${v})`;
   g.fillRect(x*128+5,y*128+5,118,118);}
  speckle(g,w,h,2600,["#8a8a8a","#d8d8d8","#5a5a5a"],0.5,6);},3.2);
 TEX.stone.__ni=1.6;
 // --- Mái ngói đen sâu, gờ ngói rõ ---
 TEX.roof=canvasTex(512,512,(g,w,h)=>{g.fillStyle="#14181f";g.fillRect(0,0,w,h);
  for(let y=0;y<8;y++){for(let x=0;x<8;x++){
   const gr=g.createLinearGradient(x*64,0,x*64+64,0);
   gr.addColorStop(0,"#0d1015");gr.addColorStop(.32,"#39424f");gr.addColorStop(.5,"#525e6e");
   gr.addColorStop(.68,"#2b323d");gr.addColorStop(1,"#0b0e13");
   g.fillStyle=gr;g.fillRect(x*64+1,y*64,62,64);}
   const gr2=g.createLinearGradient(0,y*64,0,y*64+64);
   gr2.addColorStop(0,"rgba(0,0,0,.55)");gr2.addColorStop(.25,"rgba(0,0,0,0)");
   gr2.addColorStop(1,"rgba(0,0,0,.65)");g.fillStyle=gr2;g.fillRect(0,y*64,w,64);
   g.fillStyle="rgba(190,215,255,.28)";g.fillRect(0,y*64+3,w,3);}
  speckle(g,w,h,900,["#5a6a7d","#1c222b"],0.3,4);});
 TEX.roof.__n=normalTex(512,512,(g,w,h)=>{g.fillStyle="#404040";g.fillRect(0,0,w,h);
  for(let y=0;y<8;y++)for(let x=0;x<8;x++){
   const gr=g.createLinearGradient(x*64,0,x*64+64,0);
   gr.addColorStop(0,"#101010");gr.addColorStop(.5,"#f0f0f0");gr.addColorStop(1,"#101010");
   g.fillStyle=gr;g.fillRect(x*64,y*64,64,64);}
  g.fillStyle="#000";for(let y=0;y<=8;y++)g.fillRect(0,y*64-3,w,6);},3.6);
 TEX.roof.__ni=1.7;
 // --- Gỗ nâu đậm vân sâu ---
 TEX.wood=canvasTex(512,512,(g,w,h)=>{g.fillStyle="#6e3d17";g.fillRect(0,0,w,h);
  for(let p=0;p<4;p++){const gr=g.createLinearGradient(0,p*128,0,p*128+128);
   gr.addColorStop(0,"#8a5222");gr.addColorStop(.5,"#74431a");gr.addColorStop(1,"#5c3411");
   g.fillStyle=gr;g.fillRect(0,p*128,w,128);}
  for(let i=0;i<90;i++){g.strokeStyle=`rgba(38,20,6,${.3+rnd()*.45})`;
   g.lineWidth=1.5+rnd()*2.5;g.beginPath();const y=rnd()*h;
   g.moveTo(0,y);g.bezierCurveTo(w*.3,y+8*(rnd()-.5),w*.6,y+8*(rnd()-.5),w,y+5*(rnd()-.5));g.stroke();}
  for(let i=0;i<40;i++){g.strokeStyle=`rgba(255,196,120,${.14+rnd()*.2})`;g.lineWidth=2;
   g.beginPath();const y=rnd()*h;g.moveTo(0,y);g.lineTo(w,y+6*(rnd()-.5));g.stroke();}
  for(let i=0;i<7;i++){const x=rnd()*w,y=rnd()*h;
   g.strokeStyle="rgba(30,16,4,.8)";g.lineWidth=3;
   g.beginPath();g.ellipse(x,y,10+rnd()*8,6+rnd()*5,0,0,7);g.stroke();}
  g.fillStyle="#2e1a07";for(let i=0;i<=4;i++)g.fillRect(0,i*128-3,w,6);});
 TEX.wood.__n=normalTex(512,512,(g,w,h)=>{g.fillStyle="#9a9a9a";g.fillRect(0,0,w,h);
  for(let i=0;i<110;i++){g.strokeStyle=`rgba(40,40,40,${.35+rnd()*.4})`;
   g.lineWidth=1.5+rnd()*2.5;g.beginPath();const y=rnd()*h;
   g.moveTo(0,y);g.bezierCurveTo(w*.3,y+8*(rnd()-.5),w*.6,y+8*(rnd()-.5),w,y+5*(rnd()-.5));g.stroke();}
  g.fillStyle="#000";for(let i=0;i<=4;i++)g.fillRect(0,i*128-3,w,6);},2.6);
 TEX.wood.__ni=1.4;
 // --- Tường vữa ấm + gạch mờ ---
 TEX.wall=canvasTex(512,512,(g,w,h)=>{g.fillStyle="#e9cf9e";g.fillRect(0,0,w,h);
  for(let y=0;y<8;y++)for(let x=0;x<4;x++){
   const off=(y%2)*64;g.fillStyle=["#eed3a4","#e4c48d","#f2d9ac","#dfbd84"][(x+y*3)%4];
   g.fillRect(((x*128+off)%w)+3,y*64+3,122,58);
   if(x===3&&off)g.fillRect(-61,y*64+3,122,58);}
  speckle(g,w,h,2200,["#c9a468","#f7e3b8","#b28c52"],0.3,5);
  g.strokeStyle="rgba(122,88,44,.75)";g.lineWidth=4;
  for(let i=0;i<=8;i++){g.beginPath();g.moveTo(0,i*64);g.lineTo(w,i*64);g.stroke();}
  for(let y=0;y<8;y++){const off=(y%2)*64;
   for(let x=0;x<=4;x++){g.beginPath();g.moveTo((x*128+off)%w,y*64);
    g.lineTo((x*128+off)%w,y*64+64);g.stroke();}}
  g.fillStyle="rgba(150,104,52,.20)";
  for(let i=0;i<26;i++)g.fillRect(rnd()*w,rnd()*h,26+rnd()*40,7);});
 TEX.wall.__n=normalTex(512,512,(g,w,h)=>{g.fillStyle="#b4b4b4";g.fillRect(0,0,w,h);
  speckle(g,w,h,2000,["#8f8f8f","#d2d2d2"],0.45,5);
  g.strokeStyle="#1a1a1a";g.lineWidth=5;
  for(let i=0;i<=8;i++){g.beginPath();g.moveTo(0,i*64);g.lineTo(w,i*64);g.stroke();}
  for(let y=0;y<8;y++){const off=(y%2)*64;
   for(let x=0;x<=4;x++){g.beginPath();g.moveTo((x*128+off)%w,y*64);
    g.lineTo((x*128+off)%w,y*64+64);g.stroke();}}},2.4);
 TEX.wall.__ni=1.3;
}
'''
    g2, n = re.subn(r"function makeTextures\(\)\{.*?\n\}\nfunction signMat",
                    new_tex + "function signMat", g, count=1, flags=re.S)
    assert n == 1, "makeTextures not found"
    g = g2
    # 5) Ánh sáng: trời xanh sâu, nắng ấm mạnh, bóng sâu + shadow map nét
    g = rep(g, "scene.background.solidColor=new Color(0.62,0.78,0.92,1);",
            "scene.background.solidColor=new Color(0.30,0.58,0.94,1);")
    g = rep(g, "scene.shadowResolution=ShadowResolution.Low;",
            "scene.shadowResolution=ShadowResolution.High;")
    g = rep(g, "dl.color=new Color(1.06,1.0,0.88,1);dl.shadowType=ShadowType.SoftHigh;dl.shadowStrength=0.48;",
            "dl.color=new Color(1.24,1.05,0.84,1);dl.intensity=1.28;dl.shadowType=ShadowType.SoftHigh;dl.shadowStrength=0.68;")
    g = rep(g, "scene.ambientLight.diffuseSolidColor=new Color(0.66,0.73,0.8,1);scene.ambientLight.diffuseIntensity=0.74;",
            "scene.ambientLight.diffuseSolidColor=new Color(0.52,0.64,0.84,1);scene.ambientLight.diffuseIntensity=0.60;scene.ambientLight.specularIntensity=0.55;")
    return g

def patch_color_zone(g):
    if "__GROUND_V2__" in g:
        return g
    # màu đậm (chỉ áp khi chưa có)
    if "__COLOR_SHADER_ZONE__" not in g:
        g = rep(g, "const hexColor=h=>new Color(((h>>16)&255)/255,((h>>8)&255)/255,(h&255)/255,1);",
        """/*__COLOR_SHADER_ZONE__*/const hexColor=h=>{let r=((h>>16)&255)/255,gg=((h>>8)&255)/255,b=(h&255)/255;
 const mx=Math.max(r,gg,b),mn=Math.min(r,gg,b),l=(mx+mn)/2;
 const f=v=>Math.max(0,Math.min(1.15,(l+(v-l)*1.5-0.5)*1.13+0.5));
 return new Color(f(r),f(gg),f(b),1);};""")
        g = rep(g, "scene.ambientLight.diffuseSolidColor=new Color(0.75,0.78,0.82,1);",
                "scene.ambientLight.diffuseSolidColor=new Color(0.58,0.66,0.84,1);")
        g = rep(g, "scene.ambientLight.diffuseIntensity=1.15; scene.ambientLight.specularIntensity=0.5;",
                "scene.ambientLight.diffuseIntensity=0.82; scene.ambientLight.specularIntensity=0.55;")
        g = rep(g, "dl.intensity=1.5;", "dl.intensity=1.85; dl.color=new Color(1.22,1.04,0.84,1);")
    # import thêm Vector4/TextureWrapMode/FogMode cho nền đất
    g = rep(g, "BackgroundMode, Texture2D, TextureFormat }",
               "BackgroundMode, Texture2D, TextureFormat, Vector4, TextureWrapMode, FogMode }",
               marker="Vector4, TextureWrapMode, FogMode")
    # ===== NỀN ĐẤT V2: texture 2048 tileable, lặp 10x10, normal mượt nhẹ,
    # anisotropy 16, canyon đúng tỉ lệ + mờ mép, đất ngoài + fog phủ chân trời =====
    ground_js = """/*__GROUND_V2__*/
function groundTexture(){ return new Promise(res=>{
  const S=2048, c=document.createElement("canvas"); c.width=c.height=S;
  const g=c.getContext("2d");
  const finish=tile=>{ const t=new Texture2D(engine,S,S,TextureFormat.R8G8B8A8,true,true);
    t.setImageSource(c); t.generateMipmaps(); t.anisoLevel=16;
    t.wrapModeU=TextureWrapMode.Repeat; t.wrapModeV=TextureWrapMode.Repeat; t.__tile=tile;
    try{ const hs=256, hc=document.createElement("canvas"); hc.width=hc.height=hs;
      const hg=hc.getContext("2d"); hg.drawImage(c,0,0,hs,hs);
      hg.filter="blur(2px)"; hg.drawImage(hc,0,0); hg.filter="none";
      const src=hg.getImageData(0,0,hs,hs).data;
      const nc=document.createElement("canvas"); nc.width=nc.height=512;
      const ng=nc.getContext("2d"), out=ng.createImageData(512,512);
      const H=(x,y)=>{ x=((x%hs)+hs)%hs; y=((y%hs)+hs)%hs;
        const i=(y*hs+x)*4; return (src[i]*0.4+src[i+1]*0.45+src[i+2]*0.15)/255; };
      for(let y=0;y<512;y++)for(let x=0;x<512;x++){ const hx=x/2, hy=y/2;
        const dx=(H(hx-1,hy)-H(hx+1,hy))*1.05, dy=(H(hx,hy-1)-H(hx,hy+1))*1.05;
        const inv=1/Math.hypot(dx,dy,1), i=(y*512+x)*4;
        out.data[i]=(dx*inv*0.5+0.5)*255; out.data[i+1]=(dy*inv*0.5+0.5)*255;
        out.data[i+2]=(inv*0.5+0.5)*255; out.data[i+3]=255; }
      ng.putImageData(out,0,0);
      const nt=new Texture2D(engine,512,512,TextureFormat.R8G8B8A8,true,false);
      nt.setImageSource(nc); nt.generateMipmaps(); nt.anisoLevel=16;
      nt.wrapModeU=TextureWrapMode.Repeat; nt.wrapModeV=TextureWrapMode.Repeat; t.__n=nt;
    }catch(e){}
    res(t); };
  const blob=(x,y,rx,ry,col,a)=>{ g.fillStyle=col; g.globalAlpha=a;
    for(const ox of [-S,0,S])for(const oy of [-S,0,S]){
      g.beginPath(); g.ellipse(x+ox,y+oy,rx,ry,rnd()*3,0,7); g.fill(); } };
  function procedural(){ const cols=Z.ground;
    g.globalAlpha=1; g.fillStyle=cols[0]; g.fillRect(0,0,S,S);
    for(let i=0;i<420;i++) blob(rnd()*S,rnd()*S,90+rnd()*280,50+rnd()*160,cols[i%3],0.10+rnd()*0.14);
    for(let i=0;i<2600;i++) blob(rnd()*S,rnd()*S,14+rnd()*64,8+rnd()*36,cols[(i+1)%3],0.14+rnd()*0.22);
    for(let i=0;i<180;i++) blob(rnd()*S,rnd()*S,30+rnd()*100,6+rnd()*15,cols[2],0.10);
    for(let i=0;i<9000;i++){ const x=rnd()*S,y=rnd()*S,r=1.5+rnd()*4.5;
      g.fillStyle=cols[i%3]; g.globalAlpha=0.25+rnd()*0.4;
      for(const ox of [-S,0,S])for(const oy of [-S,0,S]){
        g.beginPath(); g.arc(x+ox,y+oy,r,0,7); g.fill(); } }
    g.globalAlpha=1; }
  if(Z.theme==="canyon"&&window.__CANYON_IMG){ const img=new Image();
    img.onload=()=>{ g.imageSmoothingEnabled=true; g.imageSmoothingQuality="high";
      g.fillStyle=Z.ground[0]; g.fillRect(0,0,S,S);
      const dw=S, dh=S*img.height/img.width;
      g.drawImage(img,0,(S-dh)/2,dw,dh);
      for(let i=0;i<7000;i++){ g.fillStyle=Z.ground[i%3];
        g.globalAlpha=0.05+rnd()*0.08;
        g.beginPath(); g.arc(rnd()*S,rnd()*S,1.5+rnd()*4,0,7); g.fill(); }
      g.globalAlpha=1;
      const fade=(x0,y0,x1,y1)=>{ const gr=g.createLinearGradient(x0,y0,x1,y1);
        gr.addColorStop(0,Z.ground[0]); gr.addColorStop(1,"rgba(0,0,0,0)");
        g.fillStyle=gr; g.fillRect(0,0,S,S); };
      fade(0,0,S*0.14,0); fade(S,0,S*0.86,0);
      fade(0,(S-dh)/2,0,(S-dh)/2+dh*0.16); fade(0,(S+dh)/2,0,(S+dh)/2-dh*0.16);
      finish(1); };
    img.onerror=()=>{ procedural(); finish(10); };
    img.src=window.__CANYON_IMG; }
  else { procedural(); finish(10); }
});}
function texMat(tex){ const m=new PBRMaterial(engine); m.baseTexture=tex;
  m.roughness=0.96; m.metallic=0;
  const tile=tex.__tile||1; m.tilingOffset=new Vector4(tile,tile,0,0);
  if(tex.__n){ m.normalTexture=tex.__n; m.normalTextureIntensity=0.65; }
  return m; }
"""
    g2, n = re.subn(r"function groundTexture\(\)\{.*?\nfunction prop\(x,z\)",
                    ground_js + "\nfunction prop(x,z)", g, count=1, flags=re.S)
    assert n == 1, "groundTexture block not found"
    g = g2
    # mặt đất: lớp ngoài 640m màu chủ đề + lớp chi tiết, fog phủ chân trời
    g = rep(g, "mesh(root,PrimitiveMesh.createPlane(engine,200,200),texMat(await groundTexture()),0,0,0);",
    """scene.fogMode=FogMode.Linear; scene.fogColor=bg; scene.fogStart=95; scene.fogEnd=330;
  mesh(root,PrimitiveMesh.createPlane(engine,640,640),mat(parseInt(Z.ground[1].slice(1),16)),0,-0.08,0);
  const __gtex=await groundTexture();
  mesh(root,PrimitiveMesh.createPlane(engine,Z.theme==="canyon"?140:200,Z.theme==="canyon"?140:200),texMat(__gtex),0,0,0);""",
    marker="__gtex")
    return g


# ================= MAPS HUB + MAIN =================
def zone_data_classic():
    s = (ROOT / "maps" / "zone-data.js").read_text(encoding="utf-8")
    return s.replace("export const", "const").replace("export function", "function")

def build_maps():
    html = (ROOT / "maps.html").read_text(encoding="utf-8")
    if "/*__MAPS_INLINE__*/" in html:
        shell = html[:html.index("<script>\n/*__MAPS_INLINE__*/")]
    else:
        shell = html[:html.index('<script type="module">')]
    render = r"""
const save = loadSave();
document.getElementById("me").innerHTML =
  "🧑 Nguyễn Vũ · Lv." + save.lv + "<small>🪙 " + save.gold.toLocaleString("vi-VN") +
  " vàng · EXP " + save.xp + "</small>";
const grid = document.getElementById("grid");
ZONES.forEach((z,i)=>{
  const [a,b]=zoneRange(i), open = save.lv>=a;
  const c=document.createElement("div");
  c.className="card"+(open?"":" locked");
  c.style.background="linear-gradient(160deg, "+z.ground[0]+", "+z.ground[1]+" 70%)";
  c.innerHTML='<div class="num">VÙNG '+(i+1)+' / 20</div><h2>'+z.n+'</h2>'+
    '<div class="lv">Quái Lv'+a+' – '+b+'</div>'+
    '<div class="boss">👑 Boss: '+z.boss+' · Lv'+bossLevel(i)+'</div>'+
    '<div class="mobs">'+z.mobs.join(" · ")+'</div>'+
    (open?"":'<div class="lock">🔒</div>')+
    '<a class="go" href="maps/zone-'+String(i+1).padStart(2,"0")+'.html">'+
    (open?"⚔️ Vào vùng luyện cấp":"🔒 Cần Lv."+a)+'</a>';
  grid.appendChild(c);
});
window.__hub={playerLv:save.lv, cards:grid.children.length,
  open:[...grid.children].filter(c=>!c.classList.contains("locked")).length};
"""
    shell = rep(shell, '<a class="home" href="./index.html">🏯 Về Phố Trường An</a>',
        '<a class="home" href="./newgame.html">✨ New Game — Tạo Nhân Vật</a>\n'
        '<a class="home" href="./index.html">🏯 Về Phố Trường An</a>',
        marker='newgame.html">✨ New Game')
    out = (add_nav(shell) + "<script>\n/*__MAPS_INLINE__*/\n" + zone_data_classic() +
           render + "</script></body></html>\n")
    (ROOT / "maps.html").write_text(out, encoding="utf-8")
    return len(out.encode())

def main():
    mods = extract_mods()
    sizes = {}
    # index
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    shell, game = split_page(html, '<script type="module">')
    shell, game = patch_index_shell(shell), patch_color_index(patch_index_game(game))
    out = inline_page(shell, game, mods)
    (ROOT / "index.html").write_text(out, encoding="utf-8")
    sizes["index.html"] = len(out.encode())
    # zones: shell/game trích từ zone-01 (hoặc zone.js gốc lần đầu)
    zhtml = (ROOT / "maps" / "zone-01.html").read_text(encoding="utf-8")
    if "/*__INLINE_LOADER__*/" in zhtml:
        zshell, zgame = split_page(zhtml, None)
        zshell = re.sub(r'<script>window\.ZONE_INDEX=.*?</script>\n?$', '',
                        zshell, flags=re.S)
        zgame = zgame.split("//__ZONE_GAME__\n", 1)[1]
    else:
        zshell = zhtml[:zhtml.index("<script>window.ZONE_INDEX=")]
        zgame = (ROOT / "maps" / "zone.js").read_text(encoding="utf-8")
    zshell, zgame = patch_zone_shell(zshell), patch_color_zone(patch_zone_game(zgame))
    canyon = "data:image/jpeg;base64," + base64.b64encode(
        (ROOT / "assets" / "canyon-camp.jpg").read_bytes()).decode()
    # tên vùng cho title từng trang
    data = zone_data_classic()
    names = re.findall(r'\{n:"([^"]+)"', data)
    assert len(names) == 20, names
    for i in range(20):
        shell_i = re.sub(r"<title>.*?</title>",
            f"<title>Vùng {i+1} {names[i]} Lv{i*10+1}-{i*10+10} — Phố Trường An</title>",
            zshell, count=1)
        shell_i += f"<script>window.ZONE_INDEX={i};"
        if i == 0:
            shell_i += f'window.__CANYON_IMG="{canyon}";'
        shell_i += "</script>\n"
        game_i = ("//__ZONE_DATA_INLINE__\n" + data + "\n//__ZONE_GAME__\n" + zgame)
        out = inline_page(shell_i, game_i, mods)
        p = ROOT / "maps" / f"zone-{i+1:02d}.html"
        p.write_text(out, encoding="utf-8")
        sizes[p.name] = len(out.encode())
    sizes["maps.html"] = build_maps()
    for k, v in sizes.items():
        print(f"{k}: {v:,} B")
    print("OK — mỗi trang tự chứa, mở file:// là chơi.")

if __name__ == "__main__":
    main()
