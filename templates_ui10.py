"""v36: highlights follow the theme colour (no fixed purple) + a light line that runs around buttons and boxes."""
import re

GLOW = """<style>
@property --run{syntax:'<angle>';inherits:false;initial-value:0deg}
html body .adr a.on,html body .btabs button.on{background:var(--ac)!important;color:#0a0f05!important;box-shadow:0 0 18px rgba(var(--acrgb),.4)!important}
html body .adr a.on small,html body .adr a.on .ic{color:#0a0f05!important;opacity:.8}
html body .adr a:not(.on):hover{background:rgba(var(--acrgb),.14)}
:where(.cta,.btn,.wrap button,.lg .go,.alt,.card,.stat,.kpi,.panel,.welcome,.lg .box,.adr a.on,.side a.on){position:relative}
html body :is(.cta,.btn,.wrap button,.lg .go,.alt,.card,.stat,.kpi,.panel,.welcome,.lg .box,.adr a.on,.side a.on):not(table *):not(.iconbtn,.eye,.cp)::after{
content:''!important;display:block!important;position:absolute!important;inset:0!important;width:auto!important;height:auto!important;margin:0!important;padding:2px!important;box-sizing:border-box!important;pointer-events:none;opacity:1!important;transform:none!important;border-radius:inherit!important;
background:conic-gradient(from var(--run),transparent 0 62%,var(--ac) 82%,var(--ac) 92%,transparent 100%)!important;
-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:runline 3.2s linear infinite!important}
html body .cta{clip-path:none!important}
html body :is(.cta,.btn,.wrap button,.lg .go,.adr a.on,.side a.on):not(table *):not(.iconbtn,.eye,.cp)::after{inset:-5px!important}
html body .login :is(.badge-ic,.fld){position:relative}
html body .login :is(.badge-ic,.fld)::after{content:'';position:absolute;inset:0;padding:2px;pointer-events:none;
background:conic-gradient(from var(--run),rgba(85,216,255,.25) 0 55%,#55d8ff 78%,#55d8ff 90%,rgba(85,216,255,.25) 100%);
-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:runline 2.8s linear infinite}
html body .login .badge-ic{box-shadow:0 0 24px rgba(85,216,255,.35)}
@keyframes runline{to{--run:360deg}}
@media(prefers-reduced-motion:reduce){html body *::after{animation:none!important}}
</style>"""


def apply(T):
    for k, t in list(T.items()):
        # old fixed purple -> current theme colour
        t = re.sub(r"linear-gradient\(135deg,\s*#8b5cf6,\s*#6366f1\)", "var(--ac)", t)
        t = re.sub(r"rgba\(139,\s*92,\s*246,", "rgba(var(--acrgb),", t)
        if "</body>" in t:
            i = t.rindex("</body>")
            t = t[:i] + GLOW + t[i:]
        T[k] = t
