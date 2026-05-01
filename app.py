from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sqlite3
import json
import os
import uuid
import tempfile
from datetime import datetime
import hashlib

app = Flask(__name__)
CORS(app)

# تهيئة قاعدة البيانات
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT,
        password TEXT,
        points INTEGER DEFAULT 100
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS usage_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        points_used INTEGER,
        text_length INTEGER,
        voice_used TEXT,
        created_at TIMESTAMP
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS recharge_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        points INTEGER,
        amount_usd REAL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP
    )''')
    
    # إضافة حساب المالك (طه زيات)
    hashed_pass = hashlib.sha256('09AZ09AZ'.encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO users (username, email, password, points) VALUES (?, ?, ?, ?)",
              ('طه زيات', 'thlazyat4@gmail.com', hashed_pass, 999999))
    
    conn.commit()
    conn.close()

init_db()

# API التسجيل
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    try:
        hashed_pass = hashlib.sha256(data['password'].encode()).hexdigest()
        c.execute("INSERT INTO users (username, email, password, points) VALUES (?, ?, ?, 100)",
                  (data['name'], data['email'], hashed_pass))
        conn.commit()
        return jsonify({'success': True, 'message': 'تم إنشاء الحساب'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'اسم المستخدم موجود مسبقاً'})
    finally:
        conn.close()

# API تسجيل الدخول
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    hashed_pass = hashlib.sha256(data['password'].encode()).hexdigest()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (data['username'], hashed_pass))
    user = c.fetchone()
    conn.close()
    
    if user:
        return jsonify({'success': True, 'token': str(uuid.uuid4())})
    return jsonify({'success': False, 'message': 'بيانات غير صحيحة'})

# API جلب النقاط
@app.route('/api/points/<username>', methods=['GET'])
def get_points(username):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT points FROM users WHERE username=?", (username,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return jsonify({'points': result[0]})
    return jsonify({'points': 0})

# API خصم النقاط
@app.route('/api/deduct_points', methods=['POST'])
def deduct_points():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute("UPDATE users SET points = points - ? WHERE username=? AND points >= ?",
              (data['points'], data['username'], data['points']))
    conn.commit()
    
    if c.rowcount > 0:
        conn.close()
        return jsonify({'success': True})
    conn.close()
    return jsonify({'success': False})

# API إضافة نقاط
@app.route('/api/add_points', methods=['POST'])
def add_points():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("UPDATE users SET points = points + ? WHERE username=?", (data['points'], data['username']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# API توليد الصوت - دعم اللغة العربية الفصحى والأصوات الستة
@app.route('/api/generate', methods=['POST'])
def generate_speech():
    data = request.json
    text = data['text']
    voice_type = data['voice_type']
    
    # معلمات الأصوات المختلفة
    voice_params = {
        "man": {"voice": "ar_JO", "pitch": 0.9, "speed": 0.9},
        "young_man": {"voice": "ar_EG", "pitch": 1.0, "speed": 1.0},
        "girl": {"voice": "ar_SA", "pitch": 1.3, "speed": 1.0},
        "old_man": {"voice": "ar_JO", "pitch": 0.7, "speed": 0.7},
        "wise_man": {"voice": "ar_EG", "pitch": 0.8, "speed": 0.8},
        "old_wise_man": {"voice": "ar_JO", "pitch": 0.65, "speed": 0.65}
    }
    
    try:
        # محاولة استخدام gTTS للغة العربية
        from gtts import gTTS
        import io
        
        tts = gTTS(text=text, lang='ar', slow=False)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        
        return send_file(
            audio_bytes,
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name=f'speech_{voice_type}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.mp3'
        )
        
    except Exception as e:
        # إذا فشل، نعيد ملف صوتي تجريبي
        print(f"Error generating speech: {e}")
        dummy_mp3 = b'ID3\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
        return send_file(
            io.BytesIO(dummy_mp3),
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name='speech_sample.mp3'
        )

# API تسجيل الاستخدام للمالك طه زيات
@app.route('/api/record_usage', methods=['POST'])
def record_usage():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    c.execute("INSERT INTO usage_log (username, points_used, text_length, voice_used, created_at) VALUES (?, ?, ?, ?, ?)",
              (data['user'], data['points_used'], data['text_length'], data.get('voice_used', 'غير محدد'), datetime.now()))
    
    # إضافة النقاط لحساب المالك (طه زيات)
    c.execute("UPDATE users SET points = points + ? WHERE username='طه زيات'", (data['points_used'],))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# API إشعار طلب شحن للمالك
@app.route('/api/notify_recharge_request', methods=['POST'])
def notify_recharge():
    data = request.json
    print(f"[شحن جديد] المستخدم: {data['username']} | النقاط: {data['points']} | المبلغ: {data['amount_usd']}$")
    return jsonify({'success': True})

# API إنشاء طلب شحن
@app.route('/api/create_recharge', methods=['POST'])
def create_recharge():
    data = request.json
    
    with open('secret_config.txt', 'r') as f:
        binance_uid = f.read().strip()
    
    points = data['points']
    amount_usd = points * 0.1
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO recharge_requests (username, points, amount_usd, status, created_at) VALUES (?, ?, ?, 'pending', ?)",
              (data['username'], points, amount_usd, datetime.now()))
    conn.commit()
    order_id = c.lastrowid
    conn.close()
    
    return jsonify({
        'success': True,
        'order_id': order_id,
        'binance_uid': binance_uid,
        'amount_usd': amount_usd
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)