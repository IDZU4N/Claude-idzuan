"""Jana index.html (HyperFrames). Ubah teks/masa di sini, kemudian: python3 build.py"""
# Masa sari kata ialah anggaran bacaan; ganti dengan masa sebenar bila ada rakaman suara.
CAPS = [(0.3,2.2,"Orang <b>Bentong</b>,"), (2.2,4.8,"nak tahu macam mana sesi di<br>Terapi Tok Wan berjalan?"),
        (5.3,7.6,"Untuk cawangan <b>Bentong</b>,"), (7.6,10.6,"anda boleh <b>mesej</b> kami dulu."),
        (11.3,13.4,"<b>Tanya</b> tentang sesi,"), (13.4,17.4,"dan <b>semak slot</b> yang sesuai<br>dengan jadual anda."),
        (18.3,20.6,"Tekan <b>butang mesej</b>"), (20.6,23.6,"untuk hubungi<br>Terapi Tok Wan Bentong.")]

def svg(body, size, color="currentColor", w=2):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
PIN = '<path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.6"/>'
MSG = '<path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.4L3 21l2.1-5.2A8.4 8.4 0 1 1 21 11.5z"/><path d="M8 11.5h.01M12 11.5h.01M16 11.5h.01"/>'
CAL = '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4M8.5 15l2.5 2.5 4.5-4.5"/>'

def clip(i, a, b, body, track=1):
    return f'<section id="{i}" class="clip scene" data-start="{a}" data-duration="{b-a}" data-track-index="{track}">{body}</section>'

logo = '<div class="logo"><img src="assets/terapi-tok-wan-logo.jpeg" alt="Terapi Tok Wan"></div>'
scenes = [
 clip("s1",0,5, f'<div class="abs a" style="top:270px">{logo}</div>'
      f'<div class="abs pin a" style="top:700px">{svg(PIN,170,"#e55c24",2.2)}<i></i></div>'
      '<div class="abs a mid" style="top:890px">Orang</div><div class="abs a big" style="top:965px">Bentong,</div>'
      '<div class="abs a mid" style="top:1165px">nak tanya tentang sesi?</div>'),
 clip("s2",5,11, '<div class="cam">'
      f'<div class="abs a" style="top:640px">{logo}</div>'
      '<div class="abs a rule" style="top:1097px"></div>'
      '<div class="abs a branch" style="top:1150px">CAWANGAN BENTONG</div></div>'),
 clip("s3",11,18, '<div class="abs a kicker" style="top:290px">Terapi Tok Wan Bentong</div>'
      f'<div class="abs a card" id="c1" style="top:410px"><span class="ic">{svg(MSG,190)}</span><span class="lab">Tanya tentang sesi</span></div>'
      '<div class="abs a sep" style="top:812px"><i></i></div>'
      f'<div class="abs a card" id="c2" style="top:880px"><span class="ic">{svg(CAL,190)}</span><span class="lab">Semak slot</span></div>'),
 clip("s4",18,25, f'<div class="abs a" style="top:260px">{logo}</div>'
      '<div class="abs a head" style="top:700px">Mesej kami<br>untuk <em>semak slot</em></div>'
      f'<div class="abs a" style="top:1010px"><span class="btn">{svg(MSG,72,"currentColor",2.4)}Mesej kami</span></div>'
      '<div class="abs a name" style="top:1210px">Terapi Tok Wan Bentong</div>'),
]
caps = "".join(f'<div id="cap{n}" class="clip cap" data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="3"><p>{t}</p></div>'
               for n,(a,b,t) in enumerate(CAPS))

