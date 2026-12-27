"""HUD design (login + dashboard). Colour follows the palette picker, white/dark follows the mode button."""
from templates_ui8 import TEMPLATES, ic  # noqa: F401

FONT = '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600&family=Barlow+Condensed:ital,wght@0,700;1,800&family=JetBrains+Mono:wght@500;700&display=swap" rel=stylesheet>'

CSS = r"""<style>
:root:has(.hud){--ac:#c6ff3d;--ac2:#55d8ff;--acrgb:198,255,61;--ac2rgb:85,216,255;--acl:#e4ffa3;--acl2:#b5ecff;--acd:#3f5a00;--bg:#070a08;--tx:#f2f6ee;--mu:#85937f;--pn:#0a1012;--ln:rgba(var(--ac2rgb),.24);--t1:var(--ac);--t2:var(--ac2)}
html[data-mode=light]:has(.hud){--bg:#f3f6f1;--tx:#10160f;--mu:#566252;--pn:#fff;--ln:rgba(16,30,20,.16);--t1:color-mix(in srgb,var(--ac) 48%,#000);--t2:color-mix(in srgb,var(--ac2) 50%,#000)}
body:has(.hud){background:radial-gradient(70% 40% at 0 0,rgba(var(--acrgb),.13),transparent 70%),repeating-linear-gradient(0deg,transparent 0 3px,rgba(127,140,120,.05) 3px 4px),var(--bg)!important;color:var(--tx);font-family:Barlow,system-ui,sans-serif}
body:has(.hud)::before,body:has(.hud)::after{display:none}
.hud h1,.hud h3{font-family:'Barlow Condensed',sans-serif;text-transform:uppercase;background:none!important;color:var(--tx)!important;-webkit-text-fill-color:currentColor}
.hud h1{font-style:italic;font-weight:800;line-height:1;margin:0;font-size:42px;letter-spacing:0}
.hud h1 em{color:var(--t1);-webkit-text-fill-color:var(--t1)}
.mono{font-family:'JetBrains Mono',monospace;font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:var(--mu)}
.panel{background:var(--pn);border:1px solid var(--ln)}
.bar{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid var(--ln);background:rgba(var(--ac2rgb),.06);color:var(--t2)}
.bar .mono{color:var(--t2)}.bar s{width:8px;height:8px;border-radius:50%;background:var(--ac);box-shadow:0 0 10px var(--ac)}
.bar u{margin-left:auto;width:9px;height:9px;background:#ff4d2e;box-shadow:16px 0 rgba(127,140,150,.35),32px 0 rgba(127,140,150,.35);margin-right:32px}
.badge-ic{width:92px;height:92px;display:grid;place-items:center;border:1px solid var(--t2);background:radial-gradient(rgba(var(--ac2rgb),.28),transparent 75%);color:var(--t2);clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px);outline:1px dashed rgba(var(--acrgb),.6);outline-offset:-10px}
.badge-ic .ic,.badge-ic img{width:40px;height:40px;margin:0;color:var(--t2)!important}
.cta{display:flex!important;justify-content:center;align-items:center;gap:12px;width:100%;box-sizing:border-box;padding:17px!important;border:0!important;border-radius:0!important;background:var(--ac)!important;color:#0a0f05!important;font:700 19px 'Barlow Condensed',sans-serif!important;letter-spacing:.14em;text-transform:uppercase;text-decoration:none;cursor:pointer;box-shadow:none!important;clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px)}
.cta .ic{color:#0a0f05!important;margin:0}
.hud :focus-visible{outline:2px solid var(--t2);outline-offset:2px}
</style>"""

