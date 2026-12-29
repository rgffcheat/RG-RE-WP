"""Private reseller-only security: Telegram link -> new-device code (remembered permanently) -> login OTP on later logins."""
import hashlib, html, re, secrets, threading, time, sys
from flask import request, session, redirect, render_template, flash

CODE_MIN = 10
FOREVER = 4102444800            # a verified browser stays verified (until the password changes)


def _fp(r):                     # does not depend on SECRET_KEY, so it survives redeploys and restores
    return hashlib.sha256(r["pw"].encode()).hexdigest()[:32]
LINE = "\u2501" * 18


def install(A):
    q, esc = A.q, A.esc
    for sql in ("CREATE TABLE IF NOT EXISTS sec_code(rid INTEGER PRIMARY KEY,h TEXT,exp INTEGER,tries INTEGER)",
                "CREATE TABLE IF NOT EXISTS sec_trust(rid INTEGER,dev TEXT,fp TEXT,exp INTEGER,PRIMARY KEY(rid,dev))",
                "CREATE TABLE IF NOT EXISTS sec_contact(rid INTEGER PRIMARY KEY,tg_user TEXT)",
                "CREATE TABLE IF NOT EXISTS sec_pref(rid INTEGER PRIMARY KEY,otp_off INTEGER)",
                "CREATE TABLE IF NOT EXISTS sec_log(id INTEGER PRIMARY KEY,ts INTEGER,who TEXT,kind TEXT,ip TEXT,loc TEXT,ua TEXT)"):
        with A.app.app_context():
            q(sql, commit=True)

    def info():
        ip = request.remote_addr or "?"
        loc = "Unknown"
        try:                                              # approximate, from the IP address
            import requests
            j = requests.get("https://ipwho.is/" + ip, timeout=4).json()
            if j.get("success"):
                loc = ", ".join(x for x in (j.get("city"), j.get("region"), j.get("country")) if x) or loc
        except Exception:
            pass
        return dict(ip=ip, loc=loc, ua=request.headers.get("User-Agent", "")[:250], ts=int(time.time()))

    def log(r, kind, i):
        q("INSERT INTO sec_log(ts,who,kind,ip,loc,ua) VALUES(?,?,?,?,?,?)",
          (i["ts"], r["username"], kind, i["ip"], i["loc"], i["ua"]), commit=True)

    def details(i):
        return ("\U0001F534 <b>IP Address:</b> <code>%s</code>\n\U0001F3E0 <b>Location:</b> %s\n"
                "\u23F1 <b>Date &amp; Time:</b> %s\n\U0001F4F1 <b>Device:</b> %s"
                % (esc(i["ip"]), esc(i["loc"]), A.fmt(i["ts"]), esc(i["ua"])))

    def wrap(title, body):
        return "<blockquote>%s</blockquote>\n%s\n\n%s\n\n%s\u27A4\n\U0001F6AB <i>Protected By %s Security System</i>" % (
            title, LINE, body, LINE, esc(A.brand_name()))

    def tell_admin(r, text, chat=None):
        adm = A.tg_admin()
        if adm and str(adm) != str(chat or ""):
            A.bot.send(adm, "\U0001F464 <b>Reseller:</b> %s\n%s" % (esc(r["username"]), text), what="security (%s)" % r["username"])

    def new_code(r, p):
        """Send a fresh code. Returns True only if Telegram accepted it."""
        if A.rl_blocked("sec-send:%d" % r["id"], 5, 600):
            flash("Too many codes requested. Wait 10 minutes.", "err")
            return False
        A.rl_hit("sec-send:%d" % r["id"])
        i = info()
        if p["kind"] == "device":
            code = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(2)) + "%04d" % secrets.randbelow(10000)
            title, extra = "\U0001F6E1 <b>Security Verification</b>", "\n\u23F1 <b>Access validity:</b> this device is remembered"
        else:
            code, title, extra = "%06d" % secrets.randbelow(1000000), "\U0001F510 <b>Login OTP</b>", ""
        body = ("\U0001F511 <b>Security Code</b>\n\u2193\n<blockquote><code>%%s</code></blockquote>\n"
                "Code expires in %d minutes.%s\n\n\U0001F6AB <b>VERIFICATION DETAILS</b>\n%s\n\n"
                "\U0001F6E1 Keep this code private. Our team will never ask for it." % (CODE_MIN, extra, details(i)))
        ok, err = A.bot.send_now(p["chat"], wrap(title, body % code), what="code (%s)" % r["username"])
        if not ok:
            flash("Could not send the code to Telegram: %s. Press START in the bot and try again." % err, "err")
            return False
        q("INSERT OR REPLACE INTO sec_code(rid,h,exp,tries) VALUES(?,?,?,0)",
          (r["id"], A.otp_hash(r["id"], code), i["ts"] + CODE_MIN * 60), commit=True)
        tell_admin(r, wrap(title, body % "HIDDEN"), p["chat"])
        log(r, "code sent (%s)" % p["kind"], i)
        return True

    def contact_of(rid):
        x = q("SELECT tg_user FROM sec_contact WHERE rid=?", (rid,), one=True)
        return x["tg_user"] if x else ""

    def check_contact(chat, name):
        """Error text, or '' when fine. Telegram itself confirms the username belongs to this Chat ID."""
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", name):
            return "Enter your real Telegram username, for example @yourname."
        try:
            import requests
            j = requests.get("https://api.telegram.org/bot%s/getChat" % A.bot.get_token(), params={"chat_id": chat}, timeout=6).json()
        except Exception:
            return ""
        if not j.get("ok"):
            return ""
        real = j["result"].get("username") or ""
        if real.lower() != name.lower():
            return "This username does not match your Chat ID. Set a username in Telegram and enter that exact one."
        return ""

    def after_password(r, dev):
        session.clear()
        chat = (r["tg_chat"] or "").strip()
        t = q("SELECT * FROM sec_trust WHERE rid=? AND dev=?", (r["id"], dev), one=True)
        trusted = bool(chat and t and t["fp"] in (_fp(r), A.pw_fp(r)))     # pw_fp: rows saved by the old version
        off = q("SELECT otp_off FROM sec_pref WHERE rid=?", (r["id"],), one=True)
        p = dict(rid=r["id"], dev=dev, ts=int(time.time()), kind="login" if trusted else "device", chat=chat)
        if trusted and off and off["otp_off"] and contact_of(r["id"]):
            return enter(r, p)
        session["sec_pre"] = p
        if not chat or not contact_of(r["id"]):
            return "/login/link"
        return "/login/code" if new_code(r, p) else "/login/link"

    def enter(r, p):
        i = info()
        url = A.finish_login(r, p["dev"])
        session["sec"] = 1
        log(r, "login success", i)
        if p["kind"] == "device":
            q("INSERT OR REPLACE INTO sec_trust(rid,dev,fp,exp) VALUES(?,?,?,?)", (r["id"], p["dev"], _fp(r), FOREVER), commit=True)
            title, extra = "\u2705 <b>ACCESS GRANTED SUCCESSFULLY</b>", (
                "\n\n\U0001F6AB <b>SECURITY INFO</b>\n\U0001F6E1 Your browser access is securely verified\n"
                "\U0001F6E1 Verification is asked again only on a new device or after a password change")
        else:
            title, extra = "\u2705 <b>LOGIN SUCCESSFUL</b>", ""
        text = wrap(title, "\U0001F389 <b>Welcome! Your session is now active</b>\n\n" + details(i) + extra)
        if p["chat"]:
            A.bot.send(p["chat"], text, what="login notice (%s)" % r["username"])
        tell_admin(r, text, p["chat"])
        return url

    def pending():
        p = session.get("sec_pre")
        if not p or time.time() - p["ts"] > 900 or request.cookies.get("rgd") != p["dev"]:
            return None, None
        r = q("SELECT * FROM resellers WHERE id=? AND active=1 AND deleted=0", (p["rid"],), one=True)
        return (r, p) if r and not A.acct_blocked(r) else (None, None)

    @A.app.route("/login/link", methods=["GET", "POST"])
    def sec_link():
        r, p = pending()
        if not r:
            return redirect("/login")
        saved = (r["tg_chat"] or "").strip()
        if request.method == "POST":
            chat = saved or request.form.get("chat_id", "").strip()
            if not chat.lstrip("-").isdigit() or not 5 <= len(chat) <= 16:
                flash("Chat ID must be numbers only.", "err")
            elif q("SELECT 1 FROM resellers WHERE tg_chat=? AND id<>? AND deleted=0", (chat, r["id"]), one=True):
                flash("This Telegram account is linked to another account.", "err")
            elif not contact_of(r["id"]) and (bad := check_contact(chat, request.form.get("tg_user", "").strip().lstrip("@"))):
                flash(bad, "err")
            else:
                p = dict(p, chat=chat, contact=request.form.get("tg_user", "").strip().lstrip("@"))
                session["sec_pre"] = p
                if new_code(r, p):
                    return redirect("/login/code")
        return render_template("sec_link.html", title="Link Telegram", who=r["username"], uid=r["id"],
                               linked=bool(saved), has_contact=bool(contact_of(r["id"])), bot_name=A.tg_bot_username())

    @A.app.route("/login/code", methods=["GET", "POST"])
    def sec_code():
        r, p = pending()
        if not r or not p["chat"]:
            return redirect("/login")
        if request.method == "POST":
            c = q("SELECT * FROM sec_code WHERE rid=?", (r["id"],), one=True)
            if request.form.get("action") == "resend":
                if new_code(r, p):
                    flash("A new code was sent.", "ok")
            elif not c or c["exp"] < time.time() or c["tries"] >= 5:
                flash("Code expired or too many tries. Press Resend.", "err")
            elif A.same(c["h"], A.otp_hash(r["id"], request.form.get("code", "").strip().upper())):
                q("DELETE FROM sec_code WHERE rid=?", (r["id"],), commit=True)
                q("UPDATE resellers SET tg_chat=? WHERE id=?", (p["chat"], r["id"]), commit=True)   # saved only after proof
                if p.get("contact"):
                    q("INSERT OR REPLACE INTO sec_contact(rid,tg_user) VALUES(?,?)", (r["id"], p["contact"]), commit=True)
                return redirect(enter(r, p))
            else:
                q("UPDATE sec_code SET tries=tries+1 WHERE rid=?", (r["id"],), commit=True)
                flash("Wrong code.", "err")
        return render_template("sec_code.html", title="Verification", kind=p["kind"], mask=A.mask_id(p["chat"]))

    @A.app.route("/security/login-otp", methods=["POST"])
    @A.reseller_required
    def sec_toggle():
        r, off = request.r, 1 if request.form.get("off") == "1" else 0
        if A.rl_blocked("sec-pw:%d" % r["id"], 5, 600) or not A.check_password_hash(r["pw"], request.form.get("password", "")):
            A.rl_hit("sec-pw:%d" % r["id"])
            flash("Wrong password.", "err")
        else:
            q("INSERT OR REPLACE INTO sec_pref(rid,otp_off) VALUES(?,?)", (r["id"], off), commit=True)
            text = "\U0001F510 <b>Login OTP turned %s</b>\n%s" % ("OFF" if off else "ON", details(info()))
            if r["tg_chat"]:
                A.bot.send(r["tg_chat"], text, what="otp setting")
            tell_admin(r, text, r["tg_chat"])
            flash("Login OTP is now %s." % ("OFF" if off else "ON"), "ok")
        return redirect("/settings")

    @A.app.route("/admin/login-log")
    @A.admin_required
    def sec_admin_log():
        return render_template("sec_log.html", rows=q("SELECT * FROM sec_log ORDER BY id DESC LIMIT 300"), page="loginlog")

    def otp_is_off():
        x = q("SELECT otp_off FROM sec_pref WHERE rid=?", (session.get("rid", 0),), one=True)
        return bool(x and x["otp_off"])

    @A.app.before_request
    def _sec_gate():                      # any session not made by this system (old ones, user accounts) is ended
        if session.get("rid") and not session.get("sec"):
            session.clear()

    @A.app.after_request
    def _keep_device(resp):           # browsers expire cookies: renew the device cookie while it is in use
        dev = request.cookies.get("rgd", "")
        if session.get("rid") and request.method == "GET" and request.path == "/dashboard" and re.fullmatch(r"[0-9a-f]{32}", dev):
            resp.set_cookie("rgd", dev, max_age=34560000, httponly=True, samesite="Lax", secure=request.is_secure)
        return resp

    A.app.jinja_env.globals.update(contact_of=contact_of)

    # ---- admin copies only: a "Contact" line under the reseller's name (purchase, login, balance, delivery failed ...)
    who_re = re.compile(r"(?:(?:Reseller|Buyer|User|Bought by):(?:</b>)?\s*(?:<b>)?|^\U0001F464 <b>)([^<\n]+)")

    def with_contact(text):
        out, done = [], set()
        for line in text.split("\n"):
            out.append(line)
            m = who_re.search(line)
            if not m:
                continue
            name = html.unescape(m.group(1)).split(" (")[0].strip()
            with A.app.app_context():
                r = q("SELECT id,tg_chat FROM resellers WHERE username=? AND deleted=0", (name,), one=True)
                if not r or r["id"] in done:
                    continue
                done.add(r["id"])
                u, chat = contact_of(r["id"]), (r["tg_chat"] or "").strip()
            if u:
                out.append("\U0001F4E9 <b>Contact:</b> @%s" % u)
            elif chat:
                out.append('\U0001F4E9 <b>Contact:</b> <a href="tg://user?id=%s">Open chat</a>' % chat)
            else:
                out.append("\U0001F4E9 <b>Contact:</b> not added yet")
        return "\n".join(out)

    raw_send = A.bot._send

    def _send(chat_id, text, buttons):
        try:
            if str(chat_id) == str(A.tg_admin()):
                text = with_contact(text)
        except Exception as e:
            print("[contact] %s" % type(e).__name__)
        return raw_send(chat_id, text, buttons)
    A.bot._send = _send
    A.next_step = lambda r, dev, fresh=False: after_password(r, dev)
    A.signup_on = lambda: False
    A.google_on = lambda: False
    A.app.jinja_env.globals.update(google_on=A.google_on, otp_is_off=otp_is_off, fmt_ts=A.fmt)

    T = A.TEMPLATES
    head = T["login.html"].split("<body>")[0] + "<body><main class='hud login'><section class=panel><div class=in>"
    head += "{% with m=get_flashed_messages(with_categories=true) %}{% for c,t in m %}<div class='flash {{c}}'>{{t}}</div>{% endfor %}{% endwith %}"
    foot = "<a class=alt href='/login/cancel'>Back to login</a></div></section></main></body></html>"
    T["sec_link.html"] = head + """<h1>Link Telegram</h1><p class=lead>{% if linked and not has_contact %}Add your Telegram username so we can contact you.{% elif linked %}The code could not be sent. Open the bot, press START, then try again.{% else %}<b>Your account is not linked with Telegram.</b>{% endif %}</p>
<p>Username: <b>{{who}}</b><br>User ID: <b>{{uid}}</b></p>
{% if not linked %}<p class=lead>1. Open our bot{% if bot_name %} @{{bot_name}}{% endif %} and press START.<br>2. Copy the Chat ID it shows.<br>3. Paste it below.</p>{% endif %}
{% if bot_name %}<a class=mk href="https://t.me/{{bot_name}}" target=_blank rel=noopener>Open Telegram bot</a>{% endif %}
<form method=post>{% if not linked %}<label class=mono for=c>Telegram Chat ID</label><div class=fld><input id=c name=chat_id inputmode=numeric required placeholder="Paste Chat ID"></div>{% endif %}{% if not has_contact %}<label class=mono for=tu>Telegram Username (for support)</label><div class=fld><input id=tu name=tg_user required autocapitalize=off placeholder="@yourusername"></div><p class=lead>Enter your real Telegram username. If there is any problem with your account, our support team will contact you there.</p>{% endif %}<button class=cta>Send code</button></form>""" + foot
    T["sec_code.html"] = head + """<h1>{{'Verify this device' if kind=='device' else 'Login OTP'}}</h1><p class=lead>Enter the code sent to Telegram {{mask}}.</p>
<form method=post><div class=fld><input name=code required autofocus autocomplete=one-time-code autocapitalize=characters maxlength=8 placeholder="Paste code" aria-label="Code"></div><button class=cta>Verify</button></form>
<form method=post><input type=hidden name=action value=resend><button class="cta">Resend code</button></form>""" + foot
    card = """<div class=card><h3>Login OTP</h3><p class=mu>Status: <b>{{'OFF' if otp_is_off() else 'ON'}}</b>. A new device always needs a Telegram code, even when this is off.</p>
<form method=post action="/security/login-otp"><input type=hidden name=off value="{{'0' if otp_is_off() else '1'}}"><input type=password name=password placeholder="Current password" required autocomplete=current-password><button>Turn {{'ON' if otp_is_off() else 'OFF'}}</button></form></div>"""
    s = T["settings.html"]
    k = s.rindex("{% endblock %}")
    T["settings.html"] = s[:k] + card + s[k:]
    T["admin_accounts.html"] = T["admin_accounts.html"].replace("<td>{{x.username}}", "<td>{{x.username}}{% if contact_of(x.id) %}<br><a href='https://t.me/{{contact_of(x.id)}}' target=_blank rel=noopener>@{{contact_of(x.id)}}</a>{% endif %}", 1)
    T["sec_log.html"] = """{% extends 'abase.html' %}{% block c %}<h2>Login log</h2><div class="card tw"><table><tr><th>Time</th><th>Reseller</th><th>Event</th><th>IP</th><th>Location</th><th>Device</th></tr>
{% for x in rows %}<tr><td>{{fmt_ts(x.ts)}}</td><td>{{x.who}}</td><td>{{x.kind}}</td><td><code>{{x.ip}}</code></td><td>{{x.loc}}</td><td class=mu>{{x.ua}}</td></tr>{% else %}<tr><td colspan=6>No logins yet</td></tr>{% endfor %}</table></div>{% endblock %}"""
    T["abase.html"] = T["abase.html"].replace('<a href="/admin/backup"', '<a href="/admin/login-log">Login Log</a><a href="/admin/backup"', 1)
