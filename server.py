import os
from flask import Flask, request, jsonify
from pathlib import Path
import requests
import time

app = Flask(__name__)
# 🔐 Настройки администратора
app.secret_key = "14882281488"  # Нужен для работы сессий
ADMIN_PASSWORD = "Maloypedik21$"  # ← ЗАМЕНИ на свой сложный пароль!

# 🔑 ВСТАВЬ СЮДА СВОИ ДАННЫЕ (в кавычках!)
VK_TOKEN = "vk1.a.1fCHGCA9DK1YYUUCYY_NlWcvwjcCGhUbS7xbMEy-_S08PlJm4gDAf_i3c9eHW0hRN3pitRUJjDauvh3TtDzpBqJs_oqzjvaKMxBl0VBled_wXDktrco4yGuVrWVO8vYQB-WPaRAe78VgYkgq65B4h9sB0_5vyrgUvC4NuKxJLtPTReAEglWULVG3Hgq54EOeVXt8_3QqU5NNwBqg4mzLzg"
VK_USER_ID = "77222556"  # Только цифры, без "id"

# 1️⃣ Главная страница
@app.route("/")
def home():
    html_file = Path("index.html")
    if html_file.exists():
        return html_file.read_text(encoding="utf-8")
    return "❌ Файл index.html не найден!"

# 2️⃣ Обработка формы и отправка в VK
@app.route("/submit", methods=["POST"])
def submit_form():
    name = request.form.get("name", "Не указано")
    phone = request.form.get("phone", "Не указано")
    plate = request.form.get("plate", "Не указано")
    condition = request.form.get("condition", "Не указано")
    car = request.form.get("car_model", "Не указано")
    year = request.form.get("year", "Не указано")
    city = request.form.get("city", "Не указано")
# 🔐 Страница входа для администратора
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password")
        if password == ADMIN_PASSWORD:
            from flask import session
            session["admin_logged_in"] = True
            return jsonify({"status": "success"}), 200
        else:
            return jsonify({"status": "error", "message": "Неверный пароль"}), 401
    # Возвращаем простую HTML-страницу входа
    return '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Вход администратора</title>