LOGIN_CSS = r"""<style>
.hud.login{max-width:440px;margin:0 auto;padding:60px 14px 40px}
.login>h1{font-size:54px}.lead{color:var(--mu);line-height:1.6;margin:12px 0 22px}
.login .in{padding:26px 22px}.login h2{font:italic 800 36px 'Barlow Condensed',sans-serif;margin:20px 0 2px;text-transform:uppercase;color:var(--tx);background:none!important}
.login h2 em{color:var(--t1);-webkit-text-fill-color:var(--t1)}
.login label{display:flex;justify-content:space-between;margin:22px 0 8px}
.login .fld{display:flex;align-items:center;gap:12px;padding:0 14px;border:1px solid var(--ln);background:rgba(127,140,150,.05);border-radius:0;margin:0}
.login .fld:focus-within{border-color:var(--t2)}.login .fld .ic{color:var(--t2)!important}
.login input{flex:1;min-width:0;background:transparent!important;border:0!important;color:var(--tx);padding:16px 0;margin:0;box-shadow:none!important;font:600 16px Barlow,sans-serif}
.login .eye{background:none;border:0;padding:6px;width:auto;box-shadow:none;cursor:pointer}
.login .cta{margin-top:26px}
.chips{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid var(--ln);text-align:center}
.chips div{padding:14px 4px;display:grid;gap:6px;justify-items:center;color:var(--t2)}.chips div+div{border-left:1px solid var(--ln);color:var(--t1)}.chips .mono{letter-spacing:.1em;font-size:10px}
.login input:focus,.login input:focus-visible{outline:0!important}.login .in{text-align:center}.login form{text-align:left}.login .badge-ic{margin:0 auto 18px}.login h1{font-size:36px}.login .lead{margin:8px 0 0}
.or{margin:18px 0 12px;text-align:center}.copy{text-align:center;margin-top:20px}
.mk{display:flex;justify-content:center;gap:10px;padding:14px;border:1px solid var(--ln);color:var(--t2);text-decoration:none;font:700 17px 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase}
.alt{display:block;text-align:center;margin-top:18px;color:var(--t2);font-weight:600}
.dots{display:flex;justify-content:center;gap:14px;margin-top:22px}
.dots button{width:30px;height:30px;padding:0;border-radius:0;border:2px solid var(--ln);cursor:pointer;box-shadow:none}
</style>"""

LOGIN_BODY = r"""<main class="hud login">
<section class=panel><div class=in>
<div class=badge-ic>{{brand_mark('key',40)}}</div><h1>{{BRAND}}</h1><p class=lead>Welcome back &mdash; sign in to continue</p>
{% with m=get_flashed_messages(with_categories=true) %}{% for c,t in m %}<div class="flash {{c}}">{{t}}</div>{% endfor %}{% endwith %}
<form method=post action="{{action}}" autocomplete=on>
<label for=u class=mono>Username</label><div class=fld>{{ic('user',20)}}<input id=u name=username value="{{u or ''}}" placeholder="Enter your username" required {{'' if u else 'autofocus'}} autocomplete=username autocapitalize=off></div>
<label for=pw class=mono>Password</label><div class=fld>{{ic('lock',20)}}<input id=pw name=password type=password placeholder="Enter your password" required {{'autofocus' if u}} autocomplete=current-password><button type=button class=eye data-t=pw aria-label="Show password">{{ic('eye',20)}}</button></div>
<button class=cta>Login {{ic('arrow',20)}}</button></form>
{% if signup %}<div class="or mono">or</div><a class=mk href="/signup">{{ic('userplus',20)}} Create new account</a>{% endif %}</div></section>
<div class="copy mono">&copy; {{year}} {{BRAND}}</div>
</main>
"""

DASH_CSS = r"""<style>
.hud .welcome{background:var(--pn);border:1px solid var(--ln);border-radius:0;padding:0 0 18px;box-shadow:none;overflow:hidden}
.hud .welcome::before,.hud .welcome::after{display:none}
.hud .who{display:flex;gap:16px;align-items:center;padding:20px 18px}.hud .who h1{overflow-wrap:anywhere}
.hud .balrow{margin:0 18px 16px;padding:14px;border:1px solid var(--ln);border-radius:0;background:rgba(var(--ac2rgb),.05);color:var(--tx)}
.hud .balrow b{margin-left:auto;font:italic 800 32px 'Barlow Condensed',sans-serif;color:var(--t1);-webkit-text-fill-color:var(--t1)}
.hud .welcome .cta{width:calc(100% - 36px);margin:0 18px}
.hud .kpi{background:var(--pn)!important;border:1px solid var(--ln)!important;border-radius:0!important;box-shadow:none!important;color:var(--tx)}
.hud .kpi::before,.hud .kpi::after{display:none}
.hud .kpi b{font:italic 800 38px 'Barlow Condensed',sans-serif!important;color:var(--t1)!important;background:none!important;-webkit-text-fill-color:var(--t1)}
.hud .kpi span:not(.tile),.hud .kpi .sub{font:500 11px 'JetBrains Mono',monospace;letter-spacing:.14em;color:var(--mu)}
.hud .tile{border-radius:0;background:rgba(var(--ac2rgb),.1);border:1px solid var(--ln);box-shadow:none;animation:none}
.hud .tile .ic{color:var(--t2)!important}
.hud .klist{background:var(--pn);border:1px solid var(--ln);border-radius:0;box-shadow:none}
.hud .krow{border-color:var(--ln)}.hud .krow code{font-family:'JetBrains Mono',monospace;overflow-wrap:anywhere}
.hud .cp{border-radius:0}.hud .sec a{color:var(--t2)}
body:has(.hud) .top,body:has(.hud) .side{background:var(--pn);border-color:var(--ln)}
body:has(.hud) .side a.on{background:var(--ac);color:#0a0f05;border-radius:0}
body:has(.hud) .side a.on .ic{color:#0a0f05!important}
body:has(.hud) .iconbtn,body:has(.hud) .player{border-radius:0;border-color:var(--ln)}
</style>"""

