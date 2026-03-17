# Sonatrach IT Infrastructure Monitor
## سوناطراك — نظام مراقبة البنية التحتية

---

## 🚀 تشغيل سريع (Windows)

```
double-click: run.bat
```

ثم افتح المتصفح على: **http://localhost:8080**

---

## 📋 المتطلبات

- Python 3.8 أو أحدث
- Windows 10/11 أو Linux/Mac
- اتصال بالشبكة الداخلية

---

## ⚙️ الإعداد

### 1. تعديل عناوين IP — `targets.json`

افتح ملف `targets.json` وعدّل عناوين IP لتطابق شبكتك:

```json
{ "type": "ping", "name": "Nexus 7010", "host": "192.168.X.X" }
{ "type": "tcp",  "name": "SQL Server", "host": "192.168.X.X", "port": 1433 }
{ "type": "http", "name": "Intranet",   "url":  "http://intranet.local" }
```

### 2. تغيير كلمة المرور — `targets.json`

```json
"auth": {
  "enabled": true,
  "username": "admin",
  "password": "YOUR_PASSWORD"
}
```

### 3. تشغيل السيرفر

**Windows:**
```bat
run.bat
```

**Linux / Mac:**
```bash
pip install -r requirements.txt
python app.py
```

---

## 🌐 الوصول من الهاتف

1. شغّل `run.bat` على الكمبيوتر
2. افتح CMD واكتب `ipconfig`
3. ابحث عن **IPv4 Address** مثل `192.168.1.50`
4. افتح من الهاتف: `http://192.168.1.50:8080`

> الهاتف والكمبيوتر يجب أن يكونا على نفس الشبكة

---

## 📁 هيكل المشروع

```
sonatrach/
├── app.py              ← Backend Flask (لا تعدّل)
├── targets.json        ← قائمة الأجهزة (عدّل IP هنا)
├── requirements.txt    ← مكتبات Python
├── run.bat             ← تشغيل على Windows
├── templates/
│   └── index.html      ← الواجهة الكاملة
└── data/
    ├── history.csv     ← سجل الأعطال (تلقائي)
    └── state.json      ← الحالة الأخيرة (تلقائي)
```

---

## 🎛️ المميزات

| الميزة | الوصف |
|--------|-------|
| 📊 Dashboard | جميع الخدمات مع Latency وStatus |
| 📈 Latency Chart | رسم بياني للاستجابة مع الوقت |
| 🗺️ Network Map | خريطة تفاعلية للشبكة |
| 📋 History | سجل كامل لكل الأعطال والاسترداد |
| 🔔 Sound Alerts | تنبيه صوتي عند سقوط جهاز |
| 🌙 Dark / Light Mode | وضع ليلي ونهاري |
| 📱 Mobile Friendly | يعمل على الهاتف والتابلت |
| 🔄 Auto-Refresh | تحديث تلقائي كل 30 ثانية |

---

## 🔐 بيانات الدخول الافتراضية

```
Username: admin
Password: Sonatrach@2024
```

---

## ❓ مشاكل شائعة

| المشكلة | الحل |
|---------|------|
| جميع الأجهزة DOWN | تأكد أن الكمبيوتر على نفس شبكة الأجهزة |
| Ping يعمل لكن TCP لا | الـ Firewall يحجب المنافذ، افتحها |
| لا يفتح من الهاتف | تأكد أن الهاتف على نفس الـ WiFi |
| خطأ عند التشغيل | تأكد أن Python مثبّت ويعمل |
