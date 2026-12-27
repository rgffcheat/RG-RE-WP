"""Dollar display + hidden API token. Money is still STORED and PAID in rupees; screens show USD at the admin's rate."""
import secrets, string
from flask import request, has_request_context, flash, redirect, render_template


def install(A):
    def rate():
        try:
            v = float(A.get_setting("usd_rate", "") or 25)
            return v if 1 <= v <= 1000 else 25.0
        except ValueError:
            return 25.0

    def usd(v):
        v = float(v or 0)
        d = "%s$%.2f" % ("-" if v < 0 else "", abs(v) / rate())
        if has_request_context() and request.path.startswith("/admin"):    # admin sees both
            return "%s%s (%s)" % (A.CURRENCY, A.app.jinja_env.filters["money"](v), d)
        return d

    A.money_txt = A.inr = usd
    A.app.jinja_env.filters["cur"] = usd
    A.new_api_key = lambda: "RSL-" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
    A.app.jinja_env.globals["usd_rate"] = rate

    @A.app.route("/admin/dollar-rate", methods=["GET", "POST"])
    @A.admin_required
    def usd_admin():
        if request.method == "POST":
            v = A.num(request.form.get("rate"))
            if 1 <= v <= 1000:
                A.set_setting("usd_rate", str(v))
                flash("Saved. $1 = Rs %g. All prices on the site now use this rate." % v, "ok")
            else:
                flash("Enter a rate between 1 and 1000.", "err")
            return redirect("/admin/dollar-rate")
        return render_template("usd.html", rate=rate(), page="usd")

    T = A.TEMPLATES
    T["usd.html"] = """{% extends 'abase.html' %}{% block c %}<h2>Dollar rate</h2>{% with m=get_flashed_messages(with_categories=true) %}{% endwith %}
<div class=card><h3>Website rate (Rs for $1)</h3><form method=post class=row><input id=rt name=rate type=number step=0.01 min=1 max=1000 value="{{rate}}" required style="width:130px"><button>Save</button></form>
<p id=ex></p><p class=hint>Product prices and balances stay saved in rupees. Resellers see them in dollars at this rate. A higher rate shows a smaller dollar amount.</p></div>
<script>(function(){var i=document.getElementById('rt'),e=document.getElementById('ex');function f(){var r=parseFloat(i.value);e.textContent=r>0?[100,500,1000].map(function(a){return '\\u20b9'+a+' = $'+(a/r).toFixed(2)}).join('   |   '):''}i.oninput=f;f()})()</script>{% endblock %}"""
    T["abase.html"] = T["abase.html"].replace('<a href="/admin/backup"', '<a href="/admin/dollar-rate">Dollar Rate</a><a href="/admin/backup"', 1)

    # hard-coded rupee text and amount boxes on reseller pages
    CONV = r"""{% if not request.path.startswith('/admin') %}<script>(function(){var R={{usd_rate()}},BOTH={{'true' if request.path.startswith('/wallet') or request.path.startswith('/upgrade') else 'false'}},re=/\u20b9\s?(\d[\d,]*(\.\d+)?)/g;
function d(v){return '$'+(v/R).toFixed(2)}
function fix(n){if(n.nodeType===3){var p=n.parentNode;if(!p||/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.tagName))return;var s=n.nodeValue;if(s.indexOf('\u20b9')<0)return;
var t=s.replace(re,function(m,a){var u=d(parseFloat(a.replace(/,/g,'')));return BOTH?u+' (\u20b9\u2060'+a+')':u});if(t!==s&&!(BOTH&&s.indexOf('$')>=0))n.nodeValue=t}else if(n.nodeType===1){[].slice.call(n.childNodes).forEach(fix)}}
fix(document.body);new MutationObserver(function(l){l.forEach(function(m){if(m.type==='characterData')fix(m.target);else [].forEach.call(m.addedNodes,fix)})}).observe(document.body,{childList:true,subtree:true,characterData:true});
document.querySelectorAll('input').forEach(function(i){if(!/amount|amt|fee|price|flat|^pf_|low|camt/i.test((i.name||'')+' '+(i.id||''))||i.type==='hidden')return;var h=document.createElement('small');h.className='mu';i.parentNode.insertBefore(h,i.nextSibling);
function f(){var v=parseFloat(i.value);h.textContent=v>0?' = '+d(v)+' (type in rupees)':''}i.addEventListener('input',f);f()})})()</script>{% endif %}"""
    for k, t in list(T.items()):
        if k != "rbase.html" and ("{% extends" in t or "</body>" not in t):
            continue
        j = t.rindex("</body>")
        T[k] = t[:j] + CONV + t[j:]

    # API token: hidden by default, show / hide, copy still works
    EYE = """<button type=button class=o data-show="%s">Show</button>"""
    JS = """<script>(function(){var K={{r.api_key|tojson}},M=K.slice(0,4)+'\\u2022'.repeat(16);document.querySelectorAll('[data-show]').forEach(function(b){b.onclick=function(){var e=document.getElementById(b.dataset.show),on=b.textContent==='Show';
if(e.tagName==='INPUT')e.type=on?'text':'password';else e.textContent=on?K:M;b.textContent=on?'Hide':'Show'}})})()</script>"""
    for k, t in list(T.items()):
        if "id=tok>{{r.api_key}}</code>" not in t:
            continue
        t = t.replace("<code id=tok>{{r.api_key}}</code>", "<code id=tok>{{r.api_key[:4]}}" + "&bull;" * 16 + "</code>" + EYE % "tok")
        t = t.replace('<input id=tk value="{{r.api_key}}" autocomplete=off>', '<input id=tk type=password value="{{r.api_key}}" autocomplete=off>' + EYE % "tk")
        j = t.rindex("{% endblock %}")
        T[k] = t[:j] + JS + t[j:]

    # old wording: a new device now needs a Telegram code, not admin approval
    T["settings.html"] = T["settings.html"].replace("a new device still needs admin approval", "a new device still needs a Telegram code")

    # admin: show the dollar value under every rupee price box, following the current rate
    HINT = r"""<script>(function(){var R={{usd_rate()}};document.querySelectorAll('input[name=price],input[name=user_price],input[name^="pf_"]').forEach(function(i){var h=document.createElement('small');h.className='mu';h.style.display='block';i.parentNode.insertBefore(h,i.nextSibling);
function f(){var v=parseFloat(i.value);h.textContent=v>0?'= $'+(v/R).toFixed(2):''}i.addEventListener('input',f);f()})})()</script>"""
    j = T["abase.html"].rindex("</body>")
    T["abase.html"] = T["abase.html"][:j] + HINT + T["abase.html"][j:]

    # back links -> a proper button
    import re
    BACK = ("<style>a.rgback{display:inline-flex!important;align-items:center;gap:8px;width:auto;margin:4px 0 14px;padding:10px 18px 10px 14px;border:1px solid var(--ln)!important;"
            "border-left:3px solid var(--ac)!important;background:var(--pn)!important;color:var(--tx)!important;text-decoration:none;font:700 15px 'Barlow Condensed',sans-serif;letter-spacing:.14em;text-transform:uppercase;box-shadow:none!important}"
            "a.rgback:hover,a.rgback:active{border-color:var(--ac)!important}a.rgback .ic{color:var(--t1)!important;margin:0}</style>")
    ARROW = "<svg class=ic width=18 height=18 viewBox='0 0 24 24' fill=none stroke=currentColor stroke-width=2.5><path d='M19 12H5M11 18l-6-6 6-6'/></svg>"

    def button(m):
        attrs = re.sub(r'\s(class="btn o"|style="[^"]*")', "", " " + m.group(1))
        return "<a class=rgback" + attrs + ">" + ARROW + "Back</a>"
    for k, t in list(T.items()):
        new, n = re.subn(r"""<a\s((?:\{\{.*?\}\}|\{%.*?%\}|[^<>{])*)>\s*(?:\{\{\s*ic\('back'[^}]*\}\}\s*)?Back</a>""", button, t)
        if n:
            new = new.replace("{% block c %}", "{% block c %}" + BACK, 1)
            T[k] = new

    # "Back to login" style text links -> full-width button (login, code, OTP, link and waiting pages)
    BTN = ("<style>html body a.rgbackbtn{display:flex!important;justify-content:center;align-items:center;gap:10px;width:100%;box-sizing:border-box;margin:16px 0 0;padding:14px;"
           "border:1px solid var(--ac2);background:rgba(127,140,150,.08);color:var(--tx)!important;text-decoration:none;font:700 17px 'Barlow Condensed',sans-serif;letter-spacing:.14em;text-transform:uppercase}"
           "html body a.rgbackbtn:hover,html body a.rgbackbtn:active{background:rgba(127,140,150,.2)}html body a.rgbackbtn svg{color:var(--ac2);flex:none}</style>")

    def full(m):
        attrs = re.sub(r'\s(class=("[^"]*"|\'[^\']*\'|[\w-]+)|style="[^"]*")', "", " " + m.group(1))
        return "<a class=rgbackbtn" + attrs + ">" + ARROW.replace("class=ic ", "") + m.group(2) + "</a>"
    for k, t in list(T.items()):
        new, n = re.subn(r"""<a\s([^<>]*)>\s*(?:&larr;\s*|\u2190\s*)?((?:Back to|Cancel and go back|Go back)[^<]{0,40})</a>""", full, t)
        if n:
            new = new.replace("</body>", BTN + "</body>", 1) if "</body>" in new else new.replace("{% block c %}", "{% block c %}" + BTN, 1)
            T[k] = new
            print("back button:", k)

    # the other "go back" links (wallet, My Resellers, All products) get the same back button
    def other(m):
        attrs = re.sub(r'\s(class=("[^"]*"|\'[^\']*\'|[\w-]+)|style="[^"]*")', "", " " + m.group(1))
        return "<a class=rgback" + attrs + ">" + ARROW + m.group(2).strip() + "</a>"
    for k, t in list(T.items()):
        new, n = re.subn(r"""<a\s((?:\{\{.*?\}\}|\{%.*?%\}|[^<>{])*)>\s*(?:\{\{\s*ic\('back'[^}]*\}\}\s*(My Resellers|All products)|(Back to wallet))\s*</a>""",
                         lambda m: other(type("M", (), {"group": lambda s, i: m.group(1) if i == 1 else (m.group(2) or m.group(3))})()), t)
        if n:
            T[k] = new.replace("{% block c %}", "{% block c %}" + BACK, 1)
            print("back button:", k)

    # Telegram messages (they use inr) always show dollars only, even when the admin's action sent them
    A.inr = lambda v: "%s$%.2f" % ("-" if float(v or 0) < 0 else "", abs(float(v or 0)) / rate())
