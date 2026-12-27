"""v41: change usernames + ban with a written reason that the banned account sees."""
import re
from flask import request, session, redirect, flash

A = None


def message(r):
    x = A.q("SELECT reason FROM ban_reason WHERE rid=?", (r["id"],), one=True)
    return "Your account is banned." + (" Reason: %s" % x["reason"] if x else " Please contact support.")


def install(app_module):
    global A
    A = app_module
    q = A.q
    with A.app.app_context():
        q("CREATE TABLE IF NOT EXISTS ban_reason(rid INTEGER PRIMARY KEY,reason TEXT)", commit=True)
        q("CREATE TRIGGER IF NOT EXISTS unban_clear AFTER UPDATE OF active,sub_ban ON resellers "
          "WHEN NEW.active=1 AND IFNULL(NEW.sub_ban,0)=0 BEGIN DELETE FROM ban_reason WHERE rid=NEW.id; END", commit=True)

    def rename(rid, back):
        name = request.form.get("username", "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_.\-]{3,24}", name):
            flash("Username: 3-24 characters, only letters, numbers, _ . -", "err")
        elif name.upper() == A.ADMIN_USER.upper() or q(
                "SELECT 1 FROM resellers WHERE lower(username)=lower(?) AND id<>?", (name, rid), one=True):
            flash("This username is not available", "err")
        else:
            q("UPDATE resellers SET username=? WHERE id=?", (name, rid), commit=True)
            flash("Username changed to %s. Use it for the next login." % name, "ok")
        return redirect(back)

    @A.app.route("/settings/username", methods=["POST"])
    @A.reseller_required
    def my_username():
        r, key = request.r, "pw:%d" % request.r["id"]
        if A.rl_blocked(key, 5, 600) or not A.check_password_hash(r["pw"], request.form.get("password", "")):
            A.rl_hit(key)
            flash("Current password is wrong", "err")
            return redirect("/settings")
        return rename(r["id"], "/settings")

    @A.app.route("/admin/username/<int:rid>", methods=["POST"])
    @A.admin_required
    def admin_username(rid):
        return rename(rid, "/admin/reseller/%d" % rid)

    @A.app.route("/sub/<int:cid>/username", methods=["POST"])
    @A.reseller_only
    def sub_username(cid):
        if not q("SELECT 1 FROM resellers WHERE id=? AND parent_id=? AND deleted=0", (cid, request.r["id"]), one=True):
            return redirect("/dashboard")
        return rename(cid, "/sub/%d" % cid)

    @A.app.after_request
    def save_reason(resp):
        why = request.form.get("ban_reason", "").strip()[:200] if request.method == "POST" else ""
        v = request.view_args or {}
        rid = v.get("rid") or v.get("cid")
        if why and rid and resp.status_code < 400:
            r = q("SELECT * FROM resellers WHERE id=?", (rid,), one=True)
            mine = r and (session.get("admin") or (session.get("rid") and r["parent_id"] == session["rid"]))
            if mine and (not r["active"] or r["sub_ban"]):
                q("INSERT OR REPLACE INTO ban_reason(rid,reason) VALUES(?,?)", (rid, why), commit=True)
        return resp

    T = A.TEMPLATES
    # every Ban button asks for the reason first
    ask = """<script>document.addEventListener('submit',function(e){var f=e.target,b=e.submitter||f.querySelector('button'),
a=f.getAttribute('action')||'',h=f.querySelector('[name=action]');
if(e.defaultPrevented||!(/\\/ban$/.test(a)||(h&&h.value==='ban')||(h&&h.value==='toggle'&&b&&/\\b(ban account|disable account)/i.test(b.textContent))))return;
var w=prompt('Why are you banning this account? The user will see this reason.');
if(w===null||!w.trim()){e.preventDefault();return}
var i=f.querySelector('[name=ban_reason]')||f.appendChild(document.createElement('input'));i.type='hidden';i.name='ban_reason';i.value=w.trim()});</script>"""
    for k in ("abase.html", "rbase.html"):
        T[k] = T[k].replace("</body>", ask + "</body>", 1)

    def add(tpl, html):
        t = T[tpl]
        i = t.rindex("{% endblock %}")
        T[tpl] = t[:i] + html + t[i:]

    def card(action, value, extra=""):
        return ('<div class=card><h3>Change username</h3><form method=post action="%s">'
                '<input name=username value="%s" minlength=3 maxlength=24 required autocapitalize=off aria-label="New username">%s'
                '<button>Save username</button></form></div>' % (action, value, extra))

    add("settings.html", card("/settings/username", "{{r.username}}",
        '<input type=password name=password placeholder="Current password" required autocomplete=current-password>'))
    add("admin_reseller.html", card("/admin/username/{{r.id}}", "{{r.username}}"))
    add("sub_manage.html", card("/sub/{{ch.id}}/username", "{{ch.username}}"))
