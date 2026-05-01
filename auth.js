// نظام تسجيل الدخول والتسجيل - TTX MT Pro

async function register(event) {
    if(event) event.preventDefault();
    
    const name = document.getElementById('regName')?.value;
    const email = document.getElementById('regEmail')?.value;
    const password = document.getElementById('regPassword')?.value;
    
    if(!name || !email || !password) {
        alert('يرجى ملء جميع الحقول');
        return false;
    }
    
    const response = await fetch('/api/register', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name, email, password})
    });
    
    const data = await response.json();
    
    if(data.success) {
        alert('تم إنشاء الحساب بنجاح! يمكنك تسجيل الدخول الآن');
        window.location.href = 'login.html';
    } else {
        alert('فشل إنشاء الحساب: ' + data.message);
    }
    return false;
}

async function login(event) {
    if(event) event.preventDefault();
    
    const username = document.getElementById('loginUsername')?.value;
    const password = document.getElementById('loginPassword')?.value;
    
    if(!username || !password) {
        alert('يرجى إدخال اسم المستخدم وكلمة المرور');
        return false;
    }
    
    const response = await fetch('/api/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    });
    
    const data = await response.json();
    
    if(data.success) {
        localStorage.setItem('currentUser', JSON.stringify({
            username: username,
            token: data.token
        }));
        window.location.href = 'index.html';
    } else {
        alert('فشل تسجيل الدخول: اسم المستخدم أو كلمة المرور غير صحيحة');
    }
    return false;
}

function logout() {
    localStorage.removeItem('currentUser');
    window.location.href = 'login.html';
}

function getCurrentUser() {
    const user = localStorage.getItem('currentUser');
    return user ? JSON.parse(user) : null;
}

function checkAuth() {
    const user = getCurrentUser();
    if(!user && !window.location.pathname.includes('login') && !window.location.pathname.includes('register')) {
        window.location.href = 'login.html';
    }
    return user;
}

// ربط الأحداث عند تحميل الصفحات
if(document.getElementById('registerForm')) {
    document.getElementById('registerForm').addEventListener('submit', register);
}
if(document.getElementById('loginForm')) {
    document.getElementById('loginForm').addEventListener('submit', login);
}
if(document.getElementById('logoutBtn')) {
    document.getElementById('logoutBtn').addEventListener('click', logout);
}