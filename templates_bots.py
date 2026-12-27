"""Pages for Bot Make v2 (plans -> buy with wallet -> create form -> panel link).
install(T, _P) is called from templates_ui2.py before the admin menu is turned into the hamburger drawer."""

BOT_ICON = ('<rect width="18" height="10" x="3" y="11" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4"/>'
            '<line x1="8" x2="8" y1="16" y2="16"/><line x1="16" x2="16" y1="16" y2="16"/>')

_CSS = """<style>
.bm{max-width:880px;margin:0 auto}
.bm h1{font:italic 800 38px 'Barlow Condensed',sans-serif;text-transform:uppercase;margin:6px 0 2px;line-height:1}
.bm .box,.bm .card{background:var(--pn);border:1px solid var(--ln);padding:18px;margin:14px 0}
.bm .wal{display:flex;justify-content:space-between;align-items:center;gap:12px;border-left:4px solid var(--ac)}
.bm .wal b,.bm .price{display:block;font:italic 800 34px 'Barlow Condensed',sans-serif;color:var(--t1)}
.bm a.ghost{color:var(--tx);text-decoration:none;border:1px solid var(--ac2);padding:10px 16px;font-weight:600;white-space:nowrap}
.pg{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin-top:14px}
.pg a{display:flex;flex-direction:column;border:1px solid var(--ln);background:rgba(127,140,150,.05);color:var(--tx);text-decoration:none}
.pg a.best{border:2px solid var(--ac);grid-column:1/-1}
html body .bm .bmo .ic{color:#0a0f05!important}
.pg .d{padding:9px 12px;border-bottom:1px solid var(--ln);font:700 18px 'Barlow Condensed',sans-serif;letter-spacing:.1em;text-transform:uppercase;display:flex;justify-content:space-between;gap:6px}
.pg a.best .d{background:var(--ac);color:#0a0f05}
.pg .price{padding:14px 12px 0;font-size:36px}.pg .s{padding:0 12px;font-size:12px;color:var(--mu);min-height:34px}
.pg .go{margin:12px;padding:11px;text-align:center;border:1px solid var(--ac);font:700 16px 'Barlow Condensed',sans-serif;letter-spacing:.12em;text-transform:uppercase}
.pg a.best .go,.pg a:hover .go{background:var(--ac);color:#0a0f05}
.bhd{display:flex;gap:14px;align-items:center}.bhd .av{width:54px;height:54px;display:grid;place-items:center;border:1px solid var(--ac2);color:var(--t2);flex:none}
.bhd h3{margin:0;font-size:24px;overflow-wrap:anywhere}
.led{display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:700}.led::before{content:"";width:9px;height:9px;background:currentColor;box-shadow:0 0 9px currentColor}
.meter{height:8px;background:rgba(127,140,150,.2);margin:8px 0 2px}.meter i{display:block;height:100%;background:var(--ac)}
.bmo{display:flex;justify-content:center;align-items:center;gap:10px;margin-top:16px;padding:16px;background:var(--ac);color:#0a0f05!important;text-decoration:none;font:700 19px 'Barlow Condensed',sans-serif;letter-spacing:.14em}
.bmi{margin-top:14px;border:1px solid var(--ln);font-size:13.5px}.bmi>div{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 12px}.bmi>div+div{border-top:1px solid var(--ln)}
.bmi>div>span:first-child{color:var(--mu);flex:none}.bmi code,.bmi .lnk{overflow-wrap:anywhere;text-align:right}
.bmi .v{display:flex;align-items:center;gap:8px;justify-content:flex-end;min-width:0}
html body .bm button.mini:not(#_){padding:5px 10px;font-size:12px;background:transparent;color:var(--tx);border:1px solid var(--ln);flex:none}
.bact{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-top:12px}
html body .bm .bact button:not(#_){width:100%;min-height:46px;background:transparent;color:var(--tx);border:1px solid var(--ac2)}
html body .bm .bact button.go:not(#_){background:var(--ac);color:#0a0f05;border-color:var(--ac)}
html body .bm .bact button.warn:not(#_){border-color:#f5b83d}
html body .bm button.del:not(#_){width:100%;margin-top:14px;background:transparent;color:#ff6b7a;border:1px solid rgba(255,107,122,.5)}
.bed>summary{cursor:pointer;list-style:none;text-align:center;margin-top:10px;padding:12px;border:1px solid var(--ln);font-weight:700}
.sub{margin:18px 0 0;font:700 17px 'Barlow Condensed',sans-serif;letter-spacing:.12em;text-transform:uppercase}
.bmk{margin-top:10px;word-break:break-all}
.bmf label{display:block;margin:14px 0 4px;font-size:13px;color:var(--mu)}.bmf input{width:100%}
.bmn{margin-top:14px;padding:12px;border-left:3px solid var(--ac2);background:rgba(127,140,150,.08);font-size:13px;line-height:1.55}
</style>"""

