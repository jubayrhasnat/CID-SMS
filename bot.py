# ==========================================================================
#  MiahSMS  —  Premium Bot
#  Developed & owned by MiahHost   (MiahSMS is a MiahHost product)
#  Panel   : https://miahsms.com        Channel : https://t.me/MiahSMS
#  Support : https://t.me/Miah_Host
#  Edition : PREMIUM (premium custom emoji always on) — no normal-mode switch inside.
#  Every section of this file belongs to the MiahSMS project by MiahHost.
# ==========================================================================
"""MiahSMS Premium Bot — developed by MiahHost."""
__project__ = "MiahSMS"
__author__ = "MiahHost"
__credits__ = "MiahSMS is built and owned by MiahHost"

import asyncio
import html
import io
import json
import os
import secrets
import sqlite3
import string
import time
from datetime import datetime

import httpx
import pyotp
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, Update
from telegram.ext import (ApplicationBuilder, CallbackQueryHandler, CommandHandler, ContextTypes,
                          MessageHandler, filters)
import contextvars
import functools
from telegram.error import BadRequest
from telegram.ext import ExtBot

# ==================== CONFIG ====================  [MiahSMS by MiahHost]
# NOTE: every bot needs its OWN token — two bots can not poll with the same BOT_TOKEN.
BOT_TOKEN = "9095730511:AAEvDrC7YvgXQEahmTvkrfBe33ToTb_EJxM"      # must be a different bot than the normal one
API_KEY = "MIAHSMS_93DD67448A88DFE96304F382"
BASE_URL = "https://miahsms.com/bot"           # panel domain, no trailing slash
DATABASE_FILE = "miahsms_database.db"          # same file = shared users/balances with the normal bot; rename for a separate one
LEGACY_ACTIVITY_FILE = "activity_logs.json"    # only read once, to import old history

ADMINS = [9261681188]
OTP_GROUP_ID = -1004481077993

SUPPORT_LINK = "https://t.me/Miah_Host"
DEVELOPER_LINK = "https://t.me/raselmiah819"
CHANNEL_LINK = "https://t.me/MiahSMS"
OTP_GROUP_LINK = "https://t.me/MiahSMS_OTP"
RANGE_GROUP_LINK = "https://t.me/Miah_SMS"
PANEL_LINK = "https://t.me/MiahSMS_bot"        # "PANEL" button under the OTP group message

DEFAULT_OTP_RATE = 0.50        # BDT per OTP until an admin changes it
REFERRAL_PRICE = 0
DEFAULT_MIN_WITHDRAW = 50
BDT_TO_USD_RATE = 125          # only used for the USD estimate shown on BINANCE withdraws
MAX_WITHDRAW = 10000
CHECK_INTERVAL = 3.0           # seconds between OTP checks (only while numbers are waiting)
LIVEACCESS_REFRESH_INTERVAL = 25
MAX_PARALLEL = 20              # max simultaneous heavy panel requests

# ==================== MESSAGES & LANGUAGES ====================  [MiahSMS by MiahHost]
# ==================== WELCOME MESSAGE CONFIGURATION ====================  [MiahSMS by MiahHost]
WELCOME_MESSAGE = """✨👑 *WELCOME TO MIAHSMS* 👑✨
━━━━━━━━━━━━━━━━━━━━━━
🌐 *Bangladesh's #1 Premium SMS & OTP Provider*
⚡ *Powered by MiahHost*
━━━━━━━━━━━━━━━━━━━━━━
🚀 Instant Virtual Numbers
🔐 100% Secure & Reliable Service
💎 Premium Quality Guaranteed
🌍 Worldwide Coverage
━━━━━━━━━━━━━━━━━━━━━━
🎉 *Welcome!* Get started from the menu below 👇"""

MENU_PROMPT_MESSAGE = """━━━━━━━━━━━━━━━━━━━━━━
🔹 *Select the option you need from the buttons below* 🔹
━━━━━━━━━━━━━━━━━━━━━━"""

WELCOME_MESSAGE_BN = """✨👑 *মিয়াএসএমএস-এ স্বাগতম* 👑✨
━━━━━━━━━━━━━━━━━━━━━━
🌐 *বাংলাদেশের #১ প্রিমিয়াম এসএমএস ও ওটিপি প্রোভাইডার*
⚡ *পাওয়ার্ড বাই মিয়াহোস্ট*
━━━━━━━━━━━━━━━━━━━━━━
🚀 তাৎক্ষণিক ভার্চুয়াল নাম্বার
🔐 ১০০% নিরাপদ ও নির্ভরযোগ্য সার্ভিস
💎 প্রিমিয়াম কোয়ালিটির নিশ্চয়তা
🌍 বিশ্বব্যাপী কভারেজ
━━━━━━━━━━━━━━━━━━━━━━
🎉 *স্বাগতম!* নিচের মেনু থেকে শুরু করুন 👇"""

MENU_PROMPT_MESSAGE_BN = """━━━━━━━━━━━━━━━━━━━━━━
🔹 *নিচের বাটন থেকে আপনার প্রয়োজনীয় অপশন সিলেক্ট করুন* 🔹
━━━━━━━━━━━━━━━━━━━━━━"""

# ==================== MULTI-LANGUAGE CONFIGURATION ====================  [MiahSMS by MiahHost]
# Default language for every user is English ("en"). A user can switch to
# Bangla ("bn") only from inside the PROFILE screen — no other menu shows
# the language switch. The choice is stored per-user (users[uid]["lang"])
# and persists across sessions.
DEFAULT_LANG = "en"

TEXTS = {
    "en": {
        "welcome": WELCOME_MESSAGE,
        "menu_prompt": MENU_PROMPT_MESSAGE,
        "btn_get_number": "📞 GET NUMBER",
        "btn_search_otp": "🔍 SEARCH OTP",
        "btn_2fa": "⚡ GET 2FA",
        "btn_balance": "💰 BALANCE",
        "btn_refer": "REFER AND EARN",
        "btn_profile": "👤 PROFILE",
        "btn_leaderboard": "🏆 LEADERBOARD",
        "btn_support": "💬 SUPPORT",
        "btn_admin_panel": "⚙️ ADMIN PANEL ⚙️",
        "banned": "🚫 YOU ARE BANNED 🚫",
        "support_text": "💬 SUPPORT 🎧\n\nCLICK THE BUTTON BELOW TO CONTACT SUPPORT 📩",
        "btn_support_inline": "💬 SUPPORT",
        "btn_developer": "👨‍💻 DEVELOPER BY",
        "btn_active_range": "📡 ACTIVE RANGE",
        "search_otp_prompt": "🔍 **ENTER THE NUMBER TO SEARCH OTP:**",
        "balance_title": "💰 <b>YOUR CURRENT BALANCE</b>",
        "balance_total": "TOTAL",
        "btn_withdraw": "💸 WITHDRAW",
        "profile_title": "👤 <b>YOUR PROFILE</b>",
        "profile_name": "NAME",
        "profile_username": "USERNAME",
        "profile_id": "TELEGRAM ID",
        "profile_balance": "BALANCE",
        "profile_today": "TODAY",
        "profile_7d": "LAST 7 DAYS",
        "profile_all": "ALL TIME",
        "profile_numbers": "NUMBERS",
        "profile_otps": "OTPS",
        "no_username": "No username",
        "btn_language": "🌐 LANGUAGE",
        "lang_select_prompt": "🌐 <b>SELECT LANGUAGE</b>\n\nChoose your preferred language below:",
        "btn_lang_en": "🇬🇧 English",
        "btn_lang_bn": "🇧🇩 বাংলা",
        "lang_changed": "✅ Language changed to <b>English</b>.",
    },
    "bn": {
        "welcome": WELCOME_MESSAGE_BN,
        "menu_prompt": MENU_PROMPT_MESSAGE_BN,
        "btn_get_number": "📞 নাম্বার নিন",
        "btn_search_otp": "🔍 ওটিপি সার্চ করুন",
        "btn_2fa": "⚡ 2FA কোড নিন",
        "btn_balance": "💰 ব্যালেন্স",
        "btn_refer": "রেফার করে আয় করুন",
        "btn_profile": "👤 প্রোফাইল",
        "btn_leaderboard": "🏆 লিডারবোর্ড",
        "btn_support": "💬 সাপোর্ট",
        "btn_admin_panel": "⚙️ অ্যাডমিন প্যানেল ⚙️",
        "banned": "🚫 আপনাকে ব্যান করা হয়েছে 🚫",
        "support_text": "💬 সাপোর্ট 🎧\n\nসাপোর্টের সাথে যোগাযোগ করতে নিচের বাটনে ক্লিক করুন 📩",
        "btn_support_inline": "💬 সাপোর্ট",
        "btn_developer": "👨‍💻 ডেভেলপার",
        "btn_active_range": "📡 লাইভ রেঞ্জ",
        "search_otp_prompt": "🔍 **যে নাম্বারের ওটিপি সার্চ করবেন সেটি লিখুন:**",
        "balance_title": "💰 <b>আপনার বর্তমান ব্যালেন্স</b>",
        "balance_total": "মোট",
        "btn_withdraw": "💸 উইথড্র",
        "profile_title": "👤 <b>আপনার প্রোফাইল</b>",
        "profile_name": "নাম",
        "profile_username": "ইউজারনেম",
        "profile_id": "টেলিগ্রাম আইডি",
        "profile_balance": "ব্যালেন্স",
        "profile_today": "আজকের",
        "profile_7d": "গত ৭ দিন",
        "profile_all": "সর্বমোট",
        "profile_numbers": "নাম্বার",
        "profile_otps": "ওটিপি",
        "no_username": "ইউজারনেম নেই",
        "btn_language": "🌐 ভাষা",
        "lang_select_prompt": "🌐 <b>ভাষা নির্বাচন করুন</b>\n\nআপনার পছন্দের ভাষা বেছে নিন:",
        "btn_lang_en": "🇬🇧 English",
        "btn_lang_bn": "🇧🇩 বাংলা",
        "lang_changed": "✅ ভাষা <b>বাংলা</b> করা হয়েছে।",
    },
}

MENU_KEYS = ("btn_get_number", "btn_search_otp", "btn_2fa", "btn_balance", "btn_refer", "btn_profile",
             "btn_leaderboard", "btn_support", "btn_admin_panel")
MENU_MAP = {TEXTS[lang][k]: k for lang in TEXTS for k in MENU_KEYS}   # any-language button text -> key

# ==================== SETTINGS DEFAULTS ====================  [MiahSMS by MiahHost]
DEFAULT_BUTTON_FLAGS = {"btn_search_otp": True, "btn_2fa": False, "btn_leaderboard": False,
                        "btn_profile": True, "btn_support": True}
BUTTON_FLAG_LABELS = {"btn_search_otp": "🔍 SEARCH OTP", "btn_2fa": "⚡ GET 2FA", "btn_leaderboard": "🏆 LEADERBOARD",
                      "btn_profile": "👤 PROFILE", "btn_support": "💬 SUPPORT"}
DEFAULT_PAYMENT_FLAGS = {"pm_bkash": True, "pm_nagad": True, "pm_rocket": True, "pm_binance": True}
PAYMENT_METHOD_LABELS = {"pm_bkash": "📱 BKASH", "pm_nagad": "💵 NAGAD", "pm_rocket": "🚀 ROCKET", "pm_binance": "🏦 BINANCE"}
PAYMENT_METHOD_NAMES = {"pm_bkash": "BKASH", "pm_nagad": "NAGAD", "pm_rocket": "ROCKET", "pm_binance": "BINANCE"}

# ==================== DATABASE ====================  [MiahSMS by MiahHost]
# One SQLite file in WAL mode. Nothing big lives in RAM: users, stats, paid OTPs, ranges,
# withdraws and logs are indexed rows that are looked up when needed.
db = sqlite3.connect(DATABASE_FILE, isolation_level=None, check_same_thread=False, timeout=15)
db.execute("PRAGMA journal_mode=WAL")
db.execute("PRAGMA synchronous=NORMAL")
db.execute("PRAGMA cache_size=-8192")
db.execute("PRAGMA temp_store=MEMORY")
for _stmt in (
    "CREATE TABLE IF NOT EXISTS users(uid TEXT PRIMARY KEY, balance REAL NOT NULL DEFAULT 0, lang TEXT, "
    "refs INTEGER NOT NULL DEFAULT 0, name TEXT) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS paid(k TEXT PRIMARY KEY, uid TEXT, otp TEXT) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS ranges(num TEXT PRIMARY KEY, uid TEXT, rng TEXT) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS ev(uid TEXT, kind INTEGER, ts INTEGER)",
    "CREATE INDEX IF NOT EXISTS ev_u ON ev(uid, kind, ts)",
    "CREATE INDEX IF NOT EXISTS ev_k ON ev(kind, ts, uid)",
    "CREATE TABLE IF NOT EXISTS act(uid TEXT, action TEXT, ts INTEGER, d TEXT)",
    "CREATE INDEX IF NOT EXISTS act_u ON act(uid, action)",
    "CREATE TABLE IF NOT EXISTS wd(pid TEXT PRIMARY KEY, uid TEXT, method TEXT, amount REAL, number TEXT, "
    "status TEXT, ts TEXT) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS banned(uid TEXT PRIMARY KEY) WITHOUT ROWID",
    "CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT) WITHOUT ROWID",
):
    db.execute(_stmt)


# [MiahSMS by MiahHost]
class Tx:
    """with Tx(): several statements that must succeed or fail together."""
    def __enter__(self):
        db.execute("BEGIN IMMEDIATE")

    def __exit__(self, et, ev, tb):
        db.execute("ROLLBACK" if et else "COMMIT")


# [MiahSMS by MiahHost]
def _migrate_legacy():
    """One-time import of the old layout (JSON blobs in table `sections` + activity_logs.json).
    The old table/file are left untouched as a backup."""
    if db.execute("SELECT 1 FROM kv WHERE k='migrated'").fetchone():
        return
    has_old = db.execute("SELECT 1 FROM sqlite_master WHERE name='sections'").fetchone()

    def section(name, default):
        if not has_old:
            return default
        row = db.execute("SELECT data FROM sections WHERE section=?", (name,)).fetchone()
        try:
            val = json.loads(row[0]) if row else default
        except Exception:
            return default
        return val if isinstance(val, type(default)) else default

    def epoch(s):
        try:
            return int(datetime.fromisoformat(s).timestamp())
        except Exception:
            return None

    if has_old or os.path.exists(LEGACY_ACTIVITY_FILE):
        print("🔄 Importing old data into the new database layout (one time only)...")
    with Tx():
        for uid, u in section("users", {}).items():
            if isinstance(u, dict):
                db.execute("INSERT OR IGNORE INTO users(uid,balance,lang,name) VALUES(?,?,?,?)",
                           (str(uid), float(u.get("balance") or 0), u.get("lang"), u.get("full_name") or u.get("username")))
        for uid, r in section("referral_data", {}).items():
            db.execute("INSERT OR IGNORE INTO users(uid) VALUES(?)", (str(uid),))
            db.execute("UPDATE users SET refs=? WHERE uid=?",
                       (int((r or {}).get("referral_count") or 0) if isinstance(r, dict) else 0, str(uid)))
        db.executemany("INSERT OR IGNORE INTO banned VALUES(?)", [(str(u),) for u in section("banned_users", [])])
        settings = section("site_settings", {})
        if settings:
            db.execute("INSERT OR REPLACE INTO kv VALUES('settings',?)", (json.dumps(settings),))
        db.executemany("INSERT OR IGNORE INTO paid VALUES(?,?,?)",
                       [(k, str(v.get("uid")), v.get("otp")) for k, v in section("paid_sms", {}).items() if isinstance(v, dict)])
        db.executemany("INSERT OR IGNORE INTO ranges VALUES(?,?,?)",
                       [(n, str(v.get("user_id")), v.get("range")) for n, v in section("datarange", {}).items() if isinstance(v, dict)])
        db.executemany("INSERT OR IGNORE INTO wd VALUES(?,?,?,?,?,?,?)",
                       [(p, str(r.get("user_id")), r.get("method"), float(r.get("amount") or 0), str(r.get("number")),
                         r.get("status"), r.get("timestamp")) for p, r in section("withdraw_requests", {}).items() if isinstance(r, dict)])
        for uid, s in section("user_stats", {}).items():
            if isinstance(s, dict):
                for kind, key in ((0, "numbers_taken"), (1, "otps_received")):
                    db.executemany("INSERT INTO ev VALUES(?,?,?)",
                                   [(str(uid), kind, e) for e in map(epoch, s.get(key) or []) if e is not None])
        if os.path.exists(LEGACY_ACTIVITY_FILE):
            try:
                with open(LEGACY_ACTIVITY_FILE, encoding="utf-8") as f:
                    logs = json.load(f)
                rows = []
                for g in logs:
                    a, d = g.get("action"), g.get("details") or {}
                    if a == "OTP_RECEIVED":
                        rows.append((str(g.get("uid")), a, epoch(g.get("timestamp")) or 0, f"{d.get('number', '')}|{d.get('otp', '')}"))
                    elif a == "REFERRAL_JOINED":
                        rows.append((str(g.get("uid")), a, epoch(g.get("timestamp")) or 0, str(d.get("referred_user", ""))))
                db.executemany("INSERT INTO act VALUES(?,?,?,?)", rows)
                del logs, rows
            except Exception as e:
                print(f"⚠️ could not import {LEGACY_ACTIVITY_FILE}: {e}")
        db.execute("INSERT OR REPLACE INTO kv VALUES('migrated','1')")


_migrate_legacy()

# ---------- small settings + ban list: cached in RAM, re-read every 3 s (safe if two bots share one DB) ----------
_C = {"t": 0.0, "raw": None, "S": {}, "ban": set(), "kb": {}}


