"""Security validation screen shown before the login page (checked on the server, not only in the browser)."""
import hashlib, secrets, threading, time
from flask import request, session, redirect, make_response, render_template_string

BITS = 15                 # work the browser must do (higher = slower for bots and for people)
CHALLENGE_TTL = 120       # seconds to solve one check
PASS_TTL = 1800           # a passed check is valid for 30 minutes ...
PASS_TRIES = 12           # ... and for this many login attempts
GUARDED = ("/login", "/admin/login")

_lock = threading.Lock()  # memory store: the site runs with 1 worker
_challenges, _passes = {}, {}


def _ua():
    return hashlib.sha256(request.headers.get("User-Agent", "").encode()).hexdigest()[:16]


def _clean(now):
    for store in (_challenges, _passes):
        for k in [k for k, v in store.items() if v[0] < now]:
            store.pop(k, None)
        while len(store) > 5000:
            store.pop(next(iter(store)))


def install(A):
    @A.app.before_request
    def _human_gate():
        if request.path not in GUARDED or session.get("rid"):
            return None
        now = time.time()
        with _lock:
            p = _passes.get(session.get("human", ""))
            if p and p[0] > now and p[1] == _ua() and p[2] > 0:
                if request.method == "POST":
                    p[2] -= 1
                return None
        session["human_next"] = request.path
        return redirect("/verify-human")

    @A.app.route("/verify-human", methods=["GET", "POST"])
    def verify_human():
        ip, now = request.remote_addr or "?", time.time()
        nxt = session.get("human_next")
        nxt = nxt if nxt in GUARDED else "/login"
        if request.method == "POST":
            cid = request.form.get("c", "")
            with _lock:
                ch = _challenges.pop(cid, None)          # one use only
            n = request.form.get("n", "")
            ok = bool(ch and ch[0] > now and ch[1] == _ua() and now - ch[2] >= 1.0
                      and not request.form.get("website")            # hidden trap field for form-filling bots
                      and n.isdigit() and len(n) < 12
                      and int.from_bytes(hashlib.sha256((cid + n).encode()).digest()[:4], "big") >> (32 - BITS) == 0)
            if ok:
                pid = secrets.token_hex(16)
                with _lock:
                    _passes[pid] = [now + PASS_TTL, _ua(), PASS_TRIES]
                session["human"] = pid
                return redirect(nxt)
            return redirect("/verify-human")
        if A.rl_blocked("human:" + ip, 40, 600):
            return "Too many requests. Please wait 10 minutes.", 429
        A.rl_hit("human:" + ip)
        cid = secrets.token_hex(16)
        with _lock:
            _clean(now)
            _challenges[cid] = [now + CHALLENGE_TTL, _ua(), now]
        resp = make_response(render_template_string(PAGE, c=cid, bits=BITS, brand=A.brand_name()))
        resp.headers["Cache-Control"] = "no-store"
        return resp


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Security check - {{brand}}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,700;1,800&family=Barlow:wght@400;600&display=swap');
:root{--bg:#090d0a;--card:#0e1510;--line:#2b4a24;--y:#c5ff3c;--g:#55f04a;--t:#f3f7ec;--m:#93a188;--h:'Barlow Condensed','DejaVu Sans Condensed',sans-serif}
*{box-sizing:border-box;margin:0}body{font:15px/1.45 Barlow,system-ui,sans-serif;background:var(--bg);color:var(--t);min-height:100vh;display:grid;place-items:center;padding:20px}
h1{font:italic 800 34px var(--h);text-transform:uppercase;letter-spacing:.04em}p{color:var(--m)}
@property --a{syntax:'<angle>';initial-value:0deg;inherits:false}@keyframes run{to{--a:360deg}}@keyframes s{to{transform:rotate(360deg)}}
.card{width:100%;max-width:380px;text-align:center;padding:30px 24px;position:relative;border:2px solid transparent;border-radius:4px 22px;background:linear-gradient(var(--card),var(--card)) padding-box,conic-gradient(from var(--a),#2b4a24 0 75%,#c5ff3c 88%,#2b4a24) border-box;animation:run 5s linear infinite}
.card:before,.card:after{content:"";position:absolute;width:46px;height:46px;border:0 solid var(--y);pointer-events:none}.card:before{left:-1px;top:-1px;border-width:3px 0 0 3px}.card:after{right:-1px;bottom:-1px;border-width:0 3px 3px 0;border-radius:0 0 22px}
.orb{width:160px;height:160px;margin:6px auto 22px;position:relative;display:grid;place-items:center}
.orb:before,.orb:after{content:"";position:absolute;inset:0;border-radius:50%;border:3px solid var(--line);border-top-color:var(--y);animation:s 1s linear infinite}.orb:after{inset:14px;border:1px dashed var(--g);animation:s 6s linear infinite reverse}
.orb i{width:84px;height:84px;display:grid;place-items:center;background:var(--y);color:#101800;border-radius:6px 26px}
.orb svg{width:46px;height:46px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
ul{list-style:none;padding:0;margin-top:16px;text-align:left}li{padding:7px 10px;border:1px solid var(--line);margin-top:6px;color:var(--m)}li.done{color:var(--t);border-color:var(--y)}li.done:after{content:"\\2713";float:right;color:var(--y)}
.trap{position:absolute;left:-9999px}
@media(prefers-reduced-motion:reduce){.card{animation:none}}
</style></head><body>
<form class="card" method="post" id="f" action="/verify-human"><input type="hidden" name="c" value="{{c}}"><input type="hidden" name="n" id="n"><input class="trap" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="orb"><i><svg viewBox="0 0 24 24"><circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3M14 9l2 2"/></svg></i></div>
<h1>Security validation</h1><p id="msg">Please wait a moment</p>
<ul><li>Secure connection</li><li>Browser check</li><li>Session protection</li></ul>
<noscript><p>Turn on JavaScript to continue.</p></noscript></form>
<script>
(async()=>{
 const li=document.querySelectorAll('li'),msg=document.getElementById('msg'),start=Date.now(),enc=new TextEncoder();
 if(!window.crypto||!crypto.subtle){msg.textContent='Open this site with HTTPS.';return}
 li[0].className='done';
 let i=0;
 for(;;i++){const h=await crypto.subtle.digest('SHA-256',enc.encode('{{c}}'+i));if(new DataView(h).getUint32(0)>>>(32-{{bits}})===0)break}
 li[1].className='done';document.getElementById('n').value=i;
 setTimeout(()=>{li[2].className='done';document.getElementById('f').submit()},Math.max(0,1300-(Date.now()-start)));
})();
</script></body></html>"""