RESELLER_PAGE = r"""{% extends 'rbase.html' %}{% block c %}""" + _CSS + r"""<div class=bm>
<h1>Bot Make</h1><div class=mu>Your own Telegram shop bot. Buy a plan, create it, control it here.</div>
<div class="box wal"><div><span class=mu>Wallet balance</span><b>{{r.balance|cur}}</b></div><a class=ghost href="/wallet">Add money</a></div>

{% if slots %}<div class=card id=slots><h3>Paid: create your bot now</h3>
{% for s in slots %}<div class=bmi><div><span><b>{{s.plan_days|daystxt}}</b> bot, paid {{s.price|cur}}</span></div></div><a class=bmo href="/bot-make/new/{{s.id}}">CREATE NOW</a>{% endfor %}</div>{% endif %}

{% for b in bots %}{% set s=states[b.instance_id] %}{% set e=envs[b.instance_id] %}
{% set left=[((b.expires_at-now)/86400),0]|max %}{% set pct=[(left*100/([b.plan_days,1]|max)),100]|min %}
<div class=card id="bot-{{b.instance_id}}">
<div class=bhd><span class=av>{{ic('bot',28)}}</span><div><h3>{{b.bot_name}}</h3>
<span class=led style="color:{{'var(--t1)' if s=='running' else '#ff6b7a' if s in ('stopped','expired') else '#f5b83d'}}">{{'Running' if s=='running' else 'Starting' if s=='starting' else 'Stopped' if s=='stopped' else 'Expired' if s=='expired' else 'Restarting'}}</span></div></div>
<div class=meter style="margin-top:16px"><i style="width:{{pct|round(0)}}%"></i></div>
<div class=mu><b>{{b.expires_at|leftxt}}</b>, valid until {{b.expires_at|dt}}</div>
{% if s=='expired' %}<div class="flash err" style="margin-top:12px"><b>Plan expired.</b> Your bot is stopped and its panel is offline. Renew below, all your data is kept.</div>
{% else %}<a class=bmo href="/b/{{b.instance_id}}/" target=_blank rel=noopener>OPEN ADMIN PANEL {{ic('arrow',20)}}</a>{% endif %}

<div class=bmi>
<div><span>Panel link</span><span class=v><span class=lnk data-p="/b/{{b.instance_id}}/"></span><button type=button class=mini onclick="var t=location.origin+this.parentNode.querySelector('.lnk').dataset.p;navigator.clipboard&&navigator.clipboard.writeText(t);this.textContent='Copied'">Copy</button></span></div>
<div><span>Username</span><span class=v><code>{{b.panel_user}}</code><button type=button class=mini data-c="{{b.panel_user}}" onclick="navigator.clipboard&&navigator.clipboard.writeText(this.dataset.c);this.textContent='Copied'">Copy</button></span></div>
<div><span>Password</span><span class=v><code class=pw data-v="{{e.get('panel_pass','')}}">••••••••</code><button type=button class=mini onclick="var c=this.parentNode.querySelector('.pw'),h=c.textContent.charAt(0)==='•';c.textContent=h?c.dataset.v:'••••••••';this.textContent=h?'Hide':'Show'">Show</button><button type=button class=mini onclick="navigator.clipboard&&navigator.clipboard.writeText(this.parentNode.querySelector('.pw').dataset.v);this.textContent='Copied'">Copy</button></span></div>
<div><span>Admin chat ID</span><code>{{b.admin_id}}</code></div>
<div><span>Plan</span><b>{{b.plan_days|daystxt}}</b></div>
</div>

<div class=sub>Controls</div>
<div class=bact>
{% if s!='expired' %}{% if s=='stopped' %}<form method=post action="/bot-make/{{b.instance_id}}/start"><button class=go>Start bot</button></form>
{% else %}<form method=post action="/bot-make/{{b.instance_id}}/restart"><button>Restart</button></form>
<form method=post action="/bot-make/{{b.instance_id}}/stop" onsubmit="return confirm('Stop your bot? Customers cannot use it until you start it again.')"><button class=warn>Stop bot</button></form>{% endif %}{% endif %}</div>
<details class=bed><summary>Edit name / username / password</summary>
<form method=post action="/bot-make/{{b.instance_id}}/settings" class=bmf>
<label>Shop name</label><input name=name maxlength=40 required value="{{b.bot_name}}" autocomplete=off>
<label>Telegram chat ID (admin)</label><input name=chat_id required inputmode=numeric pattern="[0-9]{5,15}" value="{{b.admin_id}}" autocomplete=off>
<label>Admin panel username</label><input name=panel_user required minlength=3 maxlength=32 value="{{b.panel_user}}" autocomplete=off autocapitalize=off spellcheck=false>
<label>New panel password (leave empty to keep the old one)</label><input name=panel_pass type=password minlength=6 maxlength=64 autocomplete=new-password>
<button class=genb style="margin-top:14px">SAVE &amp; APPLY</button></form>
<div class=mu style="margin-top:6px">The bot restarts for a few seconds so the new name shows everywhere.</div></details>

{% if plans %}<div class=sub>Renew</div><div class=mu>Days are added to your bot{% if s!='expired' %} after the current end date{% endif %}.</div>
<div class=pg>{% for p in plans %}<a href="/bot-make/{{b.instance_id}}/renew/{{p.id}}"><span class=d>+{{p.days|daystxt}}</span><span class=price>{{p.price|cur}}</span><span class=go>Renew</span></a>{% endfor %}</div>{% endif %}

{% if s!='expired' %}<div class=bmn><b>Next step:</b> open the panel, log in with the username and password above, go to <b>Bot Token</b> in the menu and paste the token you got from <b>@BotFather</b>.</div>{% endif %}
<form method=post action="/bot-make/{{b.instance_id}}/delete" onsubmit="return confirm('DELETE this bot? All its data is removed forever and no money is refunded.')"><button class=del>Delete bot</button></form>
{% if s in ('starting','down','gaveup') %}<script>setTimeout(function(){(window.rgReload?rgReload():location.reload())},6000)</script>{% endif %}
</div>{% endfor %}
<script>document.querySelectorAll('.lnk').forEach(function(x){x.textContent=location.origin+x.dataset.p})</script>

<div class=card><h3>Buy a bot</h3>
{% if full %}<div class=hint>Bot creation is full right now. Please contact the admin.</div>
{% elif not plans %}<div class=hint>No bot plan is available yet. Please contact the admin.</div>
{% else %}<div class=mu>Money is taken only after you press Confirm on the next page.</div>
{% set x=namespace(low=none,high=0) %}{% for p in plans %}{% set d=p.price/p.days %}{% if x.low is none or d<x.low %}{% set x.low=d %}{% endif %}{% if d>x.high %}{% set x.high=d %}{% endif %}{% endfor %}
<div class=pg>{% for p in plans %}{% set d=p.price/p.days %}{% set top=plans|length>1 and d==x.low %}{% set save=((1-d/x.high)*100)|round|int if x.high else 0 %}
<a href="/bot-make/buy/{{p.id}}" class="{{'best' if top}}"><span class=d>{{p.days|daystxt}}{% if top %}<span>Best</span>{% endif %}</span><span class=price>{{p.price|cur}}</span><span class=s>{{d|cur}} per day{% if save>0 %}<br>Save {{save}}%{% endif %}</span><span class=go>Buy now</span></a>{% endfor %}</div>{% endif %}</div>
</div>{% endblock %}"""