# [MiahSMS by MiahHost]
def _sync():
    now = time.monotonic()
    if now - _C["t"] < 3:
        return
    _C["t"] = now
    r = db.execute("SELECT v FROM kv WHERE k='settings'").fetchone()
    raw = r[0] if r else "{}"
    if raw != _C["raw"]:
        _C["raw"], _C["S"] = raw, json.loads(raw)
        _C["kb"].clear()
    _C["ban"] = {x[0] for x in db.execute("SELECT uid FROM banned")}


# [MiahSMS by MiahHost]
def S():
    _sync()
    return _C["S"]


# [MiahSMS by MiahHost]
def save_settings():
    raw = json.dumps(_C["S"])
    db.execute("INSERT OR REPLACE INTO kv VALUES('settings',?)", (raw,))
    _C["raw"] = raw
    _C["kb"].clear()


# [MiahSMS by MiahHost]
def flags(name, defaults):
    f = dict(defaults)
    v = S().get(name)
    if isinstance(v, dict):
        f.update(v)
    return f


# [MiahSMS by MiahHost]
def set_flag(name, defaults, key, value):
    f = flags(name, defaults)
    f[key] = bool(value)
    S()[name] = f
    save_settings()


# [MiahSMS by MiahHost]
def get_otp_rate():
    try:
        r = float(S().get("otp_rate", DEFAULT_OTP_RATE))
        return r if r > 0 else DEFAULT_OTP_RATE
    except (TypeError, ValueError):
        return DEFAULT_OTP_RATE


# [MiahSMS by MiahHost]
def set_otp_rate(rate):
    S()["otp_rate"] = float(rate)
    save_settings()


# [MiahSMS by MiahHost]
def disabled_services():
    d = S().get("disabled_services", [])
    return d if isinstance(d, list) else []


# [MiahSMS by MiahHost]
def set_service_enabled(sid, enabled):
    d = [s for s in disabled_services() if s != sid]
    if not enabled:
        d.append(sid)
    S()["disabled_services"] = d
    save_settings()


# [MiahSMS by MiahHost]
def min_withdraw_map():
    raw = S().get("min_withdraw")
    raw = raw if isinstance(raw, dict) else {}
    out = {}
    for k in PAYMENT_METHOD_LABELS:
        try:
            a = float(raw.get(k, DEFAULT_MIN_WITHDRAW))
            out[k] = a if a > 0 else DEFAULT_MIN_WITHDRAW
        except (TypeError, ValueError):
            out[k] = DEFAULT_MIN_WITHDRAW
    return out


# [MiahSMS by MiahHost]
def get_min_withdraw(key=None):
    """With a method key: that method's minimum. Without: the lowest minimum among enabled methods."""
    m = min_withdraw_map()
    if key is None:
        on = [m[k] for k in m if flags("payment_flags", DEFAULT_PAYMENT_FLAGS).get(k, True)]
        return min(on) if on else DEFAULT_MIN_WITHDRAW
    return m.get(key, DEFAULT_MIN_WITHDRAW)


# [MiahSMS by MiahHost]
def set_min_withdraw(key, amount):
    raw = S().get("min_withdraw")
    raw = dict(raw) if isinstance(raw, dict) else {}
    raw[key] = float(amount)
    S()["min_withdraw"] = raw
    save_settings()


# [MiahSMS by MiahHost]
def is_admin(uid):
    return uid in ADMINS


# [MiahSMS by MiahHost]
def is_banned(uid):
    _sync()
    return str(uid) in _C["ban"]


# [MiahSMS by MiahHost]
def ban(uid):
    db.execute("INSERT OR IGNORE INTO banned VALUES(?)", (str(uid),))
    _C["ban"].add(str(uid))


# [MiahSMS by MiahHost]
def unban(uid):
    db.execute("DELETE FROM banned WHERE uid=?", (str(uid),))
    _C["ban"].discard(str(uid))


# ---------- users & balance (all statements are synchronous => atomic inside the event loop) ----------
# [MiahSMS by MiahHost]
def get_user(uid):
    """(balance, lang) — creates the user row on first sight."""
    uid = str(uid)
    r = db.execute("SELECT balance, lang FROM users WHERE uid=?", (uid,)).fetchone()
    if r is None:
        db.execute("INSERT OR IGNORE INTO users(uid) VALUES(?)", (uid,))
        return 0.0, DEFAULT_LANG
    return r[0], (r[1] if r[1] in TEXTS else DEFAULT_LANG)


# [MiahSMS by MiahHost]
def balance_of(uid):
    """Balance without creating the user (for admin look-ups)."""
    r = db.execute("SELECT balance FROM users WHERE uid=?", (str(uid),)).fetchone()
    return r[0] if r else 0.0


# [MiahSMS by MiahHost]
def T(uid):
    """Text pack for this user's language."""
    return TEXTS[get_user(uid)[1]]


# [MiahSMS by MiahHost]
def set_lang(uid, lang):
    get_user(uid)
    db.execute("UPDATE users SET lang=? WHERE uid=?", (lang if lang in TEXTS else DEFAULT_LANG, str(uid)))


# [MiahSMS by MiahHost]
def user_exists(uid):
    return db.execute("SELECT 1 FROM users WHERE uid=?", (str(uid),)).fetchone() is not None


# [MiahSMS by MiahHost]
def add_user_if_new(uid):
    return db.execute("INSERT OR IGNORE INTO users(uid) VALUES(?)", (str(uid),)).rowcount == 1


# [MiahSMS by MiahHost]
def add_balance(uid, amount):
    """Single atomic statement (also safe if two bot processes share one database)."""
    uid = str(uid)
    db.execute("INSERT INTO users(uid,balance) VALUES(?,?) ON CONFLICT(uid) DO UPDATE SET balance=round(balance+excluded.balance,2)",
               (uid, round(amount, 2)))
    return db.execute("SELECT balance FROM users WHERE uid=?", (uid,)).fetchone()[0]


# [MiahSMS by MiahHost]
def try_deduct(uid, amount):
    """Deduct only if funds are enough. Returns the new balance, or None."""
    uid = str(uid)
    if db.execute("UPDATE users SET balance=round(balance-?,2) WHERE uid=? AND balance>=?", (amount, uid, amount)).rowcount == 0:
        return None
    return db.execute("SELECT balance FROM users WHERE uid=?", (uid,)).fetchone()[0]


# [MiahSMS by MiahHost]
def inc_refs(uid):
    db.execute("UPDATE users SET refs=refs+1 WHERE uid=?", (str(uid),))
    return refs_of(uid)


# [MiahSMS by MiahHost]
def refs_of(uid):
    r = db.execute("SELECT refs FROM users WHERE uid=?", (str(uid),)).fetchone()
    return r[0] if r else 0


# ---------- stats, OTP payments, ranges, logs, withdraws ----------
# [MiahSMS by MiahHost]
def _midnight():
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp()


# [MiahSMS by MiahHost]
def add_event(uid, kind):
    """kind 0 = number taken, 1 = OTP received."""
    db.execute("INSERT INTO ev VALUES(?,?,?)", (str(uid), kind, int(time.time())))


_Q_USER = ("SELECT COUNT(*), COALESCE(SUM(ts>=?),0), COALESCE(SUM(ts>?),0) FROM ev WHERE kind=? AND uid=?")
_Q_ALL = ("SELECT COUNT(*), COALESCE(SUM(ts>=?),0), COALESCE(SUM(ts>?),0) FROM ev WHERE kind=?")


# [MiahSMS by MiahHost]
def user_stats(uid):
    mid, d7, u = _midnight(), time.time() - 7 * 86400, str(uid)
    n = db.execute(_Q_USER, (mid, d7, 0, u)).fetchone()
    o = db.execute(_Q_USER, (mid, d7, 1, u)).fetchone()
    return {"total_numbers": n[0], "today_numbers": n[1], "last7d_numbers": n[2],
            "total_otps": o[0], "today_otps": o[1], "last7d_otps": o[2]}


# [MiahSMS by MiahHost]
def global_stats():
    mid, d7 = _midnight(), time.time() - 7 * 86400
    n = db.execute(_Q_ALL, (mid, d7, 0)).fetchone()
    o = db.execute(_Q_ALL, (mid, d7, 1)).fetchone()
    return n[1], o[1], n[2], o[2], n[0], o[0]          # today n/o, 7d n/o, total n/o


# [MiahSMS by MiahHost]
def top_today(limit=10):
    return db.execute(
        "SELECT g.uid, g.c, u.name FROM (SELECT uid, COUNT(*) c FROM ev WHERE kind=1 AND ts>=? "
        "GROUP BY uid ORDER BY c DESC LIMIT ?) g LEFT JOIN users u ON u.uid=g.uid ORDER BY g.c DESC",
        (_midnight(), limit)).fetchall()


# [MiahSMS by MiahHost]
def log_act(uid, action, d):
    db.execute("INSERT INTO act VALUES(?,?,?,?)", (str(uid), action, int(time.time()), str(d)))


# [MiahSMS by MiahHost]
def credit_otp(key, uid, otp_code, number):
    """Pays one OTP exactly once, whatever path sees it first. True only if this call paid it."""
    uid = str(uid)
    with Tx():
        if db.execute("INSERT OR IGNORE INTO paid VALUES(?,?,?)", (key, uid, otp_code)).rowcount == 0:
            return False
        add_balance(uid, get_otp_rate())
        add_event(uid, 1)
        log_act(uid, "OTP_RECEIVED", f"{number}|{otp_code}")
    return True


# [MiahSMS by MiahHost]
def save_range(uid, number, rng):
    db.execute("INSERT OR REPLACE INTO ranges VALUES(?,?,?)", (number, str(uid), rng))


# [MiahSMS by MiahHost]
def range_owner(number):
    r = db.execute("SELECT uid FROM ranges WHERE num=?", (number,)).fetchone()
    return r[0] if r else None


# ==================== HELPERS ====================  [MiahSMS by MiahHost]
_COUNTRY = {
    "2376": ("🇨🇲", "Cameroon"),
    "2250": ("🇨🇮", "Ivory Coast"),
    "2613": ("🇲🇬", "Madagascar"),
    "4077": ("🇷🇴", "Romania"),
    "237": ("🇨🇲", "Cameroon"),
    "225": ("🇨🇮", "Ivory Coast"),
    "261": ("🇲🇬", "Madagascar"),
    "20": ("🇪🇬", "Egypt"),
    "27": ("🇿🇦", "South Africa"),
    "234": ("🇳🇬", "Nigeria"),
    "254": ("🇰🇪", "Kenya"),
    "233": ("🇬🇭", "Ghana"),
    "212": ("🇲🇦", "Morocco"),
    "213": ("🇩🇿", "Algeria"),
    "216": ("🇹🇳", "Tunisia"),
    "218": ("🇱🇾", "Libya"),
    "249": ("🇸🇩", "Sudan"),
    "251": ("🇪🇹", "Ethiopia"),
    "252": ("🇸🇴", "Somalia"),
    "253": ("🇩🇯", "Djibouti"),
    "255": ("🇹🇿", "Tanzania"),
    "256": ("🇺🇬", "Uganda"),
    "257": ("🇧🇮", "Burundi"),
    "258": ("🇲🇿", "Mozambique"),
    "260": ("🇿🇲", "Zambia"),
    "263": ("🇿🇼", "Zimbabwe"),
    "264": ("🇳🇦", "Namibia"),
    "265": ("🇲🇼", "Malawi"),
    "266": ("🇱🇸", "Lesotho"),
    "267": ("🇧🇼", "Botswana"),
    "268": ("🇸🇿", "Swaziland"),
    "269": ("🇰🇲", "Comoros"),
    "220": ("🇬🇲", "Gambia"),
    "221": ("🇸🇳", "Senegal"),
    "222": ("🇲🇷", "Mauritania"),
    "223": ("🇲🇱", "Mali"),
    "224": ("🇬🇳", "Guinea"),
    "226": ("🇧🇫", "Burkina Faso"),
    "227": ("🇳🇪", "Niger"),
    "228": ("🇹🇬", "Togo"),
    "229": ("🇧🇯", "Benin"),
    "230": ("🇲🇺", "Mauritius"),
    "231": ("🇱🇷", "Liberia"),
    "232": ("🇸🇱", "Sierra Leone"),
    "235": ("🇹🇩", "Chad"),
    "236": ("🇨🇫", "Central African Republic"),
    "238": ("🇨🇻", "Cape Verde"),
    "239": ("🇸🇹", "Sao Tome and Principe"),
    "240": ("🇬🇶", "Equatorial Guinea"),
    "241": ("🇬🇦", "Gabon"),
    "242": ("🇨🇬", "Congo"),
    "243": ("🇨🇩", "DR Congo"),
    "244": ("🇦🇴", "Angola"),
    "245": ("🇬🇼", "Guinea-Bissau"),
    "247": ("🇸🇭", "Saint Helena"),
    "248": ("🇸🇨", "Seychelles"),
    "250": ("🇷🇼", "Rwanda"),
    "290": ("🇸🇭", "Saint Helena"),
    "291": ("🇪🇷", "Eritrea"),
    "40": ("🇷🇴", "Romania"),
    "44": ("🇬🇧", "United Kingdom"),
    "33": ("🇫🇷", "France"),
    "49": ("🇩🇪", "Germany"),
    "39": ("🇮🇹", "Italy"),
    "34": ("🇪🇸", "Spain"),
    "31": ("🇳🇱", "Netherlands"),
    "32": ("🇧🇪", "Belgium"),
    "41": ("🇨🇭", "Switzerland"),
    "43": ("🇦🇹", "Austria"),
    "46": ("🇸🇪", "Sweden"),
    "47": ("🇳🇴", "Norway"),
    "45": ("🇩🇰", "Denmark"),
    "358": ("🇫🇮", "Finland"),
    "351": ("🇵🇹", "Portugal"),
    "353": ("🇮🇪", "Ireland"),
    "36": ("🇭🇺", "Hungary"),
    "48": ("🇵🇱", "Poland"),
    "380": ("🇺🇦", "Ukraine"),
    "370": ("🇱🇹", "Lithuania"),
    "371": ("🇱🇻", "Latvia"),
    "372": ("🇪🇪", "Estonia"),
    "373": ("🇲🇩", "Moldova"),
    "374": ("🇦🇲", "Armenia"),
    "375": ("🇧🇾", "Belarus"),
    "376": ("🇦🇩", "Andorra"),
    "377": ("🇲🇨", "Monaco"),
    "381": ("🇷🇸", "Serbia"),
    "382": ("🇲🇪", "Montenegro"),
    "385": ("🇭🇷", "Croatia"),
    "386": ("🇸🇮", "Slovenia"),
    "387": ("🇧🇦", "Bosnia and Herzegovina"),
    "389": ("🇲🇰", "North Macedonia"),
    "350": ("🇬🇮", "Gibraltar"),
    "352": ("🇱🇺", "Luxembourg"),
    "354": ("🇮🇸", "Iceland"),
    "355": ("🇦🇱", "Albania"),
    "356": ("🇲🇹", "Malta"),
    "357": ("🇨🇾", "Cyprus"),
    "359": ("🇧🇬", "Bulgaria"),
    "421": ("🇸🇰", "Slovakia"),
    "420": ("🇨🇿", "Czech Republic"),
    "298": ("🇫🇴", "Faroe Islands"),
    "299": ("🇬🇱", "Greenland"),
    "1": ("🇺🇸", "United States"),
    "7": ("🇷🇺", "Russia"),
    "91": ("🇮🇳", "India"),
    "92": ("🇵🇰", "Pakistan"),
    "880": ("🇧🇩", "Bangladesh"),
    "86": ("🇨🇳", "China"),
    "81": ("🇯🇵", "Japan"),
    "82": ("🇰🇷", "South Korea"),
    "84": ("🇻🇳", "Vietnam"),
    "66": ("🇹🇭", "Thailand"),
    "62": ("🇮🇩", "Indonesia"),
    "60": ("🇲🇾", "Malaysia"),
    "65": ("🇸🇬", "Singapore"),
    "63": ("🇵🇭", "Philippines"),
    "95": ("🇲🇲", "Myanmar"),
    "94": ("🇱🇰", "Sri Lanka"),
    "977": ("🇳🇵", "Nepal"),
    "93": ("🇦🇫", "Afghanistan"),
    "98": ("🇮🇷", "Iran"),
    "90": ("🇹🇷", "Turkey"),
    "964": ("🇮🇶", "Iraq"),
    "963": ("🇸🇾", "Syria"),
    "961": ("🇱🇧", "Lebanon"),
    "962": ("🇯🇴", "Jordan"),
    "965": ("🇰🇼", "Kuwait"),
    "966": ("🇸🇦", "Saudi Arabia"),
    "967": ("🇾🇪", "Yemen"),
    "968": ("🇴🇲", "Oman"),
    "971": ("🇦🇪", "United Arab Emirates"),
    "972": ("🇮🇱", "Israel"),
    "973": ("🇧🇭", "Bahrain"),
    "974": ("🇶🇦", "Qatar"),
    "994": ("🇦🇿", "Azerbaijan"),
    "995": ("🇬🇪", "Georgia"),
    "996": ("🇰🇬", "Kyrgyzstan"),
    "992": ("🇹🇯", "Tajikistan"),
    "993": ("🇹🇲", "Turkmenistan"),
    "998": ("🇺🇿", "Uzbekistan"),
    "855": ("🇰🇭", "Cambodia"),
    "856": ("🇱🇦", "Laos"),
    "976": ("🇲🇳", "Mongolia"),
    "850": ("🇰🇵", "North Korea"),
    "55": ("🇧🇷", "Brazil"),
    "52": ("🇲🇽", "Mexico"),
    "54": ("🇦🇷", "Argentina"),
    "57": ("🇨🇴", "Colombia"),
    "51": ("🇵🇪", "Peru"),
    "58": ("🇻🇪", "Venezuela"),
    "56": ("🇨🇱", "Chile"),
    "593": ("🇪🇨", "Ecuador"),
    "591": ("🇧🇴", "Bolivia"),
    "595": ("🇵🇾", "Paraguay"),
    "598": ("🇺🇾", "Uruguay"),
    "502": ("🇬🇹", "Guatemala"),
    "503": ("🇸🇻", "El Salvador"),
    "504": ("🇭🇳", "Honduras"),
    "506": ("🇨🇷", "Costa Rica"),
    "507": ("🇵🇦", "Panama"),
    "509": ("🇭🇹", "Haiti"),
    "501": ("🇧🇿", "Belize"),
    "61": ("🇦🇺", "Australia"),
    "64": ("🇳🇿", "New Zealand"),
    "675": ("🇵🇬", "Papua New Guinea"),
    "679": ("🇫🇯", "Fiji"),
    "1246": ("🇧🇧", "Barbados"),
    "1876": ("🇯🇲", "Jamaica"),
    "53": ("🇨🇺", "Cuba"),
    "592": ("🇬🇾", "Guyana"),
}
_PLENS = sorted({len(k) for k in _COUNTRY}, reverse=True)


