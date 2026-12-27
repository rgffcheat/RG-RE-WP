"""Telegram notice for every balance / purchase event, and premium-emoji slots for the security messages."""
import time


def install(A):
    q, esc = A.q, A.esc
    LINE = "\u2500" * 16

    def linked(r):
        try:
            return bool((r["tg_chat"] or "").strip()) and r["notify"] != 0
        except (KeyError, IndexError, TypeError):
            return False

    def bal_note(rid, amount, how):
        """Balance added (+) or deducted (-): message to the reseller and a copy to the admin."""
        try:
            r = q("SELECT * FROM resellers WHERE id=?", (rid,), one=True)
            if not r or not amount:
                return
            up = amount > 0
            text = ("<blockquote>%s <b>BALANCE %s</b></blockquote>\n%s\n\U0001F464 Reseller: <b>%s</b>\n%s %s: <b>%s</b>\n"
                    "\U0001F4B0 Current Balance: <b>%s</b>\n\U0001F4B3 Reason: %s\n\U0001F552 Time: %s\n%s"
                    % ("\U0001F4B0" if up else "\U0001F4B8", "ADDED" if up else "DEDUCTED", LINE, esc(r["username"]),
                       "\u2705" if up else "\U0001F6AB", "Added" if up else "Deducted", A.inr(abs(amount)),
                       A.inr(r["balance"]), esc(how), A.fmt(time.time()), LINE))
            chat = r["tg_chat"] if linked(r) else ""
            if chat:
                A.bot.send(chat, text, what="balance (%s)" % r["username"])
            if A.tg_admin() and str(A.tg_admin()) != str(chat):
                A.bot.send(A.tg_admin(), text, what="admin balance (%s)" % r["username"])
        except Exception as e:
            A.bot._note(False, "-", "balance notice", "error: %s" % str(e)[:150])

    A.alerts_on = linked                  # every linked reseller gets purchase / top-up / low-balance messages
    A.bal_note = bal_note
    import adminai, botmake
    adminai.BAL_NOTE = botmake.BAL_NOTE = bal_note

    old_unl = A.notify_unl

    def notify_unl(r, info, amount, how):
        old_unl(r, info, amount, how)
        if how.lower().startswith("wallet"):
            bal_note(r["id"], -amount, "Unlimited pass: %s" % info["product"])
    A.notify_unl = notify_unl

    have = {e for e, _ in A.EMOJI_ROLES}
    A.EMOJI_ROLES.extend((e, n) for e, n in (("\U0001F6E1", "Security"), ("\U0001F534", "IP address"), ("\U0001F3E0", "Location"),
                                             ("\U0001F389", "Login success")) if e not in have)