html = f'''<!doctype html>
<html lang="ms"><head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><style>
@font-face{{font-family:PJ;font-weight:600;src:url(assets/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:PJ;font-weight:800;src:url(assets/plus-jakarta-sans-latin-800-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:#282b7c}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:PJ,sans-serif;font-weight:800;color:#fff;text-align:center;
 background:radial-gradient(ellipse 90% 60% at 50% 42%,#2a3f98,#282b7c 75%,#20235f)}}
#dots{{position:absolute;inset:-80px;background:radial-gradient(circle,rgba(255,255,255,.07) 11px,transparent 12px) 0 0/64px 64px}}
.scene{{position:absolute;inset:0}} .cam{{position:absolute;inset:0;transform-origin:540px 850px}}
.abs{{position:absolute;left:60px;width:960px}}
.logo{{width:840px;margin:0 auto;border-radius:30px;overflow:hidden;box-shadow:0 26px 60px rgba(5,10,50,.45);font-size:0}}
.logo img{{width:100%}}
.pin svg{{display:block;margin:0 auto}} .pin i{{display:block;width:90px;height:18px;margin:2px auto;border-radius:50%;background:rgba(0,0,0,.28)}}
.mid{{font-size:62px;color:#fcda00}} .big{{font-size:184px;line-height:1.05;color:#fcda00;letter-spacing:-.03em;text-shadow:0 8px 0 #056a3b}}
.title{{font-size:100px;color:#fcda00;text-shadow:0 6px 0 #056a3b;letter-spacing:-.02em}}
.rule{{height:10px;left:420px;width:240px;background:#e55c24;border-radius:5px}}
.pill{{display:inline-flex;align-items:center;gap:18px;font-size:60px;background:#fff7e6;color:#282b7c;border-radius:999px;padding:28px 52px}}
.branch{{font-size:68px;color:#fcda00}}
.kicker{{font-size:44px;font-weight:600;color:#fcda00}}
.card{{left:120px;width:840px;height:390px;background:#fff7e6;color:#056a3b;border-radius:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;box-shadow:0 26px 60px rgba(5,10,50,.4)}}
.ic{{display:block;height:190px}} .lab{{font-size:66px;color:#282b7c}}
.sep i{{display:block;width:30px;height:30px;margin:0 auto;border-radius:50%;background:#e55c24}}
.head{{font-size:84px;line-height:1.2;color:#fcda00}} .head em{{font-style:normal;color:#fcda00}}
.btn{{display:inline-flex;align-items:center;gap:24px;font-size:66px;background:#fcda00;color:#04522e;border-radius:999px;padding:36px 72px;box-shadow:0 14px 0 #056a3b}}
.name{{font-size:58px;color:#fff7e6}}
.cap{{position:absolute;left:100px;width:880px;top:1300px;height:150px;display:flex;align-items:center;justify-content:center}}
.cap p{{font-size:47px;font-weight:600;line-height:1.3;background:rgba(9,14,58,.86);border-radius:24px;padding:12px 30px}}
.cap b{{font-weight:800;color:#fff}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="25" data-width="1080" data-height="1920">
<div id="dots"></div>
{"".join(scenes)}
{caps}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
const up = (sel,at,d=.55,s=.1) => tl.from(sel,{{y:70,opacity:0,duration:d,stagger:s,ease:"power3.out"}},at);
tl.to("#dots",{{x:64,y:64,duration:25,ease:"none"}},0);
tl.from("#s1 .pin",{{y:-160,opacity:0,duration:.6,ease:"back.out(1.6)"}},.35);
up("#s1 .a:nth-child(3)",.45);
tl.from("#s1 .big",{{scale:.6,opacity:0,duration:.6,ease:"back.out(1.7)"}},.7);
up("#s1 .a:nth-child(5)",1.3);
up("#s2 .a",5.05,.7,.18);
tl.fromTo("#s2 .cam",{{scale:.96}},{{scale:1.05,duration:6,ease:"none"}},5);
up("#s3 .kicker",11.05);
tl.from("#c1",{{scale:.7,opacity:0,duration:.6,ease:"back.out(1.5)"}},11.3);
up("#s3 .sep",13.2,.3);
tl.from("#c2",{{scale:.7,opacity:0,duration:.6,ease:"back.out(1.5)"}},13.4);
up("#s4 .a",18.05,.55,.15);
tl.to("#s4 .btn",{{scale:1.07,duration:.3,yoyo:true,repeat:1,ease:"sine.inOut"}},19.2);
[5,11,18].forEach((t,i)=>tl.to("#s"+(i+1),{{opacity:0,duration:.25}},t-.25));
window.__timelines = window.__timelines || {{}}; window.__timelines.main = tl;
</script></body></html>'''
open("index.html","w").write(html)
