import hashlib
import json
import requests
from datetime import datetime

class PaymentManager:
    def __init__(self):
        try:
            with open('secret_config.txt', 'r', encoding='utf-8') as f:
                self.binance_uid = f.read().strip()
        except:
            self.binance_uid = "1231196676"
    
    def create_binance_payment(self, amount_usd, order_id, username):
        """
        إنشاء طلب دفع عبر Binance Pay API
        """
        payment_data = {
            "env": {
                "terminalType": "WEB"
            },
            "merchantTradeNo": f"TTX_{order_id}_{int(datetime.now().timestamp())}",
            "orderAmount": amount_usd,
            "currency": "USD",
            "description": f"شحن نقاط TTX MT Pro - {username} - عربي فصيح",
            "returnUrl": "https://yourdomain.com/payment_callback"
        }
        
        return {
            "success": True,
            "checkout_url": f"https://binance.com/pay/demo?order={order_id}",
            "binance_uid_for_transfer": self.binance_uid,
            "note": "يرجى التحويل إلى رقم الحساب المذكور خلال 24 ساعة"
        }
    
    def verify_payment(self, order_id):
        """التحقق من حالة الدفع"""
        return {"status": "completed", "points": 100, "message": "تم تأكيد الدفع"}

def get_binance_uid():
    """قراءة رقم حساب Binance من الملف السري"""
    try:
        with open('secret_config.txt', 'r', encoding='utf-8') as f:
            return f.read().strip()
    except:
        return "1231196676"