# ---- login page: keep the old <head> (theme + mode scripts) and eye script, replace the body
_old = TEMPLATES["login.html"]
_head = _old[:_old.index("</head>")]
_eye = _old[_old.index("<script>try{['mu'"):]
_eye = _eye[_eye.index("const EI=") :]
TEMPLATES["login.html"] = _head + FONT + CSS + LOGIN_CSS + "</head><body>" + LOGIN_BODY + "<script>" + _eye

# ---- dashboard: same content, HUD skin
_d = TEMPLATES["dashboard.html"]
_d = _d.replace("{% block c %}", "{% block c %}" + FONT + CSS + DASH_CSS + '<div class="hud">', 1)
i = _d.rindex("{% endblock %}")
_d = _d[:i] + "</div>" + _d[i:]
_d = _d.replace('class="btn gen"', 'class="cta"').replace("<small>WELCOME BACK</small>", '<small class=mono>Welcome back</small>')
TEMPLATES["dashboard.html"] = _d

LIGHT_FIX = r"""<style>
.login h2{-webkit-text-fill-color:var(--tx)}.login h2 em{-webkit-text-fill-color:var(--t1)}
html[data-mode=light] .hud .welcome,html[data-mode=light] .hud .welcome .balrow span:not(.tile),html[data-mode=light] .hud .welcome small{color:var(--tx)!important;-webkit-text-fill-color:var(--tx)}
html[data-mode=light] .login .chips div,html[data-mode=light] .login .chips .ic,html[data-mode=light] .hud .sec a,html[data-mode=light] .hud .sec .ic,html[data-mode=light] .hud .cp .ic,html[data-mode=light]:has(.hud) .iconbtn .ic,html[data-mode=light]:has(.hud) .iconbtn{color:var(--t1)!important}
</style>"""
for _n, _mark in (("login.html", "</head>"), ("dashboard.html", '<div class="hud">')):
    TEMPLATES[_n] = TEMPLATES[_n].replace(_mark, LIGHT_FIX + _mark, 1)

# ================================================================ same skin on every other page
SKIN = r"""<style>
:root{--ac:#c6ff3d;--ac2:#55d8ff;--acrgb:198,255,61;--ac2rgb:85,216,255;--ac3:#a8e62e;--acl:#e4ffa3;--acl2:#b5ecff;--acd:#3f5a00;--bg:#070a08;--tx:#f2f6ee;--mu:#85937f;--pn:#0a1012;--ln:rgba(var(--ac2rgb),.24);--card:var(--pn);--bd:var(--ln);--t1:var(--ac);--t2:var(--ac2)}
html[data-mode=light]{--bg:#f3f6f1;--tx:#10160f;--mu:#566252;--pn:#fff;--card:#fff;--ln:rgba(16,30,20,.16);--bd:var(--ln);--t1:color-mix(in srgb,var(--ac) 48%,#000);--t2:color-mix(in srgb,var(--ac2) 50%,#000)}
html body{background:radial-gradient(70% 40% at 0 0,rgba(var(--acrgb),.13),transparent 70%),repeating-linear-gradient(0deg,transparent 0 3px,rgba(127,140,120,.05) 3px 4px),var(--bg);color:var(--tx);font-family:Barlow,system-ui,sans-serif}
html body::before,html body::after{display:none}
html body h1,html body h2,html body h3{font-family:'Barlow Condensed',sans-serif;text-transform:uppercase;background:none;color:var(--tx);-webkit-text-fill-color:currentColor}
html body h2{font-style:italic;font-weight:800;font-size:32px}
html body .card,html body .stat,html body .kpi,html body .klist,html body .gcard,html body .nt,html body .modal .bx,html body .lg .box{background:var(--pn);border:1px solid var(--ln);border-radius:0;box-shadow:none}
html body .lg .box::before{display:none}
html body input:not([type=checkbox]):not([type=radio]):not([type=color]),html body select,html body textarea,html body .fld{border-radius:0;border-color:var(--ln)}
html body .fld input{border:0}
html body button:not(.iconbtn):not(.eye):not(.cp):not(.ax):not(.o):not(.amt):not(.player button):not(.dots button),html body .btn,html body .lg .go{background:var(--ac);color:#0a0f05;border:0;border-radius:0;box-shadow:none;font-family:'Barlow Condensed',sans-serif;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
html body .btn .ic,html body button:not(.iconbtn):not(.eye):not(.cp):not(.o) .ic,html body .lg .go .ic{color:#0a0f05}
html body .player button{background:transparent;border-radius:0}
html body button.o,html body .amt,html body .mk{border-radius:0;border-color:var(--ln)}
html body .amt.on,html body .side a.on{background:var(--ac);color:#0a0f05;border-radius:0}
html body .side a.on .ic{color:#0a0f05}
html body .tile,html body .logo-t,html body .iconbtn,html body .player,html body .cp,html body .pill,html body .flash,html body .notice,html body pre{border-radius:0;animation:none}
html body .top,html body .atop,html body .nav,html body .side,html body .adr{background:var(--pn);border-color:var(--ln)}
html body .tbl th{background:rgba(var(--ac2rgb),.08);color:var(--t2);font-family:'JetBrains Mono',monospace;font-size:11px;letter-spacing:.14em;text-transform:uppercase}
html body .stat b{font:italic 800 34px 'Barlow Condensed',sans-serif;background:none;color:var(--t1);-webkit-text-fill-color:var(--t1)}
html body code{font-family:'JetBrains Mono',monospace}
html[data-mode=light] body .iconbtn,html[data-mode=light] body .iconbtn .ic,html[data-mode=light] body .tile .ic,html[data-mode=light] body .side a:not(.on) .ic{color:var(--t1)}
html body .modefloat{display:none}
</style>"""

