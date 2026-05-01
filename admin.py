from flask import Flask, jsonify, render_template_string
import sqlite3
from datetime import datetime, timedelta

app_admin = Flask(__name__)

def get_admin_stats():
    """إحصائيات لوحة تحكم المالك طه زيات"""
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # إجمالي النقاط المستخدمة
    c.execute("SELECT SUM(points_used) FROM usage_log")
    total_points_used = c.fetchone()[0] or 0
    
    # إجمالي الإيرادات (1 نقطة = 0.1 دولار)
    total_revenue = total_points_used * 0.1
    
    # عدد المستخدمين
    c.execute("SELECT COUNT(*) FROM users WHERE username != 'طه زيات'")
    total_users = c.fetchone()[0]
    
    # عدد طلبات الشحن المعلقة
    c.execute("SELECT COUNT(*) FROM recharge_requests WHERE status='pending'")
    pending_recharges = c.fetchone()[0]
    
    # إحصائيات حسب نوع الصوت
    c.execute("SELECT voice_used, COUNT(*) FROM usage_log GROUP BY voice_used")
    voice_stats = c.fetchall()
    
    # آخر 10 عمليات استخدام
    c.execute("SELECT username, points_used, voice_used, created_at FROM usage_log ORDER BY created_at DESC LIMIT 10")
    recent_usage = c.fetchall()
    
    # رصيد المالك
    c.execute("SELECT points FROM users WHERE username='طه زيات'")
    owner_points = c.fetchone()[0]
    
    conn.close()
    
    return {
        "total_points_used": total_points_used,
        "total_revenue": round(total_revenue, 2),
        "total_users": total_users,
        "pending_recharges": pending_recharges,
        "recent_usage": recent_usage,
        "owner_points": owner_points,
        "owner_name": "طه زيات",
        "owner_email": "thlazyat4@gmail.com",
        "voice_stats": voice_stats
    }

# صفحة لوحة تحكم المالك
ADMIN_HTML = '''
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <title>لوحة تحكم المالك - TTX MT Pro | طه زيات</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Cairo', 'Tahoma', sans-serif; background: #0a1f14; color: #fff; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: linear-gradient(135deg, #1e5434, #0a1f14); padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center; }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .stat-card { background: #1a3022; padding: 20px; border-radius: 15px; border-right: 4px solid #ffd700; text-align: center; }
        .stat-value { font-size: 36px; font-weight: bold; color: #ffd700; }
        .stat-label { font-size: 14px; opacity: 0.8; margin-top: 5px; }
        .section-title { margin: 30px 0 15px; font-size: 20px; border-bottom: 2px solid #2c7a47; padding-bottom: 5px; display: inline-block; }
        .recent-table { width: 100%; border-collapse: collapse; background: #1a3022; border-radius: 15px; overflow: hidden; }
        .recent-table th, .recent-table td { padding: 12px; text-align: center; border-bottom: 1px solid #2c7a47; }
        .recent-table th { background: #2c7a47; }
        .voice-badge { display: inline-block; padding: 3px 10px; border-radius: 15px; font-size: 12px; }
        .voice-man { background: #4a90e2; }
        .voice-young { background: #50c878; }
        .voice-girl { background: #ff6b9d; }
        .voice-old { background: #8b7355; }
        .voice-wise { background: #9b59b6; }
        .footer { text-align: center; margin-top: 40px; padding-top: 20px; border-top: 1px solid #2c7a47; color: #888; font-size: 12px; }
    </style>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>👑 TTX MT Pro - لوحة تحكم المالك</h1>
            <p>{{ stats.owner_name }} | {{ stats.owner_email }}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">${{ stats.total_revenue }}</div>
                <div class="stat-label">💰 إجمالي الإيرادات</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stats.total_points_used }}</div>
                <div class="stat-label">⭐ النقاط المستخدمة</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stats.total_users }}</div>
                <div class="stat-label">👥 عدد المستخدمين</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stats.pending_recharges }}</div>
                <div class="stat-label">⏳ طلبات شحن معلقة</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{{ stats.owner_points }}</div>
                <div class="stat-label">🎁 رصيدك من النقاط</div>
            </div>
        </div>
        
        <h3 class="section-title">📋 آخر 10 عمليات استخدام</h3>
        <table class="recent-table">
            <thead>
                <tr><th>المستخدم</th><th>النقاط</th><th>الصوت</th><th>التاريخ</th></tr>
            </thead>
            <tbody>
                {% for usage in stats.recent_usage %}
                <tr>
                    <td>{{ usage[0] }}</td>
                    <td>{{ usage[1] }}</td>
                    <td>{{ usage[2] }}</td>
                    <td>{{ usage[3] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        
        <div class="footer">
            🔒 معلومات الحساب البنكي محفوظة بشكل آمن | رقم Binance: [مخفي]
            <br>
            جميع الحقوق محفوظة © TTX MT Pro - تحويل النص العربي الفصيح إلى صوت
        </div>
    </div>
</body>
</html>
'''

@app_admin.route('/admin')
def admin_dashboard():
    stats = get_admin_stats()
    return render_template_string(ADMIN_HTML, stats=stats)

@app_admin.route('/api/admin/stats')
def admin_stats_api():
    return jsonify(get_admin_stats())

if __name__ == '__main__':
    app_admin.run(debug=True, port=5001)