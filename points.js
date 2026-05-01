// نظام النقاط والشحن - TTX MT Pro

let currentPoints = 0;

async function loadUserPoints() {
    const user = getCurrentUser();
    if(!user) return 0;
    
    try {
        const response = await fetch(`/api/points/${user.username}`);
        const data = await response.json();
        currentPoints = data.points;
        
        const pointsDisplay = document.getElementById('pointsDisplay');
        if(pointsDisplay) pointsDisplay.innerText = currentPoints;
        
        return currentPoints;
    } catch(e) {
        console.error('خطأ في جلب النقاط', e);
        return 0;
    }
}

async function deductPoints(amount) {
    const user = getCurrentUser();
    if(!user) return false;
    
    if(currentPoints < amount) {
        alert(`⚠️ نقاطك غير كافية! لديك ${currentPoints} نقطة وتحتاج ${amount} نقطة\nكل 5000 كلمة = 1 نقطة`);
        return false;
    }
    
    const response = await fetch('/api/deduct_points', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username: user.username, points: amount})
    });
    
    const data = await response.json();
    
    if(data.success) {
        currentPoints -= amount;
        if(document.getElementById('pointsDisplay')) {
            document.getElementById('pointsDisplay').innerText = currentPoints;
        }
        return true;
    }
    
    alert('حدث خطأ أثناء خصم النقاط');
    return false;
}

async function rechargePoints() {
    const amount = document.getElementById('pointsAmount')?.value;
    if(!amount || amount < 10) {
        alert('الحد الأدنى للشحن هو 10 نقاط (1 دولار)');
        return;
    }
    
    const user = getCurrentUser();
    if(!user) {
        alert('يرجى تسجيل الدخول أولاً');
        return;
    }
    
    const response = await fetch('/api/create_recharge', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            username: user.username,
            points: parseInt(amount)
        })
    });
    
    const data = await response.json();
    
    if(data.success) {
        alert(`✅ تم إنشاء طلب شحن بقيمة ${amount * 0.1} دولار\nرقم الطلب: ${data.order_id}\nيرجى تحويل المبلغ إلى حساب Binance الرقم: ${data.binance_uid}\nسيتم إضافة الرصيد خلال 24 ساعة`);
        // تسجيل الإشعار لصاحب المنصة طه زيات
        await fetch('/api/notify_recharge_request', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                username: user.username,
                points: amount,
                amount_usd: amount * 0.1
            })
        });
    } else {
        alert('فشل إنشاء طلب الشحن');
    }
}

// ربط أزرار الشحن
if(document.getElementById('rechargeBtn')) {
    document.getElementById('rechargeBtn').addEventListener('click', rechargePoints);
}