# [MiahSMS by MiahHost]
def get_country_info(number):
    n = str(number).replace('+', '').replace(' ', '').replace('-', '').strip()
    for L in _PLENS:                       # longest prefix wins
        c = _COUNTRY.get(n[:L])
        if c:
            return c
    return ("🌍", "Unknown")


_SVC_KEYWORDS = {
    "facebook": "FACEBOOK", "fb": "FACEBOOK",
    "instagram": "INSTAGRAM", "insta": "INSTAGRAM",
    "tiktok": "TIKTOK",
    "twitter": "TWITTER", "x.com": "TWITTER",
    "snapchat": "SNAPCHAT", "snap": "SNAPCHAT",
    "whatsapp": "WHATSAPP",
    "telegram": "TELEGRAM",
    "discord": "DISCORD",
    "messenger": "MESSENGER",
    "linkedin": "LINKEDIN",
    "google": "GOOGLE", "gmail": "GOOGLE",
    "amazon": "AMAZON",
    "microsoft": "MICROSOFT", "outlook": "MICROSOFT",
    "yahoo": "YAHOO",
    "paypal": "PAYPAL",
    "binance": "BINANCE",
    "coinbase": "COINBASE",
    "spotify": "SPOTIFY",
    "netflix": "NETFLIX",
    "uber": "UBER",
    "apple": "APPLE", "icloud": "APPLE",
    "bkash": "BKASH",
    "nagad": "NAGAD",
    "stripe": "STRIPE",
    "line": "LINE",
    "wechat": "WECHAT",
    "viber": "VIBER",
    "signal": "SIGNAL",
    "pubg": "PUBG",
    "free fire": "FREE FIRE",
}
_SVC = sorted(_SVC_KEYWORDS.items(), key=lambda x: len(x[0]), reverse=True)


# [MiahSMS by MiahHost]
def detect_service(full_sms):
    if not full_sms:
        return "SMS SERVICE"
    low = full_sms.lower()
    for kw, name in _SVC:
        if kw in low:
            return name
    return "SMS SERVICE"


# [MiahSMS by MiahHost]
def normalize_number(num):
    return "".join(c for c in str(num) if c.isdecimal())


# [MiahSMS by MiahHost]
def _wordch(c):
    return c.isalnum() or c == "_"


# [MiahSMS by MiahHost]
def _digit_runs(text):
    """(start, end) of every run of digits that is a whole 'word' on its left side."""
    runs, i, n = [], 0, len(text)
    while i < n:
        if text[i].isdecimal():
            j = i
            while j < n and text[j].isdecimal():
                j += 1
            if i == 0 or not _wordch(text[i - 1]):
                runs.append((i, j))
            i = j
        else:
            i += 1
    return runs


# [MiahSMS by MiahHost]
def extract_otp(text):
    """First 'ddd ddd' code, otherwise the first 4-8 digit number."""
    if not text or text == "No Content":
        return "N/A"
    n = len(text)
    runs = _digit_runs(text)
    ends_clean = lambda e: e == n or not _wordch(text[e])
    for k in range(len(runs) - 1):                       # spaced code, e.g. "123 456"
        (s1, e1), (s2, e2) = runs[k], runs[k + 1]
        if e1 - s1 == 3 and e2 - s2 == 3 and s2 == e1 + 1 and text[e1].isspace() and ends_clean(e2):
            return text[s1:e1] + text[s2:e2]
    for s, e in runs:
        if 4 <= e - s <= 8 and ends_clean(e):
            return text[s:e]
    return "N/A"


# [MiahSMS by MiahHost]
def mask_number(num):
    return f"{num[:4]}****{num[-6:]}" if len(num) > 6 else num


# [MiahSMS by MiahHost]
def format_balance(balance):
    return f"{balance:.2f}"


# [MiahSMS by MiahHost]
def is_valid_bangladesh_number(number):
    n = normalize_number(number)
    return len(n) == 11 and n.startswith('01')


# [MiahSMS by MiahHost]
def is_valid_binance_id(binance_id):
    return 6 <= len(normalize_number(binance_id)) <= 15


# [MiahSMS by MiahHost]
def generate_payment_id():
    return ''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(20))


# ==================== KEYBOARDS ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def _rkb(rows):
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


# [MiahSMS by MiahHost]
def _kb(text, style):
    return KeyboardButton(text, style=style)


# [MiahSMS by MiahHost]
def main_keyboard(uid):
    """Built once per (language, admin?) and reused until the admin changes the button settings."""
    admin, lang = uid in ADMINS, get_user(uid)[1]
    _sync()
    kb = _C["kb"].get((lang, admin))
    if kb is None:
        t, on = TEXTS[lang], flags("button_flags", DEFAULT_BUTTON_FLAGS)
        opt = []
        if on["btn_search_otp"]:
            opt.append(_kb(t["btn_search_otp"], "primary"))
        if on["btn_2fa"]:
            opt.append(_kb(t["btn_2fa"], "danger"))
        opt += [_kb(t["btn_balance"], "success"), _kb(t["btn_refer"], "primary")]
        if on["btn_profile"]:
            opt.append(_kb(t["btn_profile"], "primary"))
        if on["btn_leaderboard"]:
            opt.append(_kb(t["btn_leaderboard"], "danger"))
        if on["btn_support"]:
            opt.append(_kb(t["btn_support"], "primary"))
        rows = [[_kb(t["btn_get_number"], "success")]] + [opt[i:i + 2] for i in range(0, len(opt), 2)]
        if admin:
            rows.append([_kb(t["btn_admin_panel"], "danger")])
        kb = _C["kb"][(lang, admin)] = _rkb(rows)
    return kb


CANCEL_KB = _rkb([[_kb("❌ CANCEL", "danger")]])
ADMIN_KB = _rkb([
    [_kb("👥 USER MANAGEMENT", "success"), _kb("💳 PAYMENT SETUP", "success")],
    [_kb("⚙️ SYSTEM CONFIGURATION", "success")],
    [_kb("🔙 BACK TO MAIN", "danger")]])
USER_MGMT_KB = _rkb([
    [_kb("📢 SEND MESSAGE TO ALL USERS", "success"), _kb("🆔 ALL USER ID", "primary")],
    [_kb("📜 BAN USER LIST", "primary"), _kb("💰 ALL USER BALANCE", "primary")],
    [_kb("🔙 BACK TO ADMIN", "danger")]])
SYSTEM_KB = _rkb([
    [_kb("📈 TODAY ALL STATUS", "success"), _kb("👤 USER STATUS CHECK", "success")],
    [_kb("⛔ BAN USER", "danger"), _kb("🔓 UNBAN USER", "primary")],
    [_kb("📜 BAN USER LIST", "primary"), _kb("💱 OTP RATE", "primary")],
    [_kb("➖ REMOVE BALANCE", "danger"), _kb("➕ ADD BALANCE", "success")],
    [_kb("📡 MANAGE SERVICES", "primary"), _kb("🔘 MANAGE BUTTONS", "primary")],
    [_kb("🔙 BACK TO ADMIN", "danger")]])


# [MiahSMS by MiahHost]
def withdraw_method_keyboard():
    on = flags("payment_flags", DEFAULT_PAYMENT_FLAGS)
    styles = {"pm_bkash": "success", "pm_nagad": "success", "pm_rocket": "primary", "pm_binance": "primary"}
    btns = [_kb(PAYMENT_METHOD_LABELS[k], styles[k]) for k in styles if on.get(k, True)]
    return _rkb([btns[i:i + 2] for i in range(0, len(btns), 2)] + [[_kb("❌ CANCEL", "danger")]])


# [MiahSMS by MiahHost]
def _ib(text, style, **kw):
    return InlineKeyboardButton(text, style=style, **kw)


BACK_KB = InlineKeyboardMarkup([[_ib("🔙 BACK", "danger", callback_data="back_services")]])
NUMBER_KB = InlineKeyboardMarkup([[_ib("🔄 SAME RANGE", "success", callback_data="same_range")],
                                  [_ib("📢 OTP GROUP", "primary", url=OTP_GROUP_LINK)]])
GROUP_ONLY_KB = InlineKeyboardMarkup([[_ib("📢 OTP GROUP", "primary", url=OTP_GROUP_LINK)]])
OTP_GROUP_KB = InlineKeyboardMarkup([[_ib("‼️ PANEL", "danger", url=PANEL_LINK),
                                      _ib("📢 CHANNEL", "success", url=CHANNEL_LINK)]])

_SVC_STYLES = ["danger", "primary", "success"]


# [MiahSMS by MiahHost]
def services_keyboard(services):
    btns = [_ib(f"🚀 {s.get('sid', f'Service {i + 1}')} ({len(s.get('ranges', []))})", _SVC_STYLES[i % 3], callback_data=f"svc_{i}")
            for i, s in enumerate(services)]
    cols = 2 if max((len(b.text) for b in btns), default=0) > 14 else 3
    rows = [btns[j:j + cols] for j in range(0, len(btns), cols)]
    rows.append([_ib("⚙️ CUSTOM RANGE", "danger", callback_data="custom_range")])
    return InlineKeyboardMarkup(rows)


# [MiahSMS by MiahHost]
def countries_keyboard(ranges):
    btns, seen = [], set()
    for i, r in enumerate(ranges[:24]):
        flag, cname = get_country_info(normalize_number(str(r).strip().rstrip('xX')))
        label = f"{flag} {cname}"
        if label not in seen:
            seen.add(label)
            btns.append(_ib(label, _SVC_STYLES[(1, 2, 0)[len(btns) % 3]], callback_data=f"rng_{i}"))
    rows = [btns[j:j + 2] for j in range(0, len(btns), 2)]
    rows.append([_ib("◀️ BACK", "danger", callback_data="back_services")])
    return InlineKeyboardMarkup(rows)



# ==================== PANEL API & BACKGROUND JOBS ====================  [MiahSMS by MiahHost]
http = httpx.AsyncClient(timeout=httpx.Timeout(connect=3.0, read=8.0, write=5.0, pool=3.0),
                         headers={"X-API-Key": API_KEY},
                         limits=httpx.Limits(max_connections=50, max_keepalive_connections=10))
SEM = None                  # asyncio.Semaphore(MAX_PARALLEL) — created in post_init
active_numbers = {}         # number -> {"uid", "range", "t", "seen"}  (purged after 1 hour)
last_range = {}
_services = []
_bg = set()


# [MiahSMS by MiahHost]
def spawn(coro):
    """Fire-and-forget task that keeps a reference and reports errors."""
    async def run():
        try:
            await coro
        except Exception as e:
            print(f"Task error: {e}")
    t = asyncio.create_task(run())
    _bg.add(t)
    t.add_done_callback(_bg.discard)


# [MiahSMS by MiahHost]
async def refresh_services():
    global _services
    try:
        d = (await http.get(f"{BASE_URL}/api/liveaccess")).json()
        if d.get("status") == "ok" and d.get("services"):
            _services = d["services"]
    except Exception as e:
        print(f"[liveaccess] fetch error: {e}")


# [MiahSMS by MiahHost]
async def liveaccess_loop():
    while True:
        await refresh_services()
        await asyncio.sleep(LIVEACCESS_REFRESH_INTERVAL)


# [MiahSMS by MiahHost]
async def fetch_number(range_str):
    try:
        r = await http.post(f"{BASE_URL}/api/getnum", json={"range": range_str, "is_national": False})
        d = r.json().get("data") or {}
        if "full_number" in d:
            return {"number": d["full_number"], "otp_now": bool(d.get("otp_now", False)),
                    "otp": d.get("otp"), "sms": d.get("sms")}
    except Exception as e:
        print(f"Fetch number error: {e}")
    return None


# [MiahSMS by MiahHost]
async def monitor_loop(app):
    """Checks the panel for OTPs — but only while somebody is actually waiting for one."""
    while True:
        await asyncio.sleep(CHECK_INTERVAL)
        try:
            if active_numbers:
                await scan_otps(app)
                cutoff = time.monotonic() - 3600
                for k in [k for k, v in active_numbers.items() if v["t"] < cutoff]:
                    del active_numbers[k]
        except Exception as e:
            print(f"Monitor Error: {e}")


# [MiahSMS by MiahHost]
async def scan_otps(app):
    r = await http.get(f"{BASE_URL}/api/success-otp-info")
    for o in ((r.json().get("data") or {}).get("otps")) or []:
        num = normalize_number(o.get("number", ""))
        ent = active_numbers.get(num)
        if ent is None:
            continue
        sms = o.get('message') or o.get('otp') or o.get('sms') or "No SMS Content"
        code = extract_otp(sms)
        key = str(o.get("otp_id", "")) or f"{num}_{sms}"
        if key in ent["seen"]:
            continue
        ent["seen"].add(key)
        if credit_otp(key, ent["uid"], code, num):          # False = already paid by another path
            spawn(notify_otp(app, ent, num, sms, code))


# [MiahSMS by MiahHost]
async def notify_otp(app, ent, num, sms, code):
    rng = ent["range"] or (num[:-3] + "XXX")
    flag, cname = get_country_info(num)
    service, safe_sms, safe_code = detect_service(sms), html.escape(str(sms)), html.escape(str(code))

    def msg(number):
        return (f"✅ <b>OTP RECEIVE SUCCESSFUL</b> ✅\n\n"
                f"<blockquote>📶 RANGE: <code>{rng}</code></blockquote>\n"
                f"<blockquote>🌍 COUNTRY: <code>{flag} {cname}</code></blockquote>\n"
                f"<blockquote>📱 SERVICE: <code>{service}</code></blockquote>\n"
                f"<blockquote>📞 NUMBER: <code>{number}</code></blockquote>\n"
                f"<blockquote>🔑 OTP: <code>{safe_code}</code></blockquote>\n\n"
                f"<blockquote>📩 FULL SMS:\n<code>{safe_sms}</code></blockquote>")

    results = await asyncio.gather(
        app.bot.send_message(ent["uid"], msg(f"+{num}") + f"\n\n<b>💵 ADD BALANCE FOR {get_otp_rate():.2f} BDT</b>", parse_mode="HTML"),
        app.bot.send_message(OTP_GROUP_ID, msg(f"+{mask_number(num)}"), parse_mode="HTML", reply_markup=OTP_GROUP_KB),
        return_exceptions=True)
    for what, r in zip(("User", "Group"), results):
        if isinstance(r, Exception):
            print(f"❌ {what} Message Send Fail: {r}")


# ==================== GET NUMBER ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def register_number(uid, num, rng):
    add_event(uid, 0)
    last_range[uid] = rng
    active_numbers[num] = {"uid": uid, "range": rng, "t": time.monotonic(), "seen": set()}
    save_range(uid, num, rng)


# [MiahSMS by MiahHost]
async def allocate(uid, rng):
    """Takes one number from the panel. Returns (number, panel_result) or None."""
    async with SEM:
        res = await fetch_number(rng)
    num = normalize_number(res["number"]) if res else ""
    if not num:
        return None
    register_number(uid, num, rng)
    if res.get("otp_now") and res.get("otp"):
        add_event(uid, 1)
    return num, res


# [MiahSMS by MiahHost]
def number_text(res, num, rng, inline):
    """inline=True: the layout used when a country button is tapped; False: SAME RANGE / custom range / deep link."""
    flag, cname = get_country_info(num)
    country = f"<blockquote>🌍 COUNTRY: <code>{flag} {html.escape(cname)}</code></blockquote>"
    range_ = f"<blockquote>📶 RANGE: <code>{rng}</code></blockquote>"
    instant = bool(res.get("otp_now") and res.get("otp"))
    otp = html.escape(str(res["otp"])) if instant else ""
    sms = html.escape(str(res.get("sms") or "")) if instant else ""
    if inline:
        text = f"✅ <b>YOUR NUMBER</b> ✅\n\n{country}\n{range_}\n<blockquote>📞 NUMBER: <code>+{num}</code></blockquote>"
        if instant:
            text += f"\n<blockquote>🔑 OTP: <code>{otp}</code></blockquote>"
            text += f"\n<blockquote>📩 SMS: <code>{sms}</code></blockquote>" if sms else ""
            return text + "\n\n<b>✅ OTP RECEIVED INSTANTLY!</b>"
        return text + "\n\n<b>📩 SMS STATUS: ⏳ WAITING...</b>"
    if instant:
        block = f"<blockquote>📞 NUMBER: <code>+{num}</code>\n🔑 OTP: <code>{otp}</code>" + (f"\n📩 SMS: <code>{sms}</code>" if sms else "") + "</blockquote>"
        status = "✅ OTP RECEIVED INSTANTLY!"
    else:
        block = f"<blockquote>📞 NUMBER: <code>+{num}</code></blockquote>"
        status = "📩 SMS STATUS: ⏳ WAITING..."
    return f"✅ <b>YOUR NUMBER DETAILS</b> ✅\n\n{country}\n{range_}\n\n{block}\n\n<b>{status}</b>"


# [MiahSMS by MiahHost]
async def alloc_inline(query, rng):
    got = await allocate(query.from_user.id, rng)
    if not got:
        await query.message.edit_text(
            "❌ <b>No number found.</b>\n\n<blockquote>⚠️ No number is available in this range right now, "
            "or the server is busy.\nPlease try another range.</blockquote>", parse_mode="HTML", reply_markup=BACK_KB)
        return
    num, res = got
    await query.message.edit_text(number_text(res, num, rng, True), parse_mode="HTML", reply_markup=NUMBER_KB)


