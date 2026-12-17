import os
import json
import random
from datetime import date, datetime, timedelta
from functools import wraps
from flask import Flask, request, session, redirect, url_for, send_from_directory

app = Flask(__name__)
app.secret_key = "fallinlove211126"

DATA_FILE = "data.json"
PICS_DIR = "pics"
SPECIAL_DIR = "special"

os.makedirs(PICS_DIR, exist_ok=True)
os.makedirs(SPECIAL_DIR, exist_ok=True)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "users": {
                "admin": {"password": "kjk1szpk1", "role": "admin"},
                "sun": {"password": "1313_Uusus", "role": "user"}
            },
            "last_view": {},
            "bonus_requests": {},
            "bonus_given": {},
            "history": {},
            "streak": {},
            "last_streak_date": {},
            "message": "",
            "reactions": {},
            "views_log": {},
            "thanks": 0
        }
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for k in ("last_view", "bonus_requests", "bonus_given", "history",
              "streak", "last_streak_date", "reactions", "views_log"):
        data.setdefault(k, {})
    data.setdefault("message", "")
    data.setdefault("thanks", 0)
    return data


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        data = load_data()
        user = session.get("user")
        if not user or data["users"].get(user, {}).get("role") != "admin":
            return "Доступ только для админа", 403
        return f(*args, **kwargs)
    return wrapper


BASE = """
<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }}</title>
<style>
  body { font-family: -apple-system, system-ui, sans-serif; background:#111; color:#eee;
         display:flex; flex-direction:column; align-items:center; justify-content:center;
         min-height:100vh; margin:0; padding:20px; box-sizing:border-box; }
  .card { background:#1c1c1e; border-radius:20px; padding:24px; max-width:420px; width:100%;
          box-shadow:0 10px 30px rgba(0,0,0,.5); text-align:center; animation: cardIn 0.4s ease; }
  @keyframes cardIn { from { opacity:0; transform:translateY(10px); } to { opacity:1; transform:translateY(0); } }
  input, button { width:100%; padding:12px; margin:8px 0; border-radius:12px; border:none;
                  font-size:16px; box-sizing:border-box; }
  input { background:#2c2c2e; color:#fff; }
  button { background:#ff2d55; color:#fff; font-weight:600; cursor:pointer; transition:0.2s; }
  button:hover { background:#ff4d6d; }
  button.sec { background:#3a3a3c; }
  button.sec:hover { background:#48484a; }
  img { max-width:100%; border-radius:16px; margin:12px 0; animation: fadeIn 0.8s ease; }
  @keyframes fadeIn { from { opacity:0; transform:scale(0.95); } to { opacity:1; transform:scale(1); } }
  a { color:#ff2d55; text-decoration:none; }
  .muted { color:#8e8e93; font-size:14px; }
  .timer { font-size:18px; color:#ff2d55; font-weight:600; margin:10px 0; }
  textarea { width:100%; padding:12px; border-radius:12px; border:none; background:#2c2c2e; color:#fff;
             font-size:14px; box-sizing:border-box; min-height:80px; }
  .reactions { display:flex; gap:10px; justify-content:center; margin:10px 0; }
  .reactions form { flex:1; margin:0; }
  .reactions button { margin:0; font-size:20px; padding:10px 0; background:#2c2c2e; }
  .reactions button:hover { background:#3a3a3c; }
</style>
</head>
<body>
<div class="card">
  <h1>{{ title }}</h1>
  {{ content }}
</div>
<script>
setInterval(() => {
  const el = document.getElementById('timer');
  if (!el) return;
  let secs = parseInt(el.dataset.secs) - 1;
  if (secs < 0) { location.reload(); return; }
  el.dataset.secs = secs;
  const h = String(Math.floor(secs/3600)).padStart(2,'0');
  const m = String(Math.floor((secs%3600)/60)).padStart(2,'0');
  const s = String(secs%60).padStart(2,'0');
  el.textContent = 'до новой: ' + h + ':' + m + ':' + s;
}, 1000);
</script>
</body>
</html>
"""

