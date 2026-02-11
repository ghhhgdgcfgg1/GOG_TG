"""
import os
import json
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from db import get_db, init_db
app = Flask(__name__) 
app.config['UPLOAD_FOLDER'] = 'photos'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
init_db()

@app.route("/visit")
def visit():
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "visit")
    return "OK"
@app.route("/catalog")
def catalog():
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "catalog")
    return render_template("catalog.html", perfumes=perfumes)
@app.route("/card/<int:card_id>")
def card(card_id):
    tg_id = request.args.get("tg_id")
    log_event(tg_id, "card", card_id)

    perfume = next(p for p in perfumes if p["id"] == card_id)
    return render_template("card.html", perfume=perfume)
@app.route("/admin")
def admin():
    db = get_db()
    c = db.cursor()

    c.execute(""
        SELECT event_type, COUNT(*) 
        FROM events
        GROUP BY event_type
    "")

    stats = {row[0]: row[1] for row in c.fetchall()}
    return render_template("admin.html", stats=stats)
@app.route("/api/telegram/auth", methods=["POST"])
def telegram_auth():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    tg_id = data.get("tg_id")
    username = data.get("username")

    if not tg_id:
        return jsonify({"error": "tg_id required"}), 400

    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT OR IGNORE INTO users (tg_user_id) VALUES (?)",
        (tg_id,)
    )

    db.commit()

    return jsonify({
        "status": "ok",
        "tg_id": tg_id,
        "username": username
    })
@app.route("/api/track", methods=["POST"])
def track_event():
    data = request.get_json(silent=True)

    telegram_id = data.get("telegram_id")
    event = data.get("event")
    value = data.get("value", "")

    if not telegram_id or not event:
        return jsonify({"error": "invalid data"}), 400

    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT INTO events (tg_user_id, event_type, object_id) VALUES (?, ?, ?)",
        (telegram_id, event, value)
    )
    db.commit()

    return jsonify({"status": "ok"})

@app.route("/api/stats")
def api_stats():
    db = get_db()
    c = db.cursor()



    return jsonify({row[0]: row[1] for row in c.fetchall()})
def log_event(tg_user_id, event_type, object_id=None):
    db = get_db()
    c = db.cursor()

    c.execute(
        "INSERT OR IGNORE INTO users (tg_user_id) VALUES (?)",
        (tg_user_id,)
    )

    c.execute(
        "INSERT INTO events (tg_user_id, event_type, object_id) VALUES (?, ?, ?)",
        (tg_user_id, event_type, object_id)
    )

    db.commit()
if __name__ == "__main__":
    app.run(debug=True)
"""
import os
import json
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from db import get_db, init_db

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'photos'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

init_db()

@app.route('/')
def index():
    return redirect(url_for('admin_dashboard'))

@app.route('/KJHkjsdFNVkjsdVNkjsdnvk')
def admin_dashboard():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    
    # Общая статистика
    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_orders = conn.execute("SELECT COUNT(*) FROM events WHERE event_type='order_click'").fetchone()[0]
    
    conn.close()
    return render_template('admin_list.html', products=products, stats={'users': total_users, 'orders': total_orders})

@app.route('/admin/add', methods=['GET', 'POST'])
def admin_add():
    if request.method == 'POST':
        name = request.form['name']
        brand = request.form['brand']
        category = request.form['category']
        description = request.form['description']
        volume = request.form['volume']
        
        # Обработка фото
        photo1 = request.files['photo']
        photo2 = request.files['photo2']
        filename1 = ""
        filename2 = ""
        
        if photo1:
            filename1 = secure_filename(photo1.filename)
            photo1.save(os.path.join(app.config['UPLOAD_FOLDER'], filename1))
        
        if photo2:
            filename2 = secure_filename(photo2.filename)
            photo2.save(os.path.join(app.config['UPLOAD_FOLDER'], filename2))

        # Простой JSON для notes (можно расширить форму)
        notes_json = json.dumps({}) 
        details_json = json.dumps({})

        conn = get_db()
        conn.execute("""
            INSERT INTO products (name, brand, category, description, volume, photo, photo2, notes_json, details_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, brand, category, description, volume, filename1, filename2, notes_json, details_json))
        conn.commit()
        conn.close()
        
        return redirect(url_for('admin_dashboard'))
    
    return render_template('admin_add.html')

@app.route('/admin/delete/<int:id>')
def admin_delete(id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

if __name__ == "__main__":
    app.run(debug=True, port=5000)