# [MiahSMS by MiahHost]
async def send_number(context, chat_id, uid, rng, searching="🔍 SEARCHING . . ."):
    status = await context.bot.send_message(chat_id=chat_id, text=searching)
    try:
        got = await allocate(uid, rng)
        if not got:
            await status.edit_text("❌ NO NUMBERS FOUND. TRY A VALID RANGE.")
            return
        num, res = got
        await status.edit_text(number_text(res, num, rng, False), parse_mode="HTML", reply_markup=NUMBER_KB)
    except Exception as e:
        print(f"Number Error: {e}")
        await status.edit_text(f"❌ System Error: {e}")


# [MiahSMS by MiahHost]
async def show_app_selection(update, context):
    uid = update.effective_user.id
    if not _services:
        await refresh_services()
    off = disabled_services()
    services = [s for s in _services if s.get("sid") not in off]
    if not services:
        await update.message.reply_text("⚠️ <b>No service available</b>\n⏳ Please try again in a moment.",
                                        parse_mode="HTML", reply_markup=main_keyboard(uid))
        return
    context.user_data["la_services"] = services          # shares the cached dicts — no per-user copy
    await update.message.reply_text("📞 <b>GET NUMBER</b>\n\n<blockquote>✨ Select your preferred <b>Service</b> from below:</blockquote>",
                                    parse_mode="HTML", reply_markup=services_keyboard(services))


# ==================== SEARCH OTP ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
async def search_otp(update, context, target):
    uid = update.effective_user.id
    kb = main_keyboard(uid)
    # users may only search numbers they took themselves
    if uid not in ADMINS and range_owner(target) != str(uid):
        await update.message.reply_text(
            "🚫 <b>এই নাম্বারটি আপনার নেওয়া নয়।</b>\n\n<blockquote>শুধু নিজের নেওয়া নাম্বারের OTP সার্চ করা যাবে।</blockquote>",
            parse_mode="HTML", reply_markup=kb)
        return
    status = await update.message.reply_text("🔍 SEARCHING IN SERVER...")
    try:
        async with SEM:
            data = (await http.get(f"{BASE_URL}/api/success-otp-info")).json().get("data")
        if not isinstance(data, dict) or "otps" not in data:
            await status.edit_text("❌ SERVER RETURNED AN ERROR.")
            await update.message.reply_text("🔙 Returning to Main Menu...", reply_markup=kb)
            return
        found = [o for o in data["otps"] if normalize_number(o.get("number", "")) == target]
        if not found:
            await status.edit_text("━━━━━━━━━━━━━━━━━━\n❌ NO OTP FOUND\n━━━━━━━━━━━━━━━━━━\n\n"
                                   f"📞 NUMBER:\n`+{target}`\n\n⏳ PLEASE TRY AGAIN LATER\n━━━━━━━━━━━━━━━━━━", parse_mode="Markdown")
            await update.message.reply_text("🔙 RETURNING TO MAIN MENU...", reply_markup=kb)
            return
        await status.delete()
        flag, cname = get_country_info(target)
        for o in found:
            sms = o.get('message') or o.get('otp') or o.get('sms') or "No Content Found"
            code = extract_otp(sms)
            key = str(o.get("otp_id", "")) or f"{target}_{sms}"
            paid = credit_otp(key, uid, code, target)
            await update.message.reply_text(
                f"✅ <b>OTP FOUND!</b>\n\n"
                f"<blockquote>🌍 COUNTRY: <code>{flag} {cname}</code></blockquote>\n"
                f"<blockquote>📱 SERVICE: <code>{detect_service(sms)}</code></blockquote>\n"
                f"<blockquote>📞 NUMBER: <code>+{target}</code></blockquote>\n"
                f"<blockquote>🔑 OTP: <code>{html.escape(code)}</code></blockquote>\n\n"
                f"<blockquote>📩 FULL SMS:\n<code>{html.escape(str(sms))}</code></blockquote>\n\n"
                f"<b>{f'💵 ADD BALANCE FOR {get_otp_rate():.2f} BDT' if paid else '❌ ALREADY PAID'}</b>",
                parse_mode="HTML", reply_markup=kb)
    except Exception as e:
        try:
            await status.edit_text(f"❌ Error: {e}")
        except Exception:
            await update.message.reply_text(f"❌ Error: {e}")
        await update.message.reply_text("🔙 Returning to Main Menu...", reply_markup=kb)


# ==================== 2FA, LEADERBOARD, PROFILE, BALANCE, REFER ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
async def get_2fa_prompt(update, context):
    context.user_data["mode"] = "get_2fa"
    await update.message.reply_text("⚡ <b>GET 2FA CODE</b> ⚡\n\n<blockquote>🔑 ENTER YOUR 2FA SECRET KEY:</blockquote>", parse_mode="HTML")


# [MiahSMS by MiahHost]
async def process_2fa_key(update, context, text):
    context.user_data.pop("mode", None)
    key = text.replace(" ", "").strip()
    try:
        code = pyotp.TOTP(key).now()
    except Exception:
        await update.message.reply_text("❌ <b>INVALID 2FA SECRET KEY</b>\n\n⚠️ Please send a valid base32 key.",
                                        parse_mode="HTML", reply_markup=main_keyboard(update.effective_user.id))
        return
    now = datetime.now()
    await update.message.reply_text(
        "✅ <b>2FA CODE GENERATED!</b>\n\n"
        f"<blockquote>🔑 KEY: <code>{key}</code></blockquote>\n"
        f"<blockquote>🔢 CODE: <code>{code}</code></blockquote>\n"
        f"<blockquote>⏳ EXPIRES IN: 30 SECONDS</blockquote>\n"
        f"📅 {now.strftime('%d %B, %Y')} | {now.strftime('%I:%M %p')}", parse_mode="HTML")


# [MiahSMS by MiahHost]
async def leaderboard(update, context):
    uid = update.effective_user.id
    rows = top_today()
    if not rows:
        msg = "<b>🏆 TOP 10 OTP LEADERBOARD 🏆</b>\n━━━━━━━━━━━━━━━━━━━━\n\n❌ No one has received an OTP today yet.\n"
    else:
        msg = "<b>🏆 TOP 10 OTP RECEIVERS (TODAY) 🏆</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        for i, (u, count, name) in enumerate(rows, 1):
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}️⃣")
            msg += f"{medal} <b>{html.escape(name or f'User {u}')}</b>\n   🔑 <code>{count}</code> OTPs\n\n"
        msg += "━━━━━━━━━━━━━━━━━━━━\n📊 <i>Resets daily at 12 AM</i>"
    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=main_keyboard(uid))


# [MiahSMS by MiahHost]
async def show_profile(update, context):
    u = update.effective_user
    t, s = T(u.id), user_stats(u.id)
    await update.message.reply_text(
        f"{t['profile_title']}\n\n"
        f"<blockquote>🏷️ {t['profile_name']}: <b>{html.escape(u.full_name)}</b></blockquote>\n"
        f"<blockquote>🆔 {t['profile_username']}: @{html.escape(u.username or t['no_username'])}</blockquote>\n"
        f"<blockquote>🗝️ {t['profile_id']}: <code>{u.id}</code></blockquote>\n\n"
        f"<blockquote>💵 {t['profile_balance']}: <b>{format_balance(get_user(u.id)[0])} BDT</b></blockquote>\n\n"
        f"✨ <b>{t['profile_today']}</b>\n"
        f"<blockquote>📱 {t['profile_numbers']}: {s['today_numbers']}\n🔑 {t['profile_otps']}: {s['today_otps']}</blockquote>\n\n"
        f"🔥 <b>{t['profile_7d']}</b>\n"
        f"<blockquote>📱 {t['profile_numbers']}: {s['last7d_numbers']}\n🔑 {t['profile_otps']}: {s['last7d_otps']}</blockquote>\n\n"
        f"🌐 <b>{t['profile_all']}</b>\n"
        f"<blockquote>📱 {t['profile_numbers']}: {s['total_numbers']}\n🔑 {t['profile_otps']}: {s['total_otps']}</blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[_ib(t["btn_language"], "primary", callback_data="lang_menu")]]))


# [MiahSMS by MiahHost]
async def show_balance(update, context):
    uid = update.effective_user.id
    t = T(uid)
    await update.message.reply_text(
        f"{t['balance_title']}\n\n<blockquote>💵 {t['balance_total']}: <b>{format_balance(get_user(uid)[0])} BDT</b></blockquote>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[_ib(t["btn_withdraw"], "primary", callback_data="withdraw_start")]]))


# [MiahSMS by MiahHost]
async def ask_search_otp(update, context):
    context.user_data["mode"] = "search_otp"
    await update.message.reply_text(T(update.effective_user.id)["search_otp_prompt"], parse_mode="Markdown")


# [MiahSMS by MiahHost]
async def show_support(update, context):
    t = T(update.effective_user.id)
    await update.message.reply_text(
        t["support_text"], parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[_ib(t["btn_support_inline"], "primary", url=SUPPORT_LINK)],
                                           [_ib(t["btn_developer"], "danger", url=DEVELOPER_LINK)],
                                           [_ib(t["btn_active_range"], "success", url=RANGE_GROUP_LINK)]]))


# [MiahSMS by MiahHost]
async def refer_command(update, context):
    uid = update.effective_user.id
    refers = refs_of(uid)
    await update.message.reply_text(
        f"🎁 <b>REFER AND EARN SYSTEM</b> 🎁\n\n"
        f"<blockquote>🚀 INVITE FRIENDS &amp; EARN {int(REFERRAL_PRICE)} BDT EACH! 💸</blockquote>\n\n"
        f"<b>🔗 YOUR REFERRAL LINK:</b>\n"
        f"<blockquote><code>https://t.me/{context.bot.username}?start={uid}</code></blockquote>\n\n"
        f"<b>📊 YOUR STATS:</b>\n"
        f"<blockquote>👥 TOTAL REFERS: {refers}\n"
        f"💰 TOTAL EARNED: {format_balance(refers * REFERRAL_PRICE)} BDT</blockquote>\n\n"
        f"✨ <b>SHARE LINK &amp; EARN MONEY!</b> ✨",
        parse_mode="HTML", disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup([[_ib("👥 YOUR REFERRAL", "primary", callback_data=f"my_ref_{uid}")]]))


# ==================== WITHDRAW ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
async def wd_method(update, context, text):
    on = flags("payment_flags", DEFAULT_PAYMENT_FLAGS)
    for key, label in PAYMENT_METHOD_LABELS.items():
        if text == label and on.get(key, True):
            context.user_data.update(wd_method=PAYMENT_METHOD_NAMES[key], wd_key=key, mode="wd_amount")
            await update.message.reply_text(
                f"<blockquote>💸 SEND YOUR AMOUNT!\n💵 TOTAL BALANCE: {format_balance(get_user(update.effective_user.id)[0])} BDT</blockquote>\n\n"
                f"<blockquote>📉 MINIMUM WITHDRAW {get_min_withdraw(key):.0f} BDT</blockquote>",
                parse_mode="HTML", reply_markup=CANCEL_KB)
            return
    await update.message.reply_text("⚠️ PLEASE SELECT A VALID PAYMENT METHOD!", reply_markup=withdraw_method_keyboard())


# [MiahSMS by MiahHost]
async def wd_amount(update, context, text):
    ud = context.user_data
    try:
        amount = float(text)
    except ValueError:
        await update.message.reply_text("⚠️ PLEASE SEND A VALID AMOUNT!", reply_markup=CANCEL_KB)
        return
    low = get_min_withdraw(ud.get("wd_key"))
    if amount < low or amount > MAX_WITHDRAW:
        await update.message.reply_text(f"📉 MIN: {low:.0f} BDT | MAX: {MAX_WITHDRAW} BDT", reply_markup=CANCEL_KB)
        return
    if amount > get_user(update.effective_user.id)[0]:
        await update.message.reply_text("🚫 INSUFFICIENT BALANCE!", reply_markup=CANCEL_KB)
        return
    ud["wd_amount"], ud["mode"] = amount, "wd_number"
    if ud.get("wd_key") == "pm_binance":
        await update.message.reply_text("🆔 PLEASE SEND YOUR BINANCE ID!\n\n<blockquote>🔢 EXAMPLE: 432767980</blockquote>",
                                        parse_mode="HTML", reply_markup=CANCEL_KB)
    else:
        await update.message.reply_text("📞 PLEASE SEND YOUR PAYMENT NUMBER!\n\n<blockquote>🔢 EXAMPLE: 017XXXXXXXX</blockquote>",
                                        parse_mode="HTML", reply_markup=CANCEL_KB)


# [MiahSMS by MiahHost]
async def wd_number(update, context, text):
    ud = context.user_data
    binance = ud.get("wd_key") == "pm_binance"
    if binance and not is_valid_binance_id(text):
        await update.message.reply_text("⚠️ PLEASE SEND A VALID BINANCE ID!", reply_markup=CANCEL_KB)
        return
    if not binance and not is_valid_bangladesh_number(text):
        await update.message.reply_text("⚠️ PLEASE SEND VALID NUMBER! 017XXXXXXXX", reply_markup=CANCEL_KB)
        return
    ud["temp_withdraw"] = {"method": ud.get("wd_method"), "amount": ud.get("wd_amount"), "number": text, "pid": generate_payment_id()}
    ud.pop("mode", None)
    await update.message.reply_text(
        "✨ <b>YOUR PAYMENT DETAILS!</b> ✨\n\n"
        f"<blockquote>📝 METHOD: {ud.get('wd_method')}\n📞 {'BINANCE ID' if binance else 'NUMBER'}: {text}\n\n"
        f"✅ CORRECT → CONFIRM\n❌ WRONG → CANCEL</blockquote>", parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[_ib("❌ CANCEL", "danger", callback_data="withdraw_cancel"),
                                            _ib("✅ CONFIRM", "success", callback_data="withdraw_confirm")]]))


# [MiahSMS by MiahHost]
async def withdraw_confirm(query, context):
    uid = query.from_user.id
    tmp = context.user_data.pop("temp_withdraw", None)     # popped first: a double-tap can't submit twice
    context.user_data.pop("mode", None)
    if not tmp:
        await query.message.reply_text("⚠️ SESSION EXPIRED.", reply_markup=main_keyboard(uid))
        return
    method, amount, number, pid = tmp["method"], tmp["amount"], tmp["number"], tmp["pid"]
    with Tx():
        if try_deduct(uid, amount) is None:
            ok = False
        else:
            ok = True
            db.execute("INSERT INTO wd VALUES(?,?,?,?,?,?,?)", (pid, str(uid), method, amount, number, "pending", datetime.now().isoformat()))
    if not ok:
        await query.message.edit_text("🚫 INSUFFICIENT BALANCE! Your balance may have changed since you started this request.")
        return
    label = "BINANCE ID" if method == "BINANCE" else "NUMBER"
    await query.message.edit_text(
        f"✅ <b>WITHDRAWAL REQUEST SUBMITTED</b> ✅\n\n<blockquote>📝 METHOD: <code>{method}</code>\n"
        f"📞 {label}: <code>{number}</code>\n💰 AMOUNT: <code>{format_balance(amount)} BDT</code>\n🆔 ID: <code>{pid}</code></blockquote>",
        parse_mode="HTML")
    await context.bot.send_message(uid, "?? <b>WITHDRAW REQUEST SUBMITTED!</b>", parse_mode="HTML", reply_markup=main_keyboard(uid))
    usd = f"\n💵 USD (≈{BDT_TO_USD_RATE} BDT/$): <code>{amount / BDT_TO_USD_RATE:.2f} USD</code>" if method == "BINANCE" else ""
    admin_msg = (f"✅ <b>NEW WITHDRAWAL REQUEST</b>\n\n<blockquote>🆔 USER: <code>{uid}</code>\n📝 METHOD: <code>{method}</code>\n"
                 f"📞 {label}: <code>{number}</code>\n💰 AMOUNT: <code>{format_balance(amount)} BDT</code>{usd}\n🆔 ID: <code>{pid}</code></blockquote>")
    kb = InlineKeyboardMarkup([[_ib("❌ REJECT", "danger", callback_data=f"admin_reject_{pid}"),
                                _ib("✅ APPROVE", "success", callback_data=f"admin_approve_{pid}")]])
    for a in ADMINS:
        try:
            await context.bot.send_message(a, admin_msg, parse_mode="HTML", reply_markup=kb)
        except Exception as e:
            print(f"Admin notify fail {a}: {e}")


# [MiahSMS by MiahHost]
async def withdraw_cancel(query, context):
    uid = query.from_user.id
    context.user_data.pop("temp_withdraw", None)
    context.user_data.pop("mode", None)
    await query.message.edit_text("❌ WITHDRAW CANCELLED")
    await context.bot.send_message(uid, T(uid)["menu_prompt"], parse_mode="Markdown", reply_markup=main_keyboard(uid))