# login / sign-up / verify pages: always black + lime, and forget the previous person's colour
FRESH = "<script>(function(){document.documentElement.removeAttribute('style');document.documentElement.setAttribute('data-mode','dark');try{localStorage.removeItem('rgtheme')}catch(e){}document.cookie='rg_theme=;path=/;max-age=0'})()</script>"

for _k, _t in list(TEMPLATES.items()):
    _t = _t.replace("'{{site_mode|default(\"dark\")}}'", "'dark'")
    if "</head>" in _t:
        _fresh = FRESH if ('class="lg"' in _t or _k == "login.html") else ""
        _t = _t.replace("</head>", FONT + SKIN + _fresh + "</head>", 1)
    if _k == "rbase.html":
        _t = _t.replace("'#3b82f6',", "'#c6ff3d','#3b82f6',", 1)
    TEMPLATES[_k] = _t

# sign-up page has its own style block in the body, so these need to be stronger
SIGNUP = r"""<style>html body .lg::before,html body .lg::after{display:none}
html body .lg .box{background:var(--pn)!important;border:1px solid var(--ln)!important;border-radius:0}
html body .lg .logo-t{border-radius:0;background:rgba(85,216,255,.12);border:1px solid #55d8ff;box-shadow:none;animation:none}html body .lg .logo-t .ic{color:#55d8ff}
html body .lg .fld{border-radius:0!important;background:rgba(127,140,150,.05)!important;border:1px solid var(--ln)!important}
html body .lg input{background:transparent!important;border:0!important;box-shadow:none!important}
html body .lg h1{font:italic 800 36px 'Barlow Condensed',sans-serif;background:none;-webkit-text-fill-color:var(--tx)}</style>"""
TEMPLATES["signup.html"] = TEMPLATES["signup.html"].replace("</body>", SIGNUP + "</body>", 1)

# square corners everywhere (also blocks styled inside page bodies)
SQUARE = r"""<style>html body *:not([type=radio]):not(.dv u):not(.bar s){border-radius:0!important}
html body [class*=bal]:not(.balrow):not(b):not(span){background:var(--pn)!important;border:1px solid var(--ln)!important;color:var(--tx)}</style>"""
for _k, _t in list(TEMPLATES.items()):
    if "</body>" in _t:
        _i = _t.rindex("</body>")
        TEMPLATES[_k] = _t[:_i] + SQUARE + _t[_i:]

# fixes found while checking every page: unselected tabs had dark text, admin menu lines were invisible
FIX = r"""<style>html body .btn[style*="transparent"],html body button[style*="transparent"]{background:transparent!important;border:1px solid var(--ln)!important;color:var(--tx)!important}
html body .btn[style*="transparent"] .ic{color:var(--tx)!important}
html body .aburger,html body button.aburger{background:var(--ac)!important}html body .aburger i{background:#0a0f05!important}</style>"""
for _k, _t in list(TEMPLATES.items()):
    if "</body>" in _t:
        _i = _t.rindex("</body>")
        TEMPLATES[_k] = _t[:_i] + FIX + _t[_i:]

# input boxes had a stronger old rule, so this one outranks it
BOX = r"""<style>html body input:not(#_a):not(#_b):not([type=radio]),html body select:not(#_a):not(#_b),html body textarea:not(#_a):not(#_b){border-radius:0!important}</style>"""
for _k, _t in list(TEMPLATES.items()):
    if "</body>" in _t:
        _i = _t.rindex("</body>")
        TEMPLATES[_k] = _t[:_i] + BOX + _t[_i:]