CAPTIONS = [
    "эта картинка улыбается тебе",
    "я знал, что ты захочешь ещё",
    "ты самая милая",
    "скучаю по тебе",
    "это на память",
    "твоя улыбка — лучшее, что есть",
    "надеюсь, поднимет настроение",
    "ты сегодня красивая",
    "смотри, что нашёл для тебя",
    "пусть этот день будет тёплым"
]


def greeting():
    h = datetime.now().hour
    if h < 6:
        return "Доброй ночи"
    if h < 12:
        return "Доброе утро"
    if h < 18:
        return "Хорошего дня"
    return "Тёплого вечера"


def render(title, content):
    return BASE.replace("{{ title }}", title).replace("{{ content }}", content)


LOGIN_FORM = """
<form method="post">
  <input name="username" placeholder="Логин" required>
  <input name="password" type="password" placeholder="Пароль" required>
  <button type="submit">Войти</button>
</form>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = load_data()
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        if u in data["users"] and data["users"][u]["password"] == p:
            session["user"] = u
            return redirect(url_for("index"))
        return render("Вход", '<p class="muted">Неверный логин или пароль</p>' + LOGIN_FORM)
    return render("Вход", LOGIN_FORM)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


def get_pics():
    return [f for f in os.listdir(PICS_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp"))]


def get_special_for_today():
    today = date.today().isoformat()
    for f in os.listdir(SPECIAL_DIR):
        if f.startswith(today) and f.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
            return f
    return None


def update_streak(data, user, today):
    last = data["last_streak_date"].get(user)
    if last == today:
        return
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    if last == yesterday:
        data["streak"][user] = data["streak"].get(user, 0) + 1
    else:
        data["streak"][user] = 1
    data["last_streak_date"][user] = today


def pick_next_pic(data, user):
    special = get_special_for_today()
    if special and special not in data["history"].get(user, []):
        data["history"].setdefault(user, []).append(special)
        data["views_log"].setdefault(user, []).append({"file": special, "time": datetime.now().isoformat(), "special": True})
        save_data(data)
        return f"special/{special}"
    pics = get_pics()
    if not pics:
        return None
    seen = set(data["history"].get(user, []))
    unseen = [p for p in pics if p not in seen]
    if unseen:
        choice = random.choice(unseen)
    else:
        choice = random.choice(pics)
        data["history"][user] = []
    data["history"].setdefault(user, []).append(choice)
    data["views_log"].setdefault(user, []).append({"file": choice, "time": datetime.now().isoformat(), "special": False})
    save_data(data)
    return choice


def timer_html():
    now = datetime.now()
    tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    secs = int((tomorrow - now).total_seconds())
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f'<div class="timer" id="timer" data-secs="{secs}">до новой: {h:02d}:{m:02d}:{s:02d}</div>'


def message_html(data):
    msg = data.get("message", "").strip()
    if not msg:
        return ""
    return f'<p style="color:#ff9eb5; font-style:italic; margin:10px 0;">{msg}</p>'


def reactions_html(pic):
    return f"""
    <div class="reactions">
      <form method="post" action="/react"><input type="hidden" name="pic" value="{pic}"><input type="hidden" name="emoji" value="❤️"><button type="submit">❤️</button></form>
      <form method="post" action="/react"><input type="hidden" name="pic" value="{pic}"><input type="hidden" name="emoji" value="😍"><button type="submit">😍</button></form>
      <form method="post" action="/react"><input type="hidden" name="pic" value="{pic}"><input type="hidden" name="emoji" value="🥺"><button type="submit">🥺</button></form>
    </div>
    """


def thanks_html():
    return """
    <form method="post" action="/thanks">
      <button class="sec" type="submit">Спасибо ❤️</button>
    </form>
    """


@app.route("/")
@login_required
def index():
    data = load_data()
    user = session["user"]

    if data["users"][user]["role"] == "admin":
        return redirect(url_for("admin"))

    today = date.today().isoformat()
    already = data["last_view"].get(user) == today
    bonus_given = data["bonus_given"].get(user) == today
    reqs = data["bonus_requests"].get(user, 0) if already else 0
    streak = data["streak"].get(user, 0)

    if not already:
        content = f"""
        <p class="muted">{greeting()}! Сегодня тебя ждёт сюрприз 💌</p>
        {message_html(data)}
        <a href="/open"><button>Открыть конвертик</button></a>
        <p class="muted">дней подряд: {streak}</p>
        <p><a href="/logout">Выйти</a></p>
        """
        return render("Сюрприз", content)

    if already and not bonus_given:
        need = 3 - reqs
        if need > 0:
            content = f"""
            <p class="muted">Хочешь ещё одну? Нажми кнопку {need} раз(а) 💫</p>
            <form method="post" action="/beg">
              <button class="sec" type="submit">Хочу ещё ({reqs}/3)</button>
            </form>
            {timer_html()}
            <p><a href="/logout">Выйти</a></p>
            """
            return render("Ещё одну?", content)
        else:
            content = f"""
            <p class="muted">Держи бонусную 💖</p>
            <a href="/bonus"><button>Получить бонус</button></a>
            {timer_html()}
            <p><a href="/logout">Выйти</a></p>
            """
            return render("Бонус!", content)

    content = f"""
    <p class="muted">Возвращайся завтра, там будет новая картинка ✨</p>
    {timer_html()}
    <p><a href="/logout">Выйти</a></p>
    """
    return render("На сегодня всё 💕", content)


@app.route("/open")
@login_required
def open_pic():
    data = load_data()
    user = session["user"]
    today = date.today().isoformat()

    if data["last_view"].get(user) == today:
        return redirect(url_for("index"))

    update_streak(data, user, today)
    choice = pick_next_pic(data, user)
    if not choice:
        return render("Пусто", '<p class="muted">Админ ещё не закинул картинки.</p>')

    data["last_view"][user] = today
    save_data(data)

    caption = random.choice(CAPTIONS)
    content = f"""
    <img src="/img/{choice}">
    <p class="muted">{caption}</p>
    {message_html(data)}
    {reactions_html(choice)}
    {thanks_html()}
    <form method="post" action="/beg">
      <button class="sec" type="submit">Хочу ещё (0/3)</button>
    </form>
    {timer_html()}
    <p class="muted">дней подряд: {data["streak"].get(user, 0)}</p>
    <p><a href="/logout">Выйти</a></p>
    """
    return render("Твоя картинка дня 💖", content)


@app.route("/beg", methods=["POST"])
@login_required
def beg():
    data = load_data()
    user = session["user"]
    today = date.today().isoformat()

    if data["last_view"].get(user) != today:
        return redirect(url_for("index"))

    if data["bonus_given"].get(user) == today:
        return redirect(url_for("index"))

    reqs = data["bonus_requests"].get(user, 0) + 1
    data["bonus_requests"][user] = reqs
    save_data(data)

    if reqs >= 3:
        return redirect(url_for("bonus"))
    return redirect(url_for("index"))


@app.route("/bonus")
@login_required
def bonus():
    data = load_data()
    user = session["user"]
    today = date.today().isoformat()

    if data["bonus_given"].get(user) == today:
        return redirect(url_for("index"))

    choice = pick_next_pic(data, user)
    if not choice:
        return render("Пусто", '<p class="muted">Картинок больше нет.</p>')

    data["bonus_given"][user] = today
    save_data(data)

    caption = random.choice(CAPTIONS)
    content = f"""
    <img src="/img/{choice}">
    <p class="muted">{caption}</p>
    {message_html(data)}
    {reactions_html(choice)}
    {thanks_html()}
    {timer_html()}
    <p><a href="/logout">Выйти</a></p>
    """
    return render("Бонусная картинка 💝", content)


@app.route("/react", methods=["POST"])
@login_required
def react():
    data = load_data()
    pic = request.form.get("pic", "")
    emoji = request.form.get("emoji", "")
    if pic and emoji:
        data["reactions"].setdefault(pic, {})
        data["reactions"][pic][emoji] = data["reactions"][pic].get(emoji, 0) + 1
        save_data(data)
    return redirect(request.referrer or url_for("index"))


@app.route("/thanks", methods=["POST"])
@login_required
def thanks():
    data = load_data()
    data["thanks"] = data.get("thanks", 0) + 1
    save_data(data)
    return redirect(request.referrer or url_for("index"))


@app.route("/img/<path:filename>")
@login_required
def serve_img(filename):
    if filename.startswith("special/"):
        return send_from_directory(SPECIAL_DIR, filename.split("special/", 1)[1])
    return send_from_directory(PICS_DIR, filename)


@app.route("/admin", methods=["GET", "POST"])
@login_required
@admin_required
def admin():
    data = load_data()
    if request.method == "POST":
        if "message" in request.form:
            data["message"] = request.form.get("message", "").strip()
            save_data(data)
            return redirect(url_for("admin"))
        f = request.files.get("file")
        if f and f.filename:
            f.save(os.path.join(PICS_DIR, f.filename))
        return redirect(url_for("admin"))

    pics = get_pics()
    specials = [f for f in os.listdir(SPECIAL_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp"))]
    list_html = "".join(f"<div style='margin:4px 0'>{p}</div>" for p in pics) or "<p class='muted'>Пока пусто</p>"
    special_html = "".join(f"<div style='margin:4px 0'>{p}</div>" for p in specials) or "<p class='muted'>Нет особых</p>"

    girl = "girl"
    streak = data["streak"].get(girl, 0)
    last = data["last_view"].get(girl, "—")
    reqs = data["bonus_requests"].get(girl, 0)
    bonus = data["bonus_given"].get(girl, "—")
    history = data["history"].get(girl, [])
    history_html = ", ".join(history[-20:]) if history else "пока ничего"
    thanks_count = data.get("thanks", 0)

    reactions_html_admin = ""
    for pic, r in data["reactions"].items():
        parts = ", ".join(f"{e} ×{c}" for e, c in r.items())
        reactions_html_admin += f"<div style='margin:4px 0'>{pic}: {parts}</div>"
    if not reactions_html_admin:
        reactions_html_admin = "<p class='muted'>Пока нет реакций</p>"

    content = f"""
    <p class="muted"><b>Послание дня</b> (показывается ей под картинкой)</p>
    <form method="post">
      <textarea name="message" placeholder="Например: Ты сегодня особенно красивая...">{data.get('message', '')}</textarea>
      <button type="submit">Сохранить послание</button>
    </form>

    <p class="muted" style="margin-top:20px;"><b>Загрузить картинку</b></p>
    <form method="post" enctype="multipart/form-data">
      <input type="file" name="file" accept="image/*" required>
      <button type="submit">Загрузить</button>
    </form>

    <h3>Статистика ({girl})</h3>
    <p class="muted">Последний заход: {last}</p>
    <p class="muted">Дней подряд: {streak}</p>
    <p class="muted">Нажатий «Хочу ещё» сегодня: {reqs}/3</p>
    <p class="muted">Бонус сегодня: {bonus}</p>
    <p class="muted">Последние просмотры: {history_html}</p>
    <p class="muted">Спасибок: {thanks_count}</p>

    <h3>Реакции</h3>
    {reactions_html_admin}

    <h3>Картинки ({len(pics)})</h3>
    {list_html}
    <h3>Особые даты ({len(specials)})</h3>
    {special_html}
    <p><a href="/logout">Выйти</a></p>
    """
    return render("Админка", content)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))