BUY_PAGE = r"""{% extends 'rbase.html' %}{% block c %}""" + _CSS + r"""<div class=bm>
<h1>Confirm Purchase</h1>
<div class=card><h3>{{plan.days|daystxt}} bot</h3>
<div class=bmi>
<div><span>Plan</span><b>{{plan.days|daystxt}}</b></div>
<div><span>Price</span><b>{{plan.price|cur}}</b></div>
<div><span>Your wallet</span><b>{{r.balance|cur}}</b></div>
<div><span>Wallet after payment</span><b {% if not enough %}style="color:#fb7185"{% endif %}>{{(r.balance-plan.price)|cur if enough else 'not enough'}}</b></div>
</div>
{% if enough %}
<form method=post><input type=hidden name=nonce value="{{nonce}}">
<button class=genb style="font-size:16px;letter-spacing:.06em" onclick="this.form.dataset.go=1">{{ic('check',20)}} CONFIRM &amp; PAY {{plan.price|cur}}</button></form>
<div class=mu style="margin-top:10px">{{plan.price|cur}} is taken from your wallet right now. Next you give your shop name and your Telegram chat ID.</div>
{% else %}
<div class="flash err" style="margin-top:12px">Your wallet has not enough money for this plan.</div>
<a class="btn" href="/wallet" style="margin-top:10px">Add money to wallet</a>
{% endif %}
<a class="btn o" href="/bot-make" style="margin-top:12px;background:none;border:1px solid var(--bd);box-shadow:none">Cancel</a>
</div>
</div>{% endblock %}"""