<style>
body{font-family:Arial,sans-serif;background:#1e1e1e;color:#f0f0f0;display:flex;align-items:center;justify-content:center;height:100vh;margin:0}
.login-box{background:#2d2d2d;padding:30px;border-radius:12px;box-shadow:0 4px 20px rgba(0,0,0,0.4);width:100%;max-width:350px;text-align:center}
input{width:100%;padding:12px;margin:10px 0;border:1px solid #555;border-radius:8px;background:#3a3a3a;color:#fff;font-size:14px}
button{background:#ff6b6b;color:white;padding:12px;border:none;border-radius:8px;cursor:pointer;width:100%;font-size:16px;font-weight:600;margin-top:10px}
button:hover{background:#ff8e8e}.error{color:#ff6b6b;margin-top:10px}.back{display:inline-block;margin-top:15px;color:#ff6b6b;text-decoration:none}
</style></head><body>
<div class="login-box">
    <h2>🔐 Вход для администратора</h2>
    <form id="loginForm">
        <input type="password" name="password" placeholder="Введите пароль" required>
        <button type="submit">Войти</button>
    </form>
    <div id="error" class="error"></div>
    <a href="/" class="back">← На сайт</a>
</div>
<script>
document.getElementById("loginForm").addEventListener("submit",async e=>{
    e.preventDefault();
    const pwd=e.target.password.value;
    const res=await fetch("/admin",{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:"password="+encodeURIComponent(pwd)});
    const data=await res.json();
    if(data.status==="success"){window.location.href="/admin/dashboard"}
    else{document.getElementById("error").textContent=data.message}
});
</script></body></html>'''

# 📊 Панель администратора: просмотр заявок
@app.route("/admin/dashboard")
def admin_dashboard():
    from flask import session
    # Проверка: если не вошёл — редирект на вход
    if not session.get("admin_logged_in"):
        return '<script>window.location.href="/admin"</script>'
    
    # Читаем заявки из файла
    import json, os
    leads = []
    if os.path.exists("leads.json"):
        with open("leads.json", "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    leads.append(json.loads(line))
        leads.reverse()  # Новые заявки сверху
    
    # Формируем красивую таблицу
    rows = ""
    for lead in leads:
        rows += f"""<tr>
            <td>{lead.get('time','')}</td>
            <td>{lead.get('name','')}</td>
            <td><a href="tel:{lead.get('phone','')}">{lead.get('phone','')}</a></td>
            <td>{lead.get('plate','')}</td>
            <td>{lead.get('condition','')}</td>
            <td>{lead.get('car_model','')}</td>
            <td>{lead.get('year','')}</td>
            <td>{lead.get('city','')}</td>
        </tr>"""
    
    if not rows:
        rows = "<tr><td colspan='8' style='text-align:center;padding:20px'>📭 Пока нет заявок</td></tr>"
    
    return f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Панель администратора</title>
<style>
body{{font-family:Arial,sans-serif;background:#1e1e1e;color:#f0f0f0;margin:0;padding:20px}}
.header{{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;padding-bottom:15px;border-bottom:2px dashed #555}}
.header h1{{color:#ff6b6b;margin:0}}.logout{{background:#555;color:#fff;padding:8px 16px;border:none;border-radius:6px;cursor:pointer;text-decoration:none}}
.logout:hover{{background:#666}}table{{width:100%;border-collapse:collapse;background:#2d2d2d;border-radius:10px;overflow:hidden}}
th{{background:#3a3a3a;padding:12px;text-align:left;color:#ff6b6b}}td{{padding:10px;border-bottom:1px solid #444}}
tr:hover{{background:#333}}a{{color:#ff6b6b;text-decoration:none}}a:hover{{text-decoration:underline}}
@media(max-width:768px){{table{{font-size:12px}}th,td{{padding:8px}}}}
</style></head><body>
<div class="header">
    <h1>📊 Заявки на выкуп</h1>
    <a href="/admin/logout" class="logout">🚪 Выйти</a>
</div>
<div style="overflow-x:auto">
<table>
    <thead><tr>
        <th>⏰ Время</th><th>👤 Имя</th><th>📞 Телефон</th><th>🔢 Номер</th>
        <th>🔧 Состояние</th><th>🚘 Авто</th><th>📅 Год</th><th>🌍 Город</th>
    </tr></thead>
    <tbody>{rows}</tbody>
</table>
</div>
<p style="text-align:center;color:#888;margin-top:20px">💾 Данные из файла leads.json</p>
</body></html>'''

# 🚪 Выход из аккаунта
@app.route("/admin/logout")
def admin_logout():
    from flask import session
    session.clear()
    return '<script>window.location.href="/"</script>'
    message = f"""🚗 Новая заявка на выкуп!
👤 Имя: {name}
📞 Телефон: {phone}
🔢 Гос номер: {plate}
🔧 Состояние: {condition}
🚘 Авто: {car}
📅 Год: {year}
🌍 Город: {city}"""

    url = "https://api.vk.com/method/messages.send"
    payload = {
        "v": "5.199",
        "access_token": VK_TOKEN,
        "user_id": VK_USER_ID,
        "message": message,
        "random_id": int(time.time())
    }
    
    try:
        response = requests.post(url, data=payload, timeout=10)
        data = response.json()
        
        if "response" in data and data["response"] > 0:
            print("✅ VK: сообщение отправлено!")
            
            # 💾 Сохраняем заявку в файл
            import json
            from datetime import datetime
            
            lead = {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "name": name,
                "phone": phone,
                "plate": plate,
                "condition": condition,
                "car_model": car,
                "year": year,
                "city": city
            }
            
            # Открываем файл и добавляем новую заявку в конец
            with open("leads.json", "a", encoding="utf-8") as f:
                f.write(json.dumps(lead, ensure_ascii=False) + "\n")
            
            print(f"💾 Заявка сохранена в leads.json")
            
            return jsonify({"status": "success"}), 200
        else:
            print(f"❌ VK ошибка: {data.get('error', 'Неизвестная ошибка')}")
            return jsonify({"status": "error", "message": str(data.get('error'))}), 500
    except Exception as e:
        print(f"🔥 ОШИБКА СЕТИ: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# 3️⃣ Запуск сервера (для интернета)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 Сервер запущен! Порт: {port}")
    app.run(host="0.0.0.0", port=port, debug=False)
    print("🚀 Сервер запущен! Открой: http://127.0.0.1:5000")
    app.run(debug=True)