# [MiahSMS by MiahHost]
async def admin_decide(query, context, pid, approve):
    """Approve or reject a withdraw request. Returns a toast tuple when nothing was done."""
    with Tx():                                   # no awaits inside a transaction
        row = db.execute("SELECT uid, method, amount, number, status FROM wd WHERE pid=?", (pid,)).fetchone()
        if row is not None and row[4] not in ("approved", "rejected"):
            db.execute("UPDATE wd SET status=? WHERE pid=?", ("approved" if approve else "rejected", pid))
            new_balance = None if approve else add_balance(row[0], row[2])         # rejected => refund
    if row is None:
        await query.message.reply_text("⚠️ REQUEST NOT FOUND!")
        return None
    if row[4] in ("approved", "rejected"):
        return (f"⚠️ Already {row[4]}, no action taken.", True)
    uid, method, amount, number = row[:4]
    try:
        if approve:
            await context.bot.send_message(uid, f"🎉 <b>WITHDRAWAL APPROVED!</b>\n\n<blockquote>📝 METHOD: <code>{method}</code>\n"
                                                f"📞 NUMBER: <code>{number}</code>\n💰 AMOUNT: <code>{format_balance(amount)} BDT</code></blockquote>", parse_mode="HTML")
        else:
            await context.bot.send_message(uid, f"❌ <b>WITHDRAWAL REQUEST REJECTED</b>\n\n<blockquote>💰 AMOUNT REFUNDED: <code>{format_balance(amount)} BDT</code>\n"
                                                f"💵 NEW BALANCE: <code>{format_balance(new_balance)} BDT</code></blockquote>\n\nContact admin for more info.", parse_mode="HTML")
    except Exception:
        pass
    await query.message.edit_text((f"✅ APPROVED | User: {uid} | Amount: {format_balance(amount)} BDT" if approve
                                   else f"❌ REJECTED & REFUNDED | User: {uid} | Amount: {format_balance(amount)} BDT"), reply_markup=None)
    return None


# ==================== ADMIN: input modes (each receives the text the admin typed) ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def _end(context):
    context.user_data.pop("mode", None)


# [MiahSMS by MiahHost]
def _pos_float(text):
    v = float(text.strip())
    if v <= 0:
        raise ValueError
    return v


# [MiahSMS by MiahHost]
async def m_user_id(update, context, text):
    """Shared first step of add / remove balance, ban and unban."""
    mode = context.user_data["mode"]
    if not text.isdigit():
        await update.message.reply_text("❌ INVALID USER ID!")
        return
    target = int(text)
    if mode in ("add_bal_user", "rem_bal_user"):
        if not user_exists(target):
            _end(context)
            await update.message.reply_text("❌ USER NOT FOUND!")
            return
        context.user_data.update(target=target, mode="add_bal_amt" if mode == "add_bal_user" else "rem_bal_amt")
        await update.message.reply_text("💵 SEND AMOUNT TO ADD:" if mode == "add_bal_user" else "💸 SEND AMOUNT TO REMOVE:")
    elif mode == "ban":
        _end(context)
        if not user_exists(target):
            await update.message.reply_text("❌ USER NOT FOUND!")
        elif is_banned(target):
            await update.message.reply_text("⚠️ USER IS ALREADY BANNED!")
        else:
            ban(target)
            try:
                await context.bot.send_message(target, "🚫 **YOU HAVE BEEN BANNED**\n📞 Contact support.", parse_mode="Markdown")
            except Exception:
                pass
            await update.message.reply_text(f"✅ USER `{text}` BANNED!", parse_mode="Markdown", reply_markup=SYSTEM_KB)
    else:                                                         # unban
        _end(context)
        if not is_banned(target):
            await update.message.reply_text("⚠️ THIS USER IS NOT BANNED!")
        else:
            unban(target)
            try:
                await context.bot.send_message(target, "✅ **YOU HAVE BEEN UNBANNED!** Use /start", parse_mode="Markdown")
            except Exception:
                pass
            await update.message.reply_text(f"✅ USER `{text}` UNBANNED!", parse_mode="Markdown", reply_markup=SYSTEM_KB)


# [MiahSMS by MiahHost]
async def m_balance_amount(update, context, text):
    ud = context.user_data
    add = ud["mode"] == "add_bal_amt"
    try:
        amount = _pos_float(text)
    except ValueError:
        await update.message.reply_text("❌ INVALID AMOUNT!")
        return
    target = ud.get("target")
    _end(context)
    ud.pop("target", None)
    if not target:
        await update.message.reply_text("⚠️ SESSION EXPIRED.")
        return
    if not add and amount > balance_of(target):
        await update.message.reply_text(f"❌ INSUFFICIENT BALANCE! Current: {format_balance(balance_of(target))} BDT")
        return
    new = add_balance(target, amount if add else -amount)
    if add:
        await update.message.reply_text(f"✅ **ADD BALANCE SUCCESSFUL**\n🆔 USER: `{target}`\n💰 ADDED: `{format_balance(amount)} BDT`\n"
                                        f"📈 NEW BALANCE: `{format_balance(new)} BDT`", parse_mode="Markdown")
        note = f"🎉 ADMIN ADDED `{format_balance(amount)} BDT` TO YOUR ACCOUNT!\n💵 NEW BALANCE: `{format_balance(new)} BDT`"
    else:
        await update.message.reply_text(f"✅ **REMOVE BALANCE SUCCESSFUL**\n🆔 USER: `{target}`\n💸 REMOVED: `{format_balance(amount)} BDT`\n"
                                        f"📉 NEW BALANCE: `{format_balance(new)} BDT`", parse_mode="Markdown")
        note = f"⚠️ ADMIN REMOVED `{format_balance(amount)} BDT` FROM YOUR ACCOUNT!\n💵 NEW BALANCE: `{format_balance(new)} BDT`"
    try:
        await context.bot.send_message(target, note, parse_mode="Markdown")
    except Exception:
        pass


# [MiahSMS by MiahHost]
async def m_otp_rate(update, context, text):
    _end(context)
    try:
        rate = _pos_float(text)
    except ValueError:
        await update.message.reply_text("❌ INVALID RATE! SEND A POSITIVE NUMBER, e.g. 0.60", reply_markup=SYSTEM_KB)
        return
    set_otp_rate(rate)
    await update.message.reply_text(f"✅ **OTP RATE UPDATED**\n💱 NEW RATE: `{rate:.2f} BDT` PER OTP", parse_mode="Markdown", reply_markup=SYSTEM_KB)


# [MiahSMS by MiahHost]
async def m_min_wd(update, context, text):
    key = context.user_data.pop("min_key", None)
    _end(context)
    if key not in PAYMENT_METHOD_LABELS:
        await update.message.reply_text("⚠️ Session expired — please reopen MINIMUM WITHDRAW LIMITS.", reply_markup=ADMIN_KB)
        return
    try:
        amount = _pos_float(text)
    except ValueError:
        await update.message.reply_text("❌ INVALID AMOUNT! SEND A POSITIVE NUMBER, e.g. 50", reply_markup=ADMIN_KB)
        return
    set_min_withdraw(key, amount)
    await update.message.reply_text(f"✅ **MINIMUM WITHDRAW UPDATED**\n{PAYMENT_METHOD_LABELS[key]} — NEW MINIMUM: `{amount:.0f} BDT`",
                                    parse_mode="Markdown", reply_markup=ADMIN_KB)


# [MiahSMS by MiahHost]
async def m_user_status(update, context, text):
    if not text.isdigit():
        await update.message.reply_text("❌ INVALID ID!")
        return
    _end(context)
    s = user_stats(text)
    await update.message.reply_text(
        f"👤 <b>USER STATUS</b> — <code>{text}</code>\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✨ TODAY: 📱 {s['today_numbers']} | 🔑 {s['today_otps']}\n"
        f"🔥 7 DAYS: 📱 {s['last7d_numbers']} | 🔑 {s['last7d_otps']}\n"
        f"🌐 ALL TIME: 📱 {s['total_numbers']} | 🔑 {s['total_otps']}", parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[_ib("📂 CHECK ALL DATA", "primary", callback_data=f"full_logs_{text}")]]))


# ==================== ADMIN: broadcast ====================  [MiahSMS by MiahHost]
_MEDIA = (("photo", "send_photo"), ("video", "send_video"), ("document", "send_document"),
          ("audio", "send_audio"), ("voice", "send_voice"), ("animation", "send_animation"))