NEW_PAGE = r"""{% extends 'rbase.html' %}{% block c %}""" + _CSS + r"""<div class=bm>
<h1>Create Your Bot</h1>
<div class=card><h3>{{o.plan_days|daystxt}} bot - paid {{o.price|cur}}</h3>
<form method=post class=bmf id=bmf>
<label>Shop name <span class=mu>(this name appears everywhere inside your bot, from A to Z)</span></label>
<input name=name maxlength=40 required placeholder="e.g. My Cheat Shop" value="{{f.get('name','')}}" autocomplete=off>
<label>Telegram chat ID <span class=mu>(your numeric Telegram ID - this account becomes the bot's admin)</span></label>
<input name=chat_id required inputmode=numeric pattern="[0-9]{5,15}" placeholder="e.g. 123456789" value="{{f.get('chat_id','')}}" autocomplete=off>
<label>Admin panel username</label>
<input name=panel_user required minlength=3 maxlength=32 placeholder="e.g. myshop" value="{{f.get('panel_user','')}}" autocomplete=off autocapitalize=off spellcheck=false>
<label>Admin panel password <span class=mu>(at least 6 characters)</span></label>
<input name=panel_pass id=pp type=password required minlength=6 maxlength=64 autocomplete=new-password>
<label style="display:flex;align-items:center;gap:8px;margin-top:8px"><input type=checkbox style="width:auto" onclick="document.getElementById('pp').type=this.checked?'text':'password'"> show password</label>
<button class=genb id=bmb style="margin-top:18px">{{ic('bot',20)}} CREATE BOT</button>
</form>
<div class=bmn>After you press CREATE, your <b>admin panel link</b> appears. Make a bot in <b>@BotFather</b> if you do not have one yet - you paste its token inside the panel.</div>
<script>document.getElementById('bmf').addEventListener('submit',function(){var b=document.getElementById('bmb');setTimeout(function(){b.disabled=true;b.textContent='Creating... please wait'},0)})</script>
</div>
</div>{% endblock %}"""

RENEW_PAGE = r"""{% extends 'rbase.html' %}{% block c %}""" + _CSS + r"""<div class=bm>
<h1>Renew Bot</h1>
<div class=card><h3>{{b.bot_name}} &nbsp;+&nbsp;{{plan.days|daystxt}}</h3>
<div class=bmi>
<div><span>Now valid until</span><b>{{b.expires_at|dt}} ({{b.expires_at|leftxt}})</b></div>
<div><span>Adding</span><b>{{plan.days|daystxt}}</b></div>
<div><span>New end date</span><b>{{new_end|dt}}</b></div>
<div><span>Price</span><b>{{plan.price|cur}}</b></div>
<div><span>Your wallet</span><b>{{r.balance|cur}}</b></div>
<div><span>Wallet after payment</span><b {% if not enough %}style="color:#fb7185"{% endif %}>{{(r.balance-plan.price)|cur if enough else 'not enough'}}</b></div>
</div>
{% if enough %}
<form method=post><input type=hidden name=nonce value="{{nonce}}">
<button class=genb style="font-size:16px;letter-spacing:.06em">{{ic('check',20)}} CONFIRM &amp; PAY {{plan.price|cur}}</button></form>
<div class=mu style="margin-top:10px">{{plan.price|cur}} is taken from your wallet right now. If the bot is expired it starts again at once.</div>
{% else %}
<div class="flash err" style="margin-top:12px">Your wallet has not enough money for this plan.</div>
<a class="btn" href="/wallet" style="margin-top:10px">Add money to wallet</a>
{% endif %}
<a class="btn o" href="/bot-make#bot-{{b.instance_id}}" style="margin-top:12px;background:none;border:1px solid var(--bd);box-shadow:none">Cancel</a>
</div>
</div>{% endblock %}"""

