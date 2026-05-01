// المنطق الرئيسي لتحويل النص إلى صوت - اللغة العربية الفصحى فقط

// تعريف الأصوات المتاحة باللغة العربية الفصحى
const voiceNames = {
    man: { name: 'رجل', emoji: '🧔', pitch: 0.9, rate: 170 },
    young_man: { name: 'شاب', emoji: '🧑', pitch: 1.0, rate: 180 },
    girl: { name: 'فتاة', emoji: '👧', pitch: 1.2, rate: 190 },
    old_man: { name: 'رجل عجوز', emoji: '👴', pitch: 0.7, rate: 140 },
    wise_man: { name: 'رجل حكيم', emoji: '🧙', pitch: 0.8, rate: 150 },
    old_wise_man: { name: 'رجل عجوز حكيم', emoji: '🧓', pitch: 0.65, rate: 130 }
};

// التحقق من أن النص عربي فصيح
function isArabicText(text) {
    const arabicPattern = /[\u0600-\u06FF\u0750-\u077F\u0870-\u089F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
    const trimmed = text.trim();
    if(trimmed.length === 0) return false;
    const arabicChars = trimmed.match(/[\u0600-\u06FF]/g);
    return arabicChars && (arabicChars.length / trimmed.length) > 0.5;
}

function calculateCost() {
    const text = document.getElementById('textToSpeak').value;
    
    if(!isArabicText(text) && text.trim().length > 0) {
        document.getElementById('textToSpeak').style.borderColor = '#ff4757';
        document.getElementById('wordCount').innerText = '⚠️ أدخل نصاً عربياً فصيحاً';
        return {words: 0, cost: 0, duration: 0};
    }
    
    document.getElementById('textToSpeak').style.borderColor = '#ddd';
    
    const words = text.trim().split(/\s+/).filter(w => w.length > 0).length;
    const cost = Math.max(1, Math.ceil(words / 5000));
    const duration = (words * 0.35).toFixed(1);
    
    document.getElementById('wordCount').innerHTML = words;
    document.getElementById('cost').innerText = cost;
    document.getElementById('duration').innerText = duration;
    
    return {words, cost, duration};
}

async function generateSpeech() {
    const text = document.getElementById('textToSpeak').value;
    
    if(!text.trim()) {
        alert('يرجى إدخال النص المراد تحويله');
        return;
    }
    
    if(!isArabicText(text)) {
        alert('⚠️ يرجى إدخال النص باللغة العربية الفصحى فقط');
        return;
    }
    
    const {cost} = calculateCost();
    
    const canProceed = await deductPoints(cost);
    if(!canProceed) return;
    
    const voiceValue = document.getElementById('voiceSelect').value;
    const voiceInfo = voiceNames[voiceValue];
    
    document.getElementById('loading').style.display = 'block';
    document.getElementById('generateBtn').disabled = true;
    document.getElementById('audioResult').style.display = 'none';
    
    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                text: text,
                voice_type: voiceValue,
                voice_name: voiceInfo.name
            })
        });
        
        if(!response.ok) throw new Error('فشل التوليد');
        
        const blob = await response.blob();
        const audioUrl = URL.createObjectURL(blob);
        
        const audioPlayer = document.getElementById('audioPlayer');
        audioPlayer.src = audioUrl;
        
        const downloadLink = document.getElementById('downloadLink');
        downloadLink.href = audioUrl;
        downloadLink.download = `speech_${voiceInfo.name}_${Date.now()}.mp3`;
        
        document.getElementById('audioResult').style.display = 'block';
        
        // تسجيل الاستخدام لصاحب المنصة (طه زيات)
        await fetch('/api/record_usage', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                user: getCurrentUser()?.username,
                points_used: cost,
                text_length: text.length,
                voice_used: voiceInfo.name
            })
        });
        
    } catch(e) {
        alert('حدث خطأ أثناء توليد الصوت: ' + e.message);
        await addPoints(cost);
    } finally {
        document.getElementById('loading').style.display = 'none';
        document.getElementById('generateBtn').disabled = false;
    }
}

async function addPoints(amount) {
    const user = getCurrentUser();
    if(!user) return;
    
    await fetch('/api/add_points', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username: user.username, points: amount})
    });
    
    await loadUserPoints();
}

function displayUsername() {
    const user = getCurrentUser();
    const usernameSpan = document.getElementById('username');
    if(usernameSpan && user) {
        usernameSpan.innerText = user.username;
    }
}

// تهيئة الصفحة
document.addEventListener('DOMContentLoaded', async () => {
    checkAuth();
    displayUsername();
    await loadUserPoints();
    
    if(document.getElementById('voiceSelect')) {
        document.getElementById('textToSpeak').addEventListener('input', calculateCost);
        document.getElementById('generateBtn').addEventListener('click', generateSpeech);
        calculateCost();
    }
});