# [MiahSMS by MiahHost]
def _wrap_ranges(text):
    """Puts <code>..</code> around ranges like 237XXX (3+ digits followed by 3+ X) so they are click-to-copy."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i].isdecimal():
            j = i
            while j < n and text[j].isdecimal():
                j += 1
            k = j
            while k < n and text[k] in "xX":
                k += 1
            if j - i >= 3 and k - j >= 3:
                out.append("<code>" + text[i:k] + "</code>")
            else:
                out.append(text[i:k])
            i = k
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


# [MiahSMS by MiahHost]
def _notice(text):
    if not text:
        return "<blockquote>📢 <b>ADMIN NOTICE :</b></blockquote>"
    return f"<blockquote>📢 <b>ADMIN NOTICE :</b></blockquote>\n\n{_wrap_ranges(str(text))}"


# [MiahSMS by MiahHost]
async def _send_one(bot, target, m):
    cap = _notice(m.caption) if m.caption else None
    if m.text:
        await bot.send_message(chat_id=target, text=_notice(m.text), parse_mode="HTML")
        return
    for attr, meth in _MEDIA:
        obj = getattr(m, attr)
        if obj:
            await getattr(bot, meth)(chat_id=target, caption=cap, parse_mode="HTML" if cap else None,
                                     **{attr: obj[-1].file_id if attr == "photo" else obj.file_id})
            return
    if m.sticker:
        await bot.send_sticker(chat_id=target, sticker=m.sticker.file_id)
        return
    try:
        await bot.copy_message(chat_id=target, from_chat_id=m.chat_id, message_id=m.message_id)
    except Exception:
        await bot.send_message(chat_id=target, text="📢 <b>ADMIN NOTICE :</b>\n\nYou have a new message, but it could not be displayed.", parse_mode="HTML")


# [MiahSMS by MiahHost]
async def broadcast(update, context):
    uid, m = update.effective_user.id, update.message
    _end(context)
    targets = [r[0] for r in db.execute("SELECT uid FROM users")]
    if not targets:
        await m.reply_text("❌ No users found to send to!")
        return
    status = await m.reply_text(f"🚀 <b>Broadcast started...</b>\n🎯 Target: {len(targets)} users.", parse_mode="HTML")
    ok, bad = [], []
    for t in targets:
        try:
            await _send_one(context.bot, int(t), m)
            ok.append(t)
        except Exception as e:
            print(f"Broadcast fail to {t}: {e}")
            bad.append(t)
        await asyncio.sleep(0.05)
    await status.delete()
    await context.bot.send_message(
        chat_id=uid, parse_mode="HTML", reply_markup=main_keyboard(uid),
        text=f"✅ <b>ADMIN NOTICE COMPLETE !</b>\n\n📊 <b>BROADCAST REPORT:</b>\n\n"
             f"<blockquote>✅ SUCCESSFULLY SENT: {len(ok)} USERS !</blockquote>\n<blockquote>❌ FAILED TO SEND: {len(bad)} USERS !</blockquote>")
    suffix = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(5))
    for ids, prefix, cap in ((ok, "SUCCESS", "✅ Success User List"), (bad, "FAILED", "❌ Failed User List")):
        if ids:
            f = io.BytesIO("\n".join(ids).encode())
            f.name = f"{prefix}_{suffix}.txt"
            await context.bot.send_document(chat_id=uid, document=f, caption=cap)


# ==================== ADMIN: menus & reports ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def manage_services_rows(services):
    off = disabled_services()
    btns = [_ib(f"{'❌' if s.get('sid') in off else '✅'} {s.get('sid', f'Service {i + 1}')}",
                "danger" if s.get("sid") in off else "success", callback_data=f"togsvc_{i}") for i, s in enumerate(services)]
    return [btns[i:i + 2] for i in range(0, len(btns), 2)] + [[_ib("🔙 CLOSE", "danger", callback_data="close_admin_menu")]]


# [MiahSMS by MiahHost]
def payment_rows():
    on = flags("payment_flags", DEFAULT_PAYMENT_FLAGS)
    btns = [_ib(f"{'✅' if on.get(k, True) else '❌'} {label}", "success" if on.get(k, True) else "danger", callback_data=f"togpay_{k}")
            for k, label in PAYMENT_METHOD_LABELS.items()]
    return [btns[i:i + 2] for i in range(0, len(btns), 2)] + [
        [_ib("📉 MINIMUM WITHDRAW LIMITS", "primary", callback_data="minwd_menu")],
        [_ib("🔙 CLOSE", "danger", callback_data="close_admin_menu")]]


# [MiahSMS by MiahHost]
def min_withdraw_rows():
    m = min_withdraw_map()
    btns = [_ib(f"{PAYMENT_METHOD_LABELS[k]}: {m[k]:.0f} BDT", "primary", callback_data=f"selminwd_{k}") for k in PAYMENT_METHOD_LABELS]
    return [btns[i:i + 2] for i in range(0, len(btns), 2)] + [[_ib("🔙 BACK", "danger", callback_data="minwd_back")]]


# [MiahSMS by MiahHost]
def button_rows():
    on = flags("button_flags", DEFAULT_BUTTON_FLAGS)
    btns = [_ib(f"{'✅' if on.get(k, True) else '❌'} {label}", "success" if on.get(k, True) else "danger", callback_data=f"togbtn_{k}")
            for k, label in BUTTON_FLAG_LABELS.items()]
    return [btns[i:i + 2] for i in range(0, len(btns), 2)] + [[_ib("🔙 CLOSE", "danger", callback_data="close_admin_menu")]]


PAYMENT_TEXT = ("💳 <b>PAYMENT SETUP</b>\n\n<blockquote>✅ = shown to users | ❌ = hidden from withdraw list\n"
                "Tap a payment method to turn it on/off, or tap MINIMUM WITHDRAW LIMITS to set each method's own minimum.</blockquote>")


# [MiahSMS by MiahHost]
async def show_payment_menu(update, context):
    await update.message.reply_text(PAYMENT_TEXT, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(payment_rows()))


# [MiahSMS by MiahHost]
async def show_manage_services(update, context):
    if not _services:
        await refresh_services()
    if not _services:
        await update.message.reply_text("⚠️ No services are loaded yet. Please try again in a moment.", reply_markup=SYSTEM_KB)
        return
    context.user_data["admin_svc_list"] = _services
    await update.message.reply_text(
        "📡 <b>MANAGE SERVICES</b>\n\n<blockquote>✅ = shown to users | ❌ = hidden from users\n"
        "Tap a service to enable/disable it in GET NUMBER.</blockquote>", parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(manage_services_rows(_services)))


# [MiahSMS by MiahHost]
async def show_manage_buttons(update, context):
    await update.message.reply_text(
        "🔘 <b>MANAGE BUTTONS</b>\n\n<blockquote>✅ = visible in main menu | ❌ = hidden from main menu\n"
        "Tap a button to show/hide it for users.</blockquote>", parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(button_rows()))


# [MiahSMS by MiahHost]
async def show_ban_list(update, context):
    ids = [r[0] for r in db.execute("SELECT uid FROM banned")]
    if not ids:
        await update.message.reply_text("📜 NO BANNED USERS.", reply_markup=SYSTEM_KB)
        return
    await update.message.reply_text("📜 **BANNED USER LIST**\n━━━━━━━━━━━━━━━━━━━━\n\n" + "".join(f"{i}. `{u}`\n" for i, u in enumerate(ids, 1))
                                    + f"\n📊 Total: {len(ids)}", parse_mode="Markdown", reply_markup=SYSTEM_KB)


# [MiahSMS by MiahHost]
async def show_today_status(update, context):
    tn, to, sn, so, an, ao = global_stats()
    await update.message.reply_text(
        f"📊 <b>SYSTEM STATUS</b>\n━━━━━━━━━━━━━━━━━━━━━━\n\n✨ <b>TODAY</b>\n📱 NUMBERS: {tn}\n🔑 OTPS: {to}\n\n"
        f"🔥 <b>LAST 7 DAYS</b>\n📱 NUMBERS: {sn}\n🔑 OTPS: {so}\n\n🌐 <b>ALL TIME</b>\n📱 NUMBERS: {an}\n🔑 OTPS: {ao}", parse_mode="HTML")


# [MiahSMS by MiahHost]
async def send_user_ids(update, context):
    ids = [r[0] for r in db.execute("SELECT uid FROM users")]
    if not ids:
        await update.message.reply_text("No users found.", reply_markup=USER_MGMT_KB)
        return
    f = io.BytesIO("\n".join(f"{i}. {u}" for i, u in enumerate(ids, 1)).encode())
    f.name = f"ALL_USERS_{len(ids)}.txt"
    await update.message.reply_document(document=f, caption=f"👥 Total Users: {len(ids)}", reply_markup=USER_MGMT_KB)


# [MiahSMS by MiahHost]
async def send_user_balances(update, context):
    rows = db.execute("SELECT uid, balance FROM users").fetchall()
    if not rows:
        await update.message.reply_text("No data.", reply_markup=USER_MGMT_KB)
        return
    total = sum(b for _, b in rows)
    f = io.BytesIO((f"💰 TOTAL BALANCE: {total:.2f} BDT\n\n" + "\n".join(f"{i}. {u}: {b:.2f} BDT" for i, (u, b) in enumerate(rows, 1))).encode())
    f.name = f"BALANCES_{total:.0f}.txt"
    await update.message.reply_document(document=f, caption=f"💵 Total Balance: {total:.2f} BDT", reply_markup=USER_MGMT_KB)


# [MiahSMS by MiahHost]
async def send_referral_report(context, uid, target):
    rows = db.execute("SELECT ts, d FROM act WHERE uid=? AND action='REFERRAL_JOINED' ORDER BY ts", (str(target),)).fetchall()
    text = f"👥 REFERRAL REPORT — {target}\n━━━━━━━━━━━━\nTOTAL: {len(rows)}\n\n" + "".join(
        f"{i}. ID: {d or 'N/A'} | {datetime.fromtimestamp(ts).strftime('%d/%m/%Y %I:%M %p')}\n" for i, (ts, d) in enumerate(rows, 1))
    f = io.BytesIO(text.encode())
    f.name = f"REF_{target}.txt"
    await context.bot.send_document(chat_id=uid, document=f, caption="✅ **REFERRAL DATA**", parse_mode="Markdown")


# [MiahSMS by MiahHost]
async def send_user_report(context, uid, target):
    s, bal = user_stats(target), balance_of(target)
    rows = db.execute("SELECT ts, d FROM act WHERE uid=? AND action='OTP_RECEIVED' ORDER BY ts", (str(target),)).fetchall()
    text = (f"📊 USER DATA REPORT — {target}\n💰 BALANCE: {bal:.2f} BDT\n━━━━━━━━━━━━━━━━━━\n"
            f"TODAY NUMBERS: {s['today_numbers']}\nTODAY OTPS: {s['today_otps']}\n7D NUMBERS: {s['last7d_numbers']}\n"
            f"7D OTPS: {s['last7d_otps']}\nTOTAL NUMBERS: {s['total_numbers']}\nTOTAL OTPS: {s['total_otps']}\n"
            f"━━━━━━━━━━━━━━━━━━\n\nOTP LOGS:\n")
    for i, (ts, d) in enumerate(rows, 1):
        number, _, otp = (d or "").partition("|")
        text += f"{i}. {datetime.fromtimestamp(ts).strftime('%d/%m/%Y %I:%M %p')}\n   📞 {number or 'N/A'}\n   🔑 {otp or 'N/A'}\n\n"
    f = io.BytesIO(text.encode())
    f.name = f"USER_{target}.txt"
    await context.bot.send_document(chat_id=uid, document=f, caption=f"✅ <b>DATA FOR USER: <code>{target}</code></b>", parse_mode="HTML")



# ==================== MESSAGE HANDLER ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
async def to_main(update, context):
    context.user_data.pop("mode", None)
    await update.message.reply_text("🔙 Back to main menu.", reply_markup=main_keyboard(update.effective_user.id))


# [MiahSMS by MiahHost]
async def to_admin(update, context):
    context.user_data.pop("mode", None)
    await update.message.reply_text("🔙 Back to admin panel.", reply_markup=ADMIN_KB)


# [MiahSMS by MiahHost]
async def admin_home(update, context):
    await update.message.reply_text("⌬━━━━━━━━━━━━━━━━━━━━⌬\n   WELCOME ADMIN PANEL\n⌬━━━━━━━━━━━━━━━━━━━━⌬", reply_markup=ADMIN_KB)


# [MiahSMS by MiahHost]
def _screen(text, kb):
    async def go(update, context):
        await update.message.reply_text(text, reply_markup=kb)
    return go


# [MiahSMS by MiahHost]
def _ask(mode, prompt, kb=None, **extra):
    async def go(update, context):
        context.user_data.update(mode=mode, **extra)
        await update.message.reply_text(prompt, reply_markup=kb)
    return go


# [MiahSMS by MiahHost]
async def ask_otp_rate(update, context):
    context.user_data["mode"] = "otp_rate"
    await update.message.reply_text(f"💱 CURRENT OTP RATE: `{get_otp_rate():.2f} BDT`\n\n💵 SEND THE NEW RATE (e.g. 0.60):",
                                    parse_mode="Markdown", reply_markup=CANCEL_KB)


# [MiahSMS by MiahHost]
async def ask_broadcast(update, context):
    context.user_data["mode"] = "broadcast"
    await update.message.reply_text(
        "📢 <b>ADMIN BROADCAST SYSTEM (PRO)</b>\n\n💬 Whatever you send now (Text, Photo, Video, Document, Voice, Audio, Animation, Sticker) "
        "will go out to all users with a professional header.\n\n✨ If it contains a range (e.g. 237XXX), it will automatically become click-to-copy.",
        parse_mode="HTML", reply_markup=CANCEL_KB)


ADMIN_ACTIONS = {
    "🔙 BACK TO MAIN": to_main,
    "🔙 BACK TO ADMIN": to_admin,
    "👥 USER MANAGEMENT": _screen("👥 User Management:", USER_MGMT_KB),
    "⚙️ SYSTEM CONFIGURATION": _screen("⚙️ System Configuration:", SYSTEM_KB),
    "💳 PAYMENT SETUP": show_payment_menu,
    "📈 TODAY ALL STATUS": show_today_status,
    "👤 USER STATUS CHECK": _ask("user_status", "🔍 ENTER TELEGRAM ID:", CANCEL_KB),
    "🆔 ALL USER ID": send_user_ids,
    "💰 ALL USER BALANCE": send_user_balances,
    "📜 BAN USER LIST": show_ban_list,
    "⛔ BAN USER": _ask("ban", "🚫 SEND TELEGRAM ID TO BAN USER:"),
    "🔓 UNBAN USER": _ask("unban", "🔓 SEND TELEGRAM ID TO UNBAN USER:"),
    "➕ ADD BALANCE": _ask("add_bal_user", "💰 SEND USER ID TO ADD BALANCE:"),
    "➖ REMOVE BALANCE": _ask("rem_bal_user", "💸 SEND USER ID TO REMOVE BALANCE:"),
    "💱 OTP RATE": ask_otp_rate,
    "📡 MANAGE SERVICES": show_manage_services,
    "🔘 MANAGE BUTTONS": show_manage_buttons,
    "📢 SEND MESSAGE TO ALL USERS": ask_broadcast,
}


# [MiahSMS by MiahHost]
async def m_search(update, context, text):
    context.user_data.pop("mode", None)
    await search_otp(update, context, normalize_number(text))


# [MiahSMS by MiahHost]
async def m_custom_range(update, context, text):
    context.user_data.pop("mode", None)
    rng = text.upper()
    if not any(c.isdecimal() for c in rng):
        await update.message.reply_text("❌ <b>INVALID RANGE!</b>\n\n<blockquote>Correct example: <code>234XXX</code></blockquote>",
                                        parse_mode="HTML", reply_markup=main_keyboard(update.effective_user.id))
        return
    await send_number(context, update.effective_chat.id, update.effective_user.id, rng)


MODES = {"wd_method": wd_method, "wd_amount": wd_amount, "wd_number": wd_number,
         "add_bal_user": m_user_id, "rem_bal_user": m_user_id, "ban": m_user_id, "unban": m_user_id,
         "add_bal_amt": m_balance_amount, "rem_bal_amt": m_balance_amount,
         "otp_rate": m_otp_rate, "min_wd": m_min_wd, "user_status": m_user_status,
         "get_2fa": process_2fa_key, "search_otp": m_search, "custom_range": m_custom_range}

MENU_ACTIONS = {"btn_profile": show_profile, "btn_balance": show_balance, "btn_refer": refer_command,
                "btn_search_otp": ask_search_otp, "btn_2fa": get_2fa_prompt, "btn_get_number": show_app_selection,
                "btn_leaderboard": leaderboard, "btn_support": show_support}


# [MiahSMS by MiahHost]
async def handle_message(update, context):
    m = update.message
    if m is None:
        return
    uid, ud = update.effective_user.id, context.user_data
    admin = uid in ADMINS
    if ud.get("mode") == "broadcast" and admin:            # any message type (photo, video, file ...)
        if m.text and m.text.strip() == "❌ CANCEL":
            ud.pop("mode", None)
            await m.reply_text("❌ CANCELLED", reply_markup=main_keyboard(uid))
        else:
            await broadcast(update, context)
        return
    if not m.text:
        return
    text = m.text.strip()
    if not admin and is_banned(uid):
        await m.reply_text(T(uid)["banned"], reply_markup=main_keyboard(uid))
        return
    if text == "❌ CANCEL":
        wd = str(ud.get("mode", "")).startswith("wd_")
        ud.clear()
        await m.reply_text("❌ WITHDRAW CANCELLED" if wd else "❌ CANCELLED", reply_markup=main_keyboard(uid))
        return
    if admin and text in ADMIN_ACTIONS:                      # admin buttons always win over a half-finished input
        ud.pop("mode", None)
        await ADMIN_ACTIONS[text](update, context)
        return
    key = MENU_MAP.get(text)
    if key:                                                  # main-menu buttons (either language) always win too
        if key == "btn_admin_panel":
            if admin:
                ud.pop("mode", None)
                await admin_home(update, context)
                return
        elif key in ("btn_get_number", "btn_balance", "btn_refer") or flags("button_flags", DEFAULT_BUTTON_FLAGS).get(key, True):
            ud.pop("mode", None)
            await MENU_ACTIONS[key](update, context)
            return
    handler = MODES.get(ud.get("mode"))
    if handler:
        await handler(update, context, text)
        return
    await m.reply_text(T(uid)["menu_prompt"], parse_mode="Markdown", reply_markup=main_keyboard(uid))


# ==================== COMMANDS ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def user_cmd(fn):
    async def run(update, context):
        uid = update.effective_user.id
        if uid not in ADMINS and is_banned(uid):
            await update.message.reply_text(T(uid)["banned"], reply_markup=main_keyboard(uid))
            return
        await fn(update, context)
    return run


# [MiahSMS by MiahHost]
async def start(update, context):
    u = update.effective_user
    uid = u.id
    if uid not in ADMINS and is_banned(uid):
        await update.message.reply_text(T(uid)["banned"], reply_markup=main_keyboard(uid))
        return
    is_new = add_user_if_new(uid)
    db.execute("UPDATE users SET name=? WHERE uid=? AND name IS NOT ?", (u.full_name, str(uid), u.full_name))
    arg = context.args[0] if context.args else None
    if arg and 'X' in arg.upper():                           # deep link with a range
        await send_number(context, update.effective_chat.id, uid, arg, "🔍 SEARCHING...")
        return
    if arg and arg.isdigit() and is_new and int(arg) != uid and user_exists(arg):
        count = inc_refs(arg)
        if REFERRAL_PRICE:
            add_balance(arg, REFERRAL_PRICE)
        log_act(arg, "REFERRAL_JOINED", uid)
        try:
            await context.bot.send_message(int(arg), f"🎉 <b>NEW REFERRAL!</b>\n\n<blockquote>🗝️ ID: <code>{uid}</code>\n"
                                                     f"💰 REWARD: {format_balance(REFERRAL_PRICE)} BDT\n👥 TOTAL REFERS: {count}</blockquote>", parse_mode="HTML")
        except Exception:
            pass
    context.user_data.clear()
    t = T(uid)
    await update.message.reply_text(t["welcome"], parse_mode="Markdown")
    await update.message.reply_text(t["menu_prompt"], parse_mode="Markdown", reply_markup=main_keyboard(uid))


# ==================== BUTTON CALLBACKS ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
def _idx(data, prefix):
    try:
        return int(data[len(prefix):])
    except ValueError:
        return -1


# [MiahSMS by MiahHost]
async def button_callback(update, context):
    q = update.callback_query
    uid, data, ud = q.from_user.id, q.data, context.user_data
    admin = uid in ADMINS
    toast = None                                             # (text, show_alert) answered once at the end
    if not admin and is_banned(uid):
        await q.answer()
        await q.edit_message_text(T(uid)["banned"])
        return

    async def edit(text, rows):
        try:
            await q.message.edit_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(rows))
        except Exception:
            pass

    async def refresh(rows):
        try:
            await q.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(rows))
        except Exception:
            pass

    if data == "close_admin_menu":
        try:
            await q.message.delete()
        except Exception:
            await refresh([])
    elif data.startswith("togsvc_") and admin:
        services = ud.get("admin_svc_list") or _services
        i = _idx(data, "togsvc_")
        if not 0 <= i < len(services):
            toast = ("⚠️ Service list changed — please reopen MANAGE SERVICES.", True)
        else:
            sid = services[i].get("sid", f"Service {i + 1}")
            now_on = sid not in disabled_services()
            set_service_enabled(sid, not now_on)
            await refresh(manage_services_rows(services))
            toast = (f"{'❌ Disabled' if now_on else '✅ Enabled'}: {sid}", False)
    elif data.startswith("togbtn_") and admin:
        key = data[7:]
        if key not in BUTTON_FLAG_LABELS:
            toast = ("⚠️ Unknown button.", True)
        else:
            was = flags("button_flags", DEFAULT_BUTTON_FLAGS).get(key, True)
            set_flag("button_flags", DEFAULT_BUTTON_FLAGS, key, not was)
            await refresh(button_rows())
            toast = (f"{'❌ Disabled' if was else '✅ Enabled'}: {BUTTON_FLAG_LABELS[key]}", False)
    elif data.startswith("togpay_") and admin:
        key = data[7:]
        if key not in PAYMENT_METHOD_LABELS:
            toast = ("⚠️ Unknown payment method.", True)
        else:
            was = flags("payment_flags", DEFAULT_PAYMENT_FLAGS).get(key, True)
            set_flag("payment_flags", DEFAULT_PAYMENT_FLAGS, key, not was)
            await refresh(payment_rows())
            toast = (f"{'❌ Disabled' if was else '✅ Enabled'}: {PAYMENT_METHOD_LABELS[key]}", False)
    elif data == "minwd_menu" and admin:
        await edit("📉 <b>MINIMUM WITHDRAW LIMITS</b>\n\n<blockquote>Tap a payment method, then send the new minimum amount for that method only.</blockquote>",
                   min_withdraw_rows())
    elif data == "minwd_back" and admin:
        await edit(PAYMENT_TEXT, payment_rows())
    elif data.startswith("selminwd_") and admin:
        key = data[9:]
        if key not in PAYMENT_METHOD_LABELS:
            toast = ("⚠️ Unknown payment method.", True)
        else:
            ud.update(mode="min_wd", min_key=key)
            await q.message.reply_text(f"📉 {PAYMENT_METHOD_LABELS[key]} — CURRENT MINIMUM WITHDRAW: `{get_min_withdraw(key):.0f} BDT`\n\n"
                                       f"💵 SEND THE NEW MINIMUM (e.g. 50):", parse_mode="Markdown", reply_markup=CANCEL_KB)
    elif data == "lang_menu":
        t = T(uid)
        await q.message.reply_text(t["lang_select_prompt"], parse_mode="HTML", reply_markup=InlineKeyboardMarkup([[
            _ib(t["btn_lang_en"], "primary", callback_data="set_lang_en"), _ib(t["btn_lang_bn"], "success", callback_data="set_lang_bn")]]))
    elif data in ("set_lang_en", "set_lang_bn"):
        set_lang(uid, "en" if data == "set_lang_en" else "bn")
        t = T(uid)
        await q.message.reply_text(t["lang_changed"], parse_mode="HTML")
        await context.bot.send_message(uid, t["menu_prompt"], parse_mode="Markdown", reply_markup=main_keyboard(uid))
    elif data.startswith("svc_"):
        services = ud.get("la_services") or _services
        i = _idx(data, "svc_")
        if not 0 <= i < len(services):
            toast = ("Service not found. Please try again.", True)
        else:
            sid, ranges = services[i].get("sid", "Service"), services[i].get("ranges", [])
            if sid in disabled_services():
                toast = ("This service is currently disabled.", True)
            elif not ranges:
                toast = ("No ranges available for this service right now.", True)
            else:
                ud["la_sid"], ud["la_ranges"] = sid, ranges
                await q.message.edit_text(
                    f"📞 <b>GET NUMBER</b>\n\n<blockquote>📱 Service: <b>{html.escape(sid)}</b></blockquote>\n"
                    f"<blockquote>🌍 Select your preferred <b>Country</b>:</blockquote>", parse_mode="HTML", reply_markup=countries_keyboard(ranges))
    elif data.startswith("rng_"):
        ranges, i = ud.get("la_ranges", []), _idx(data, "rng_")
        if not 0 <= i < len(ranges):
            toast = ("Range not found. Please try again.", True)
        else:
            await q.answer()
            await alloc_inline(q, ranges[i])
            return
    elif data == "custom_range":
        ud["mode"] = "custom_range"
        await q.message.edit_text(
            "⚙️ <b>CUSTOM RANGE</b>\n\n<blockquote>📶 Type your custom range.\nExample: <code>234XXX</code> or <code>225XXX</code></blockquote>\n\n"
            "<blockquote>⌨️ Type the range below and Send it:</blockquote>", parse_mode="HTML", reply_markup=BACK_KB)
    elif data == "back_services":
        off = disabled_services()
        services = [s for s in (_services or ud.get("la_services", [])) if s.get("sid") not in off]
        if not services:
            await q.message.edit_text("❌ Could not load services. Please try again later.")
        else:
            ud["la_services"] = services
            await q.message.edit_text("📞 <b>GET NUMBER</b>\n\n<blockquote>📱 Select a <b>Service</b> from below:</blockquote>",
                                      parse_mode="HTML", reply_markup=services_keyboard(services))
    elif data == "same_range":
        rng = last_range.get(uid)
        if not rng:
            toast = ("Range expired — please pick a service again.", True)
        else:
            await q.answer()
            await refresh(GROUP_ONLY_KB.inline_keyboard)
            await send_number(context, q.message.chat_id, uid, rng)
            return
    elif data == "withdraw_start":
        bal, low = get_user(uid)[0], get_min_withdraw()
        if bal < low:
            await q.message.reply_text(f"<blockquote>💵 BALANCE: {format_balance(bal)} BDT\n📉 MIN WITHDRAW: {low:.0f} BDT</blockquote>", parse_mode="HTML")
        else:
            ud["mode"] = "wd_method"
            await q.message.reply_text("💳 SELECT YOUR PAYMENT METHOD!", reply_markup=withdraw_method_keyboard())
    elif data == "withdraw_confirm":
        await q.answer()
        await withdraw_confirm(q, context)
        return
    elif data == "withdraw_cancel":
        await q.answer()
        await withdraw_cancel(q, context)
        return
    elif data.startswith(("admin_approve_", "admin_reject_")) and admin:
        approve = data.startswith("admin_approve_")
        toast = await admin_decide(q, context, data[14 if approve else 13:], approve)
    elif data.startswith("my_ref_") and (admin or data[7:] == str(uid)):
        await send_referral_report(context, uid, data[7:])
    elif data.startswith("full_logs_") and admin:
        await send_user_report(context, uid, data[10:])
    try:
        await q.answer(*(toast or ()))
    except Exception:
        pass


# ==================== MAIN ====================  [MiahSMS by MiahHost]
# [MiahSMS by MiahHost]
async def post_init(app):
    global SEM
    SEM = asyncio.Semaphore(MAX_PARALLEL)
    spawn(monitor_loop(app))
    spawn(liveaccess_loop())
    spawn(pe_startup(app))

# [MiahSMS by MiahHost]
async def post_shutdown(app):
    await http.aclose()
    db.close()


# [MiahSMS by MiahHost]
def build_handlers(app):
    app.add_handler(CommandHandler("start", start))
    for name, fn in (("get1number", show_app_selection), ("searchotp", ask_search_otp), ("balance", show_balance),
                     ("profile", show_profile), ("refer", refer_command), ("leaderboard", leaderboard)):
        app.add_handler(CommandHandler(name, user_cmd(fn)))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.ALL & ~filters.TEXT & ~filters.COMMAND & filters.User(ADMINS), handle_message))



# ==================== PREMIUM EMOJI ENGINE (always on) ====================  [MiahSMS by MiahHost]
# Every message and button this bot sends is converted to premium custom emoji.
# Emoji without a premium version are removed (PE_DROP_UNMAPPED). No switch, no normal mode.
PE_TEXT_MAP_FILE = "premium_text_map.json"
PE_CUSTOM_FILE = "premium_custom_map.json"
PE_PACK_FILE = "premium_pack_map.json"

PE_IDS = {
    "telegram": "5271801931814165886",
    "instagram": "5269682734820777950",
    "facebook": "5269427536453984598",
    "tiktok": "5271527792641595125",
    "x": "5269500885905468781",
    "whatsapp": "5271536803482981220",
    "discord": "5807892405306791778",
    "uber": "5298715455316303708",
    "up": "5244837092042750681",
    "down": "5246762912428603768",
    "add": "5397916757333654639",
    "setting": "5341715473882955310",
    "1st": "5440539497383087970",
    "2st": "5447203607294265305",
    "3rd": "5453902265922376865",
    "free": "5406756500108501710",
    "msg": "5253742260054409879",
    "link": "5271604874419647061",
    "status": "5231200819986047254",
    "home": "5416041192905265756",
    "gift_box": "5970074171449808121",
    "delete": "5422557736330106570",
    "refer_btn": "5420396762189831222",
    "get_number_btn": "5382357040008021292",
    "cross": "5420130255174145507",
    "stop": "5956074558044770726",
    "ban": "5420323339723881652",
    "done": "6298670698948724690",
    "nagad": "5352985330628730418",
    "bkash": "5348469219761626211",
    "rocket": "5346042941196507141",
    "binance": "5348212415077064131",
    "live": "5355102594886833928",
    "channel": "6215074610845585917",
    "admin": "5350396951407895212",
    "waiting": "6217721388736712699",
    "back": "5267490665117275176",
    "leader_board": "5280769763398671636",
    "money": "6233367447789899509",
    "change_number": "5402186569006210455",
}

PE_FLAGS = {
    "🇺🇸": "5913463998522592692",
    "🇺🇦": "5911406692007941050",
    "🇵🇱": "5913550391789752571",
    "🇰🇿": "5913724621433082323",
    "🇨🇳": "5913779335021466780",
    "🇦🇿": "5911197578640233518",
    "🇪🇺": "5911106310585193018",
    "🇦🇲": "5913272455866093666",
    "🇷🇺": "5913274246867456342",
    "🇺🇿": "5911051846104912282",
    "🇩🇪": "5911096835887337583",
    "🇯🇵": "5913293711659241040",
    "🇹🇷": "5910995113881901195",
    "🇧🇾": "5911011185649521599",
    "🇬🇧": "5913443365499703513",
    "🇮🇳": "5913754823643107921",
    "🇧🇷": "5911148568768418614",
    "🇿🇲": "5913564754160389778",
    "🇾🇪": "5913346492512341993",
    "🇻🇳": "5913428887164949581",
    "🇨🇲": "5911172109484167745",
    "🇨🇮": "5222233374948602940",
    "🇲🇬": "5913766918271012920",
    "🇷🇴": "5913460373570195273",
    "🇨🇫": "5913443245240619222",
    "🇹🇬": "5913423260757790970",
    "🇧🇯": "5913735869952430547",
    "🇸🇱": "5911210450657218661",
    "🇧🇩": "5911365056594973179",
    "🇰🇷": "5913371673905598425",
    "🇬🇶": "5911306279967529251",
    "🇬🇱": "5292014752283774878",
    "🇫🇴": "5296469342039327674",
    "🇧🇳": "5911336409163109113",
    "🇧🇬": "5294329219965272288",
    "🇧🇫": "5913407764515786948",
    "🇪🇷": "5433723401464198287",
    "🇲🇼": "5433968339154122439",
    "🇲🇷": "5433859405898594234",
    "🇳🇷": "5434131139889478358",
    "🇸🇦": "4985897134424328239",
    "🇹🇴": "5433640100573491806",
    "🇹🇻": "5433684690923961019",
    "🇹🇼": "5366187256937726720",
    "🇭🇰": "5292166459118606932",
    "🇲🇴": "6323557758096377611",
    "🇨🇺": "5431551436502611633",
    "🇰🇵": "5434142701941437163",
    "🇻🇪": "5434009132753499322",
    "🇸🇾": "5433910876786670092",
    "🇲🇲": "5433666360003540231",
    "🇳🇮": "5334807849418003620",
    "🇬🇳": "5913471858312744319",
    "🇰🇪": "5222279743415531561",
    "🇻🇦": "5911211932420938860",
    "🇻🇺": "5913511535220625585",
    "🇺🇾": "5913623088406204470",
    "🇦🇪": "5913726554168365343",
    "🇺🇬": "5913488939397681980",
    "🇹🇲": "5913315521503170180",
    "🇹🇳": "5911332947419468671",
    "🇹🇹": "5911228635548750294",
    "🇹🇭": "5913617968805187987",
    "🇹🇿": "5911418949844603556",
    "🇹🇯": "5911287639809463107",
    "🇨🇭": "5913271227505448072",
    "🇸🇪": "5911156510162949403",
    "🇸🇿": "5913374525763883286",
    "🇸🇷": "5913275539652611719",
    "🇸🇩": "5911387497799094470",
    "🇪🇸": "5911193287967904547",
    "🇱🇰": "5911293163137406640",
    "🇸🇸": "5911406262511211744",
    "🇿🇦": "5911203119148044594",
    "🇸🇴": "5911397852965244436",
    "🇸🇧": "5911482712929080608",
    "🇸🇮": "5913431983836368644",
    "🇸🇰": "5913751666842145020",
    "🇸🇬": "5911531460808051849",
    "🇸🇨": "5911185183364616913",
    "🇷🇸": "5913592598433369871",
    "🇸🇳": "5910995302860461643",
    "🇸🇹": "5913574331937462345",
    "🇸🇲": "5913587968458625465",
    "🇼🇸": "5913325971158602854",
    "🇰🇳": "5913691898077253637",
    "🇻🇨": "5911318941531116255",
    "🇱🇨": "5911243659344351824",
    "🇵🇸": "5913684768431541668",
    "🇷🇼": "5911455229433352234",
    "🇶🇦": "5911260864983339619",
    "🇵🇷": "5911504350974317480",
    "🇵🇹": "5911023653939581472",
    "🇵🇭": "5911268638874145162",
    "🇵🇪": "5911207993935925780",
    "🇵🇾": "5911014265141072316",
    "🇵🇬": "5911107251183030903",
    "🇵🇦": "5913428968769327174",
    "🇵🇼": "5911283903187915549",
    "🇵🇰": "5913705895375672082",
    "🇴🇲": "5913570801474343473",
    "🇳🇴": "5913617397574537046",
    "🇳🇬": "5911143844304393105",
    "🇳🇪": "5911270086278124251",
    "🇳🇿": "5913640044937089340",
    "🇳🇱": "5913367645226275100",
    "🇳🇵": "5913496520014958723",
    "🇳🇦": "5911108535378252443",
    "🇲🇿": "5911333419865871464",
    "🇲🇦": "5911482111633658301",
    "🇲🇪": "5913239436157522151",
    "🇲🇳": "5911041383564580038",
    "🇲🇨": "5911245347266500057",
    "🇲🇩": "5913456847402045950",
    "🇲🇻": "5913501399097806832",
    "🇲🇱": "5911305266355245916",
    "🇲🇹": "5911023714069123567",
    "🇧🇲": "5913680005312811090",
    "🇲🇶": "5911378005921370347",
    "🇲🇭": "5913235935759175692",
    "🇲🇺": "5913291113204027321",
    "🇲🇽": "5913687302462246518",
    "🇫🇲": "5911271104185373336",
    "🇲🇾": "5913654360063087453",
    "🇲🇰": "5913394029210374721",
    "🇱🇺": "5913390842344640293",
    "🇱🇹": "5911172315642597775",
    "🇱🇮": "5911166650580734660",
    "🇱🇾": "5911236989260140996",
    "🇱🇷": "5913324167272337727",
    "🇰🇮": "5911294443037660118",
    "🇽🇰": "5911433681582429010",
    "🇰🇼": "5913290705182134003",
    "🇰🇬": "5911202161370337549",
    "🇱🇦": "5913718526874489279",
    "🇱🇻": "5913738489882480243",
    "🇱🇧": "5911504273664905447",
    "🇱🇸": "5911059881988723711",
    "🇮🇩": "5913479361620611038",
    "🇮🇷": "5911308891307643032",
    "🇮🇶": "5911382442622587735",
    "🇮🇪": "5913440715504881532",
    "🇮🇱": "5911471936856134692",
    "🇮🇹": "5913688444923547525",
    "🇯🇲": "5913232280742006526",
    "🇯🇴": "5913234136167878475",
    "🇮🇸": "5911047899029967246",
    "🇭🇺": "5913767635530551104",
    "🇭🇳": "5911406889576436289",
    "🇭🇹": "5913459789454643194",
    "🇬🇾": "5913579412883771480",
    "🇬🇼": "5911398694778836149",
    "🇬🇹": "5913324858762072330",
    "🇬🇩": "5913228063084121946",
    "🇬🇷": "5911210399117611448",
    "🇬🇭": "5913391155877252952",
    "🇬🇪": "5913434771270144023",
    "🇬🇲": "5913657267755945883",
    "🇬🇦": "5911037896051137264",
    "🇫🇷": "5913605586414473124",
    "🇫🇮": "5911041344909873378",
    "🇫🇯": "5911393832875856716",
    "🇪🇹": "5911078333168227043",
    "🇩🇴": "5911152099231536123",
    "🇩🇲": "5911377121158107430",
    "🇩🇯": "5911407709915190157",
    "🇩🇰": "5911206009661034712",
    "🇨🇾": "5911023550860366409",
    "🇨🇷": "5911261745451635030",
    "🇨🇬": "5911338788574990168",
    "🇨🇩": "5913770362834783827",
    "🇰🇲": "5911338582416560604",
    "🇰🇭": "5913699998385573485",
    "🇨🇦": "5913623736946265914",
    "🇨🇻": "5913571501554012193",
    "🇹🇩": "5913299849167507310",
    "🇨🇿": "5911198691036764307",
    "🇨🇱": "5911470957603592832",
    "🇨🇴": "5913773060074246009",
    "🇧🇮": "5913766441529642752",
    "🇧🇼": "5911513782722499475",
    "🇧🇦": "5913700002680541032",
    "🇧🇴": "5913638795101606133",
    "🇧🇹": "5913236734623093021",
    "🇦🇷": "5913573356979884082",
    "🇦🇺": "5913632326880858455",
    "🇦🇹": "5911338831524664592",
    "🇧🇸": "5911451643135660214",
    "🇧🇭": "5913581663446634403",
    "🇧🇧": "5911016996740272263",
    "🇧🇪": "5913529642802745141",
    "🇧🇿": "5913355005137522807",
    "🇦🇬": "5913389025573475085",
    "🇦🇴": "5913753316109586411",
    "🇦🇩": "5911314702398396902",
    "🇩🇿": "5913782968563800236",
    "🇦🇱": "5911357458797826163",
    "🇿🇼": "5911092502265336396",
}

for _k, _v in (("🇪🇬", "5913694831539916769"), ("🇪🇨", "5911273865849347408"), ("🇪🇪", "5910986042910969906"),
               ("🇭🇷", "5913692684056269311"), ("🇦🇫", "5913492040364068694"), ("🇸🇻", "5913238624408703010")):
    PE_FLAGS.setdefault(_k, _v)

for _k, _v in (("google", "5429558795015593080"), ("microsoft", "5979047775470358891"), ("snapchat", "5429398137468919845"),
               ("amazon", "5431358656895568355"), ("viber", "5429470576387335368"), ("twitter", "5431899135580087595"),
               ("netflix", "5431641055290235797"), ("spotify", "5429235839244739644"), ("chatgpt", "5429503209548847635"),
               ("imo", "5431378937731129128"), ("wallet", "5429105001655999635"), ("support", "5303138782004924588"),
               ("withdraw", "5445221832074483553"), ("traffic", "5429571662737611814"), ("invite", "5384394344859974865")):
    PE_IDS.setdefault(_k, _v)

PE_EMOJI_KEY = {
    "📞": "get_number_btn", "💰": "money", "💵": "money", "💸": "money",
    "🏆": "leader_board", "💬": "msg", "📩": "msg", "⚙️": "setting",
    "🚫": "ban", "⛔": "ban", "✅": "done", "🔓": "done", "❌": "cross",
    "🔙": "back", "◀️": "back", "📡": "live", "📢": "channel", "⏳": "waiting",
    "🎁": "gift_box", "🔗": "link", "🔄": "change_number", "🗑️": "delete",
    "➕": "add", "📊": "status", "📈": "status",
}
PE_KEYWORD_KEY = {
    "refer": "refer_btn", "telegram": "telegram", "instagram": "instagram",
    "facebook": "facebook", "tiktok": "tiktok", "whatsapp": "whatsapp",
    "discord": "discord", "uber": "uber",
    "bkash": "bkash", "nagad": "nagad", "rocket": "rocket", "binance": "binance",
    "google": "google", "gmail": "google", "microsoft": "microsoft", "snapchat": "snapchat", "amazon": "amazon",
    "viber": "viber", "twitter": "twitter", "netflix": "netflix", "spotify": "spotify", "chatgpt": "chatgpt",
    "imo": "imo",
}
PE_WORD_KEYS = set(["imo"])
PE_LABEL_KEY = {
    "balance": "wallet", "ব্যালেন্স": "wallet", "support": "support", "সাপোর্ট": "support",
    "withdraw": "withdraw", "উইথড্র": "withdraw", "traffic": "traffic", "live traffic": "traffic",
    "invite friend": "invite", "leaderboard": "leader_board", "লিডারবোর্ড": "leader_board",
}

_PE_VS16 = chr(0xFE0F)
PE_EMOJI_ID = {}
for _k, _name in PE_EMOJI_KEY.items():
    if _name in PE_IDS:
        PE_EMOJI_ID[_k] = PE_IDS[_name]
        PE_EMOJI_ID[_k.replace(_PE_VS16, "")] = PE_IDS[_name]

PE_EXTRA_IDS = {
    "👋": "5247133031235329609",
    "🔜": "5440621591387980068",
    "❓": "6113685078825505075",
    "👇": "5231102735817918643",
    "⚠": "5395358455768837479",
    "💝": "5192879906295397710",
    "⭕": "5188699696230573320",
    "🤑": "5310177404474390190",
    "💳": "5999336376342940892",
    "⌛": "5386367538735104399",
    "👤": "5249053508681883137",
    "👛": "5215420556089776398",
    "📥": "5443127283898405358",
    "📆": "5199740957636970134",
    "➡": "6269085886177087845",
    "🎄": "6266905086467773719",
    "✏": "5395444784611480792",
    "✍": "4951897026552922930",
    "😽": "6127238488078163452",
    "⏰": "5348236797606379943",
    "🔔": "5458603043203327669",
    "💱": "5402186569006210455",
    "🟢": "5416081784641168838",
    "ℹ": "5334544901428229844",
    "🎉": "6267117038808870117",
    "🌐": "6206141766064674936",
    "🆔": "5841276284155467413",
    "🔑": "5256248974767046755",
    "🔐": "6114136544312824398",
    "🔧": "5341715473882955310",
    "🌍": "5780471598922337683",
    "🌎": "6206141766064674936",
    "🌏": "6206141766064674936",
    "🗝": "5256248974767046755",
    "📅": "5199740957636970134",
    "📝": "5192739271886282680",
    "👥": "5249053508681883137",
    "😒": "5334763399299506604",
    "🖥": "5334880948259427772",
    "🌟": "5337102391244263212",
    "🕓": "5336983442125001376",
    "❔": "5336850036145823599",
    "🔥": "5337267511261960341",
    "🔢": "5352862640592949843",
    "📁": "5352721946054268944",
    "🚀": "5352597830089347330",
    "📍": "5352922460897452503",
    "🔤": "5352727417842606016",
    "📣": "5352980533150259581",
    "📤": "5353001161878182134",
    "✨": "5352552689983067014",
    "🔹": "5352638632278660622",
    "🎙": "5355102594886833928",
    "📴": "5352974971167611327",
    "📱": "5337132498965010628",
    "🫂": "5420145051336485498",
    "🏢": "5420156334215565595",
    "🛡": "5190447043545438788",
    "🤝": "5192805934073685937",
    "👀": "5190645917711114179",
    "🕹": "5193100774988617665",
    "🧪": "5190781475468915802",
    "🎨": "5190751148704833975",
    "📂": "5257969839313526622",
    "📌": "5318986077455795572",
    "🔍": "5463352748751753567",
    "📶": "5429353834881261942",
    "🚦": "5429571662737611814",
    "🔸": "5429576112323732785",
    "➖": "5870818207383686839",
}
for _k, _name in (("🥇", "1st"), ("🥈", "2st"), ("🥉", "3rd"), ("🏠", "home"), ("⬆", "up"), ("⬇", "down"), ("🛑", "stop"), ("🆓", "free")):
    if _name in PE_IDS and _k not in PE_EXTRA_IDS:
        PE_EXTRA_IDS[_k] = PE_IDS[_name]

PE_EXTRA_BASE = {"🌎": "🌐", "🌏": "🌐", "🗝": "🔑", "📅": "📆", "👥": "👤"}
PE_VERIFY_IDS = True
_PE_BAD = set()

_PE_VS16 = chr(0xFE0F)
PE_EMOJI_ID = {}
for _k, _name in PE_EMOJI_KEY.items():
    if _name in PE_IDS:
        PE_EMOJI_ID[_k] = PE_EMOJI_ID[_k.replace(_PE_VS16, "")] = PE_IDS[_name]

_PE_BMP = frozenset([0x2705, 0x274C, 0x26A0, 0x2728, 0x26A1, 0x2699, 0x26D4, 0x2796, 0x2795, 0x2797,
                     0x25C0, 0x25B6, 0x23F3, 0x231B, 0x2714, 0x2716, 0x2B50, 0x2753, 0x2757, 0x2764,
                     0x260E, 0x2709, 0x270F, 0x2B06, 0x2B07, 0x2B05, 0x27A1, 0x2139, 0x2611, 0x267B,
                     0x2744, 0x270D, 0x2600, 0x2601, 0x26BD, 0x2615, 0x2B55, 0x274E, 0x23E9, 0x23EA, 0x23F0])
_PE_ENDPOINTS = frozenset(["sendMessage", "editMessageText", "editMessageCaption", "editMessageReplyMarkup",
                           "sendPhoto", "sendDocument", "sendVideo", "sendAnimation", "sendAudio"])
_pe_bypass = contextvars.ContextVar("pe_bypass", default=False)


# [MiahSMS by MiahHost]
def _pe_load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


# [MiahSMS by MiahHost]
def _pe_save(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception as e:
        print(f"[premium-emoji] could not save {path}: {e}")


_PE_REVERSE = _pe_load(PE_TEXT_MAP_FILE)     # stripped button label -> original label (so taps still match)
_PE_CUSTOM = _pe_load(PE_CUSTOM_FILE)
_PE_PACK = _pe_load(PE_PACK_FILE)
_PE_MISSING = {}
_PE_STATE = {"off_until": 0.0, "last_error": "", "verified": False, "bad": [], "total": 0}


# [MiahSMS by MiahHost]
def _pe_is_emoji_char(c):
    return 0x1F300 <= c <= 0x1FAFF or c in _PE_BMP


# [MiahSMS by MiahHost]
def _pe_emoji_len(text, i):
    n = len(text)
    c = ord(text[i])
    if c < 0x2000:                       # fast exit for ordinary text (ASCII, Bangla, ...)
        return 0
    if 0x1F1E6 <= c <= 0x1F1FF:
        return 2 if i + 1 < n and 0x1F1E6 <= ord(text[i + 1]) <= 0x1F1FF else 0
    if not _pe_is_emoji_char(c):
        return 0
    j = i + 1
    while j < n:
        d = ord(text[j])
        if d == 0xFE0F or d == 0x20E3 or 0x1F3FB <= d <= 0x1F3FF:
            j += 1
        elif d == 0x200D and j + 1 < n and _pe_is_emoji_char(ord(text[j + 1])):
            j += 2
        else:
            break
    return j - i


# [MiahSMS by MiahHost]
def _pe_has_any(text):
    return any(_pe_emoji_len(text, i) for i in range(len(text)))


# [MiahSMS by MiahHost]
def _pe_lookup(tok):
    base = tok.replace(_PE_VS16, "")
    for table in (_PE_CUSTOM, PE_EMOJI_ID, PE_EXTRA_IDS, _PE_PACK):
        v = table.get(tok) or table.get(base)
        if v:
            if table is PE_EXTRA_IDS and (base, v) in _PE_BAD:
                continue
            return v
    return PE_FLAGS.get(tok)


# [MiahSMS by MiahHost]
def _pe_note_missing(tok):
    key = tok.replace(_PE_VS16, "")
    _PE_MISSING[key] = _PE_MISSING.get(key, 0) + 1


# [MiahSMS by MiahHost]
def _pe_swap(text, budget):
    out, i, n = [], 0, len(text)
    while i < n:
        k = _pe_emoji_len(text, i)
        if not k:
            out.append(text[i])
            i += 1
            continue
        tok = text[i:i + k]
        cid = _pe_lookup(tok)
        if cid and budget[0] < 90:
            budget[0] += 1
            out.append('<tg-emoji emoji-id="' + cid + '">' + tok + '</tg-emoji>')
        elif not cid:
            _pe_note_missing(tok)
            nxt = i + k
            if nxt < n and text[nxt] == " " and (not out or out[-1][-1:] in (" ", chr(10))):
                i += 1
        else:
            out.append(tok)
        i += k
    return "".join(out)


_PE_SKIP = ("<code", "</code", "<pre", "</pre", "<tg-emoji", "</tg-emoji")


# [MiahSMS by MiahHost]
def _pe_pieces(text):
    """Splits HTML into (is_tag, piece) parts."""
    parts, i, n = [], 0, len(text)
    while i < n:
        s = text.find("<", i)
        e = text.find(">", s + 1) if s != -1 else -1
        if s == -1 or e == -1:
            parts.append((False, text[i:]))
            break
        if s > i:
            parts.append((False, text[i:s]))
        parts.append((True, text[s:e + 1]))
        i = e + 1
    return parts


# [MiahSMS by MiahHost]
def _pe_html(text):
    out, skip, budget = [], 0, [0]
    for is_tag, p in _pe_pieces(text):
        if is_tag:
            low = p.lower()
            if low.startswith(_PE_SKIP):
                skip = max(skip + (-1 if low.startswith("</") else 1), 0)
            out.append(p)
        elif skip:
            out.append(p)
        else:
            out.append(_pe_swap(p, budget))
    return "".join(out)


# [MiahSMS by MiahHost]
def _pe_md_to_html(t):
    out, i, n = [], 0, len(t)
    bold = ital = False
    while i < n:
        c = t[i]
        if c == chr(92) and i + 1 < n:
            out.append(html.escape(t[i + 1], quote=False))
            i += 2
            continue
        if t.startswith("```", i):
            j = t.find("```", i + 3)
            if j != -1:
                out.append("<pre>" + html.escape(t[i + 3:j], quote=False) + "</pre>")
                i = j + 3
                continue
        if c == "`":
            j = t.find("`", i + 1)
            if j != -1:
                out.append("<code>" + html.escape(t[i + 1:j], quote=False) + "</code>")
                i = j + 1
                continue
        if c == "*":
            bold = not bold
            out.append("<b>" if bold else "</b>")
        elif c == "_":
            ital = not ital
            out.append("<i>" if ital else "</i>")
        elif c == "[":
            j = t.find("]", i + 1)
            k = t.find(")", j + 2) if j > i + 1 and t[j + 1:j + 2] == "(" else -1
            if k > j + 2:
                out.append('<a href="' + html.escape(t[j + 2:k], quote=True) + '">' + html.escape(t[i + 1:j], quote=False) + "</a>")
                i = k + 1
                continue
            out.append("[")
        else:
            out.append(html.escape(c, quote=False))
        i += 1
    if bold:
        out.append("</b>")
    if ital:
        out.append("</i>")
    return "".join(out).replace("<b></b>", "").replace("<i></i>", "")


# [MiahSMS by MiahHost]
@functools.lru_cache(maxsize=512)
def _pe_label(text):
    """(icon_id, clean_text) for a button label — pure, so cached (labels repeat constantly)."""
    icon, kept, i = None, [], 0
    while i < len(text):
        k = _pe_emoji_len(text, i)
        if k:
            cid = _pe_lookup(text[i:i + k])
            if cid is None:
                _pe_note_missing(text[i:i + k])
            elif icon is None:
                icon = cid
            i += k
        else:
            kept.append(text[i])
            i += 1
    clean = " ".join("".join(kept).split())
    if not clean:
        return None, text
    low = clean.lower()
    words = " " + " ".join("".join(c if (c.isalnum() or c == "_") else " " for c in low).split()) + " "
    for kw, name in PE_KEYWORD_KEY.items():
        if ((" " + kw + " " in words) if kw in PE_WORD_KEYS else (kw in low)) and name in PE_IDS:
            return PE_IDS[name], clean
    label = PE_LABEL_KEY.get(low)
    if label and label in PE_IDS:
        return PE_IDS[label], clean
    return icon, clean


# [MiahSMS by MiahHost]
def _pe_button(b, is_reply):
    if not isinstance(b, dict) or b.get("icon_custom_emoji_id"):
        return False
    text = b.get("text")
    if not isinstance(text, str) or not text:
        return False
    icon, clean = _pe_label(text)
    if icon is None and clean == text:
        return False
    if icon is not None:
        b["icon_custom_emoji_id"] = icon
    if clean != text:
        b["text"] = clean
        if is_reply and _PE_REVERSE.get(clean) != text:
            _PE_REVERSE[clean] = text
            _pe_save(PE_TEXT_MAP_FILE, _PE_REVERSE)
    return True


# [MiahSMS by MiahHost]
def _pe_markup(rm):
    if isinstance(rm, InlineKeyboardMarkup):
        d, key, is_reply = rm.to_dict(), "inline_keyboard", False
    elif isinstance(rm, ReplyKeyboardMarkup):
        d, key, is_reply = rm.to_dict(), "keyboard", True
    else:
        return None
    changed = False
    for row in d.get(key, []):
        for b in row:
            if _pe_button(b, is_reply):
                changed = True
    return type(rm).de_json(d, None) if changed else None


# [MiahSMS by MiahHost]
def _pe_transform(data):
    if data.get("chat_id") is None:
        return None
    new, changed = dict(data), False
    pm = data.get("parse_mode")
    pm = pm if isinstance(pm, str) else ""
    for key, ent in (("text", "entities"), ("caption", "caption_entities")):
        v = data.get(key)
        if not isinstance(v, str) or data.get(ent):
            continue
        if pm == "HTML":
            nv = _pe_html(v)
        elif pm == "Markdown" and _pe_has_any(v):
            nv = _pe_html(_pe_md_to_html(v))
            new["parse_mode"] = "HTML"
        elif not pm and _pe_has_any(v):
            nv = _pe_html(html.escape(v, quote=False))
            new["parse_mode"] = "HTML"
        else:
            continue
        if nv != v:
            new[key] = nv
            changed = True
    nrm = _pe_markup(data.get("reply_markup"))
    if nrm is not None:
        new["reply_markup"] = nrm
        changed = True
    return new if changed else None


# [MiahSMS by MiahHost]
def _pe_fix_raw_updates(result):
    """Incoming taps on keyboard buttons carry the stripped label: map them back to the original text."""
    if not isinstance(result, list):
        return
    for upd in result:
        m = upd.get("message") if isinstance(upd, dict) else None
        if isinstance(m, dict):
            t = m.get("text")
            if isinstance(t, str) and t in _PE_REVERSE and not m.get("entities"):
                m["text"] = _PE_REVERSE[t]


# [MiahSMS by MiahHost]
class PremiumEmojiBot(ExtBot):
    __slots__ = ()

    async def _post(self, endpoint, data=None, *args, **kwargs):
        if endpoint == "getUpdates":
            result = await super()._post(endpoint, data, *args, **kwargs)
            try:
                _pe_fix_raw_updates(result)
            except Exception as e:
                print(f"[premium-emoji] update fix skipped: {e}")
            return result
        new = None
        if isinstance(data, dict) and endpoint in _PE_ENDPOINTS and not _pe_bypass.get() and time.time() >= _PE_STATE["off_until"]:
            try:
                new = _pe_transform(data)
            except Exception as e:
                print(f"[premium-emoji] transform skipped: {e}")
        if new is None:
            return await super()._post(endpoint, data, *args, **kwargs)
        original = dict(data)
        try:
            return await super()._post(endpoint, new, *args, **kwargs)
        except BadRequest as e:                   # Telegram refused the premium version: send the plain one
            _PE_STATE["last_error"] = str(e)
            print(f"[premium-emoji] fallback to normal message: {e}")
            result = await super()._post(endpoint, original, *args, **kwargs)
            _PE_STATE["off_until"] = time.time() + 120
            return result


# [MiahSMS by MiahHost]
async def _pe_verify(bot):
    """One-time check at startup: drops extra icon ids whose emoji does not match (so a wrong icon is never shown)."""
    pairs = {(k, cid): PE_EXTRA_BASE.get(k, k) for k, cid in PE_EXTRA_IDS.items()}
    ids = sorted({cid for _, cid in pairs})
    found = {}
    for i in range(0, len(ids), 200):
        for st in await bot.get_custom_emoji_stickers(ids[i:i + 200]):
            if getattr(st, "custom_emoji_id", None):
                found[st.custom_emoji_id] = (st.emoji or "").replace(_PE_VS16, "")
    bad, report = set(), []
    for (key, cid), want in pairs.items():
        got = found.get(cid)
        if got is None:
            bad.add((key, cid))
            report.append((key, "id not found"))
        elif want.replace(_PE_VS16, "") not in got:
            bad.add((key, cid))
            report.append((key, "is " + got))
    _PE_BAD.clear()
    _PE_BAD.update(bad)
    _pe_label.cache_clear()
    _PE_STATE.update(verified=True, bad=report, total=len(pairs))


# [MiahSMS by MiahHost]
async def pe_startup(app):
    for attempt in range(3):
        try:
            await _pe_verify(app.bot)
            return
        except Exception as e:
            print(f"[premium-emoji] icon check failed ({attempt + 1}/3): {e}")
            await asyncio.sleep(20)


# [MiahSMS by MiahHost]
async def _admin_reply(update, text):
    token = _pe_bypass.set(True)
    try:
        await update.message.reply_text(text)
    finally:
        _pe_bypass.reset(token)


# [MiahSMS by MiahHost]
async def pe_missing(update, context):
    if not is_admin(update.effective_user.id):
        return
    items = [(k, c) for k, c in sorted(_PE_MISSING.items(), key=lambda kv: -kv[1]) if _pe_lookup(k) is None]
    if not items:
        await _admin_reply(update, "All emojis used by the bot have a premium version.")
        return
    await _admin_reply(update, "Emojis WITHOUT a premium version (removed from messages): " + str(len(items)) + "\n\n"
                       + " ".join(k for k, _ in items)[:3000] + "\n\n"
                       "Fix: send  /setpe  followed by the premium version of these emojis (needs a Premium account),\n"
                       "or import a whole pack with  /addpack PackName  (from t.me/addemoji/PackName).")


# [MiahSMS by MiahHost]
async def pe_setpe(update, context):
    if not is_admin(update.effective_user.id):
        return
    pairs = update.message.parse_entities(["custom_emoji"])
    done = []
    for ent, base in pairs.items():
        if getattr(ent, "custom_emoji_id", None):
            _PE_CUSTOM[base.replace(_PE_VS16, "")] = ent.custom_emoji_id
            done.append(base)
    if not done:
        await _admin_reply(update, "Send /setpe together with the premium emojis, e.g.  /setpe  <premium rocket> <premium key> ...")
        return
    _pe_save(PE_CUSTOM_FILE, _PE_CUSTOM)
    _pe_label.cache_clear()
    await _admin_reply(update, "Saved " + str(len(done)) + " premium emoji: " + " ".join(done))


# [MiahSMS by MiahHost]
async def pe_addpack(update, context):
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await _admin_reply(update, "Usage: /addpack PackName   (the last part of t.me/addemoji/PackName)")
        return
    name = context.args[0].strip().rstrip("/").split("/")[-1]
    try:
        pack = await context.bot.get_sticker_set(name)
    except Exception as e:
        await _admin_reply(update, "Could not load that pack: " + str(e))
        return
    added = 0
    for st in pack.stickers:
        cid = getattr(st, "custom_emoji_id", None)
        base = (st.emoji or "").replace(_PE_VS16, "")
        if cid and base and base not in _PE_PACK:
            _PE_PACK[base] = cid
            added += 1
    _pe_save(PE_PACK_FILE, _PE_PACK)
    _pe_label.cache_clear()
    await _admin_reply(update, f"Pack {name}: {added} new emojis added out of {len(pack.stickers)} (total from packs: {len(_PE_PACK)}).")


# [MiahSMS by MiahHost]
async def pe_check(update, context):
    _PE_STATE["off_until"] = 0.0
    u, chat_id = update.effective_user, update.effective_chat.id
    await _admin_reply(update, "\n".join([
        "PREMIUM EMOJI CHECK", "Telegram says YOU have Premium: " + str(bool(getattr(u, "is_premium", False))),
        "Emojis taught: " + str(len(_PE_CUSTOM)) + " custom, " + str(len(_PE_PACK)) + " from packs",
        "Icon check: " + (f"{len(_PE_STATE['bad'])} of {_PE_STATE['total']} dropped" if _PE_STATE["verified"] else "not run yet"),
        "Last Telegram error: " + (_PE_STATE["last_error"] or "none")]))
    test_id = PE_IDS.get("done", "6298670698948724690")
    try:
        await context.bot.send_message(chat_id, '<tg-emoji emoji-id="' + test_id + '">✅</tg-emoji> TEXT TEST: you should see a premium emoji on the left', parse_mode="HTML")
    except Exception as e:
        await _admin_reply(update, "TEXT TEST FAILED. Telegram said: " + str(e))


# [MiahSMS by MiahHost]
def pe_attach(app):
    for name, fn in (("pecheck", pe_check), ("pemissing", pe_missing), ("setpe", pe_setpe), ("addpack", pe_addpack)):
        app.add_handler(CommandHandler(name, fn))



# [MiahSMS by MiahHost]
def main():
    app = (ApplicationBuilder().bot(PremiumEmojiBot(token=BOT_TOKEN)).concurrent_updates(256)
           .post_init(post_init).post_shutdown(post_shutdown).build())
    pe_attach(app)
    build_handlers(app)
    print("🚀 PREMIUM BOT RUNNING...  |  " + "MiahSMS by MiahHost")
    app.run_polling(allowed_updates=["message", "callback_query"], drop_pending_updates=True)


if __name__ == "__main__":
    main()


# ==========================================================================
#  END OF FILE  —  MiahSMS  |  Developed by MiahHost
# ==========================================================================