ADMIN_PAGE = r"""{% extends 'abase.html' %}{% block c %}""" + _CSS + r"""<h2>{{ic('bot',24)}} Reseller Bots</h2>
{% if not code_ok %}<div class="flash err">Bot code is missing - no bot can start. Upload the bot code zip in the card "Bot code" below.</div>{% endif %}

<div class=card><h3>{{ic('bot',20)}} Bot code <span class=mu style="font-weight:400">(upload here - no GitHub needed)</span></h3>
<div class=row style="gap:8px;flex-wrap:wrap;margin-bottom:8px">
{% if code.source=='uploaded' %}<span class=pill style="background:#16a34a;color:#fff;padding:3px 10px;border-radius:99px">Using: UPLOADED code</span>
{% elif code.source=='github' %}<span class=pill style="background:#2563eb;color:#fff;padding:3px 10px;border-radius:99px">Using: folder rgbot (GitHub)</span>
{% else %}<span class=pill style="background:#dc2626;color:#fff;padding:3px 10px;border-radius:99px">Bot code MISSING</span>{% endif %}
{% if code.files %}<span class=mu>{{code.files}} python files, {{code.kb}} KB, start file <code>{{code.main}}</code>{% if code.when %}, changed {{code.when|dt}}{% endif %}</span>{% endif %}</div>
<form method=post action="/admin/bots/code/upload" enctype=multipart/form-data class=row style="gap:8px;flex-wrap:wrap">
<input type=file name=file accept=".zip" required>
<label class=mu style="display:flex;align-items:center;gap:6px"><input type=checkbox name=restart value=1 checked style="width:auto"> restart running bots</label>
<button class=g>Upload bot code</button></form>
<div class=mu style="margin-top:8px">Upload the bot zip (the files of the bot, or the whole folder <code>rgbot</code> zipped). It is checked first (start file + syntax); a broken zip changes nothing. The old code is kept one step back.
Uploaded code is used before the GitHub folder, and it is inside "Backup all bots (.zip)", so Restore brings it back after a redeploy.</div>
<div class=row style="margin-top:8px;gap:8px;flex-wrap:wrap">
{% if code.source!='missing' %}<a href="/admin/bots/code/download"><button type=button class=o>Download current bot code</button></a>{% endif %}
{% if code.source=='uploaded' %}<form method=post action="/admin/bots/code/remove" onsubmit="return confirm('Remove the uploaded code and use the folder rgbot again?')"><button class=r>Remove uploaded code</button></form>{% endif %}</div>
</div>

<div class=card><h3>{{ic('dollar',20)}} Bot plans <span class=mu style="font-weight:400">(what resellers can buy)</span></h3>
<div class=tw><table>
<tr><th>Days</th><th>Price</th><th>On sale</th><th></th></tr>
{% for p in plans %}<tr><form method=post action="/admin/bots/plan/{{p.id}}/save">
<td><b>{{p.days|daystxt}}</b></td>
<td><input name=price type=number step=any min=0 value="{{p.price|money}}" style="width:110px"></td>
<td><input type=checkbox name=active value=1 {{'checked' if p.active}} style="width:auto"></td>
<td style="white-space:nowrap"><button class=g>Save</button></form>
<form method=post action="/admin/bots/plan/{{p.id}}/delete" style="display:inline" onsubmit="return confirm('Delete this plan? Bots already bought stay.')"><button class=r>Delete</button></form></td></tr>
{% else %}<tr><td colspan=4 class=mu>No plan yet - add one below (example: 1 day, 3 days, 7 days, 30 days).</td></tr>{% endfor %}
</table></div>
<form method=post action="/admin/bots/plan/add" class=row style="margin-top:12px;gap:8px;flex-wrap:wrap">
<span class=mu>New plan:</span><input name=days type=number min=1 max=3650 required placeholder="days (7)" style="width:110px">
<input name=price type=number step=any min=0 required placeholder="price" style="width:110px"><button class=g>+ Add plan</button></form>
</div>

<div class=card>
<div class=mu>Every bot also needs a Telegram admin chat ID from its reseller. Your own ID (Admin &gt; Telegram) <code>{{owner or 'not set'}}</code> only gets the "new bot" alerts.</div>
<form method=post class=row style="margin-top:10px"><input type=hidden name=action value=max>
<span class=mu>Max bots (sold + unused):</span><input name=max value="{{maxb}}" inputmode=numeric style="width:90px"><button class=g>Save</button></form>
<form method=post class=row style="margin-top:10px;flex-wrap:wrap;gap:8px"><input type=hidden name=action value=owner>
<span class=mu>Telegram ID for bot alerts + hourly backup:</span><input name=owner_chat value="{{owner_chat}}" inputmode=numeric style="width:160px"><button class=g>Save</button></form>
<div class=row style="margin-top:6px;gap:10px;flex-wrap:wrap"><span class=mu>Every hour a zip of ALL bots (databases + logins) is sent there. Last: <b>{% if bk_last %}{{bk_last|dt}}{% else %}never{% endif %}</b> {% if bk_status %}- {{bk_status}}{% endif %}</span>
<form method=post style="display:inline"><input type=hidden name=action value=backup_now><button class=o>Send backup now</button></form></div>
<div class=mu>Open the site's Telegram bot and press /start with that ID once, otherwise Telegram cannot deliver.</div>
<form method=post class=row style="margin-top:10px;flex-wrap:wrap;gap:8px"><input type=hidden name=action value=site>
<span class=mu>Site address for bot links:</span><input name=site value="{{site_set}}" placeholder="{{site or 'https://your-site.com'}}" style="min-width:240px"><button class=g>Save</button></form>
<div class=mu style="margin-top:4px">Now used: <code>{{site or 'not known yet - open this page from your real site address'}}</code> (found automatically; type it only if payment links inside bots look wrong).</div>
<form method=post action="/admin/bots/restart-all" style="margin-top:12px" onsubmit="return confirm('Restart every running bot now?')"><button class=o>Restart all bots (apply new code / site address)</button></form>
<div class=row style="margin-top:12px;gap:10px;flex-wrap:wrap">
<a href="/admin/bots/backup"><button type=button class=o>{{ic('save',16)}} Backup all bots (.zip)</button></a>
<form method=post action="/admin/bots/restore" enctype=multipart/form-data class=row style="gap:8px"><input type=file name=file accept=".zip" required><button class=o onclick="return confirm('Restore bots from this backup?')">Restore</button></form></div>
<div class=mu style="margin-top:8px">Render free disk is wiped on every redeploy: download the bots backup after changes and restore it after a redeploy. The backup contains panel passwords and bot tokens - keep it private.</div>
</div>

{% for b in rows %}{% set s=states[b.instance_id] %}
<div class=card>
<div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
<div><b style="font-size:17px">{{b.bot_name}}</b>{% if b.ver<2 %} <span class="pill e">OLD SYSTEM</span>{% endif %}
<div class=mu>Reseller: <b>{{b.reseller_name or '-'}}</b> &middot; Chat ID: <code>{{b.admin_id}}</code> &middot; made {{b.created|dt}}
{% if b.ver>=2 %}&middot; {{b.plan_days|daystxt}} &middot; valid until <b>{{b.expires_at|dt}}</b> ({{b.expires_at|leftxt}}){% endif %}</div></div>
<div>{% if s=='running' %}<span class="pill a">Running</span>{% elif s=='starting' %}<span class="pill c">Starting</span>{% elif s=='stopped' %}<span class="pill e">Stopped</span>{% elif s=='expired' %}<span class="pill e">Expired</span>{% elif s=='gaveup' %}<span class="pill e">Crashing</span>{% elif s=='old' %}<span class="pill e">Old</span>{% else %}<span class="pill c">Restarting</span>{% endif %}</div></div>
{% if b.note %}<div class=hint style="margin-top:8px">{{b.note}}</div>{% endif %}
{% if b.ver>=2 %}{% set e=envs[b.instance_id] %}
<div class=row style="margin-top:10px;gap:8px;flex-wrap:wrap"><a class="btn" href="/admin/bots/{{b.instance_id}}/enter" target=_blank rel=noopener>Open panel (auto login)</a>
<form method=post action="/admin/bots/{{b.instance_id}}/resend" style="display:inline"><button class=o>Send login to my Telegram</button></form>
<span class=mu>login: <code>{{b.panel_user}}</code> / <code>{{e.get('panel_pass','')}}</code></span></div>
<div class=row style="margin-top:12px;gap:8px;flex-wrap:wrap">
{% if b.desired=='stopped' %}<form method=post action="/admin/bots/{{b.instance_id}}/start"><button class=g>Start</button></form>
{% else %}<form method=post action="/admin/bots/{{b.instance_id}}/stop" onsubmit="return confirm('Stop this bot?')"><button class=r>Stop</button></form>{% endif %}
<form method=post action="/admin/bots/{{b.instance_id}}/restart"><button class=o>Restart</button></form>
<form method=post action="/admin/bots/{{b.instance_id}}/extend" class=row style="gap:6px"><input name=days type=number min=1 max=3650 required placeholder="+ days" style="width:90px"><button class=g>Add days</button></form>
<a href="/admin/bots/{{b.instance_id}}/log" target=_blank><button type=button class=o>Log</button></a>
<a href="/admin/bots/{{b.instance_id}}/db.download"><button type=button class=o>{{ic('save',16)}} Database</button></a>
<form method=post action="/admin/bots/{{b.instance_id}}/delete" onsubmit="return confirm('DELETE this bot and its whole database? This cannot be undone.')"><button class=r>{{ic('x',16)}} Delete</button></form></div>
<form method=post action="/admin/bots/{{b.instance_id}}/db" enctype=multipart/form-data class=row style="margin-top:10px;gap:8px;flex-wrap:wrap" onsubmit="return confirm('Replace this bot database with the uploaded one? The bot restarts. A safety copy of the old database is kept.')">
<span class=mu>Add / restore database (.db or .zip):</span><input type=file name=file accept=".db,.sqlite,.sqlite3,.zip" required><button class=o>Upload</button></form>
<form method=post action="/admin/bots/{{b.instance_id}}/code" enctype=multipart/form-data class=row style="margin-top:10px;gap:8px;flex-wrap:wrap">
<span class=mu>Code of THIS bot only ({{'own code' if b.instance_id in own else 'common code'}}):</span><input type=file name=file accept=".zip" required><button class=g>Upload &amp; Run</button>
<a href="/admin/bots/{{b.instance_id}}/code.download"><button type=button class=o>Download code</button></a></form>
{% else %}
<div class=row style="margin-top:12px"><form method=post action="/admin/bots/{{b.instance_id}}/delete" onsubmit="return confirm('Delete this old bot?')"><button class=r>{{ic('x',16)}} Delete</button></form></div>
{% endif %}
</div>
{% else %}<div class=card><span class=mu>No reseller has made a bot yet.</span></div>{% endfor %}

{% if saved %}<div class=card><h3>Saved codes</h3><div class=mu>Every uploaded code is kept here, also after a bot is deleted.</div>
{% for n in saved %}<div style="margin-top:6px"><a href="/admin/bots/code/saved/{{n}}">{{n}}</a></div>{% endfor %}</div>{% endif %}

{% if orders %}<div class=card><h3>{{ic('history',20)}} Latest purchases</h3><div class=tw><table>
<tr><th>When</th><th>Reseller</th><th>Plan</th><th>Paid</th><th>Status</th></tr>
{% for o in orders %}<tr><td>{{o.created|dt}}</td><td>{{o.reseller_name}}</td><td>{{o.plan_days|daystxt}}</td><td>{{o.price|cur}}</td>
<td>{% if o.kind=='renew' %}<span class="pill a">Renewed</span>{% elif o.status=='used' %}<span class="pill a">Bot made</span>{% else %}<span class="pill c">Waiting for form</span>{% endif %}</td></tr>{% endfor %}
</table></div></div>{% endif %}
{% endblock %}"""


def install(T, _P):
    _P["bot"] = BOT_ICON
    T["bot_make.html"] = RESELLER_PAGE
    T["bot_buy.html"] = BUY_PAGE
    T["bot_new.html"] = NEW_PAGE
    T["bot_renew.html"] = RENEW_PAGE
    T["admin_bots.html"] = ADMIN_PAGE
    link = '<a href="/bot-make" class="{{\'on\' if page==\'botmake\'}}">{{ic(\'bot\')}} Bot Make</a>\n<a href="/security"'
    assert '<a href="/security"' in T["rbase.html"]
    T["rbase.html"] = T["rbase.html"].replace('<a href="/security"', link, 1)       # directly above Security
    alink = '<a href="/admin/bots" class="{{\'on\' if page==\'bots\'}}">Bots</a><a href="/admin/gateway"'
    assert '<a href="/admin/gateway"' in T["abase.html"]
    T["abase.html"] = T["abase.html"].replace('<a href="/admin/gateway"', alink, 1)
