# دليل النشر والتشغيل على سيرفر دائم 🚀
# Deployment Guide

هذا الدليل يشرح كيفية نشر البوت على سيرفر دائم التشغيل.

---

## الخيار 1: Render (الأسهل والأفضل للبدء) ⭐

### الخطوات:

1. **إنشاء حساب على Render**
   - اذهب إلى https://render.com
   - سجل حساباً جديداً (يمكنك استخدام GitHub)

2. **إنشاء Web Service جديد**
   - من Dashboard، اختر "New +"
   - اختر "Web Service"

3. **ربط المشروع**
   - إذا كان المشروع على GitHub:
     - اختر "GitHub" وأعطِ الصلاحيات
     - اختر repository المشروع
   - أو اختر "Public Git repository" وأدخل الرابط

4. **إعدادات الخدمة**
   - **Name:** `smart-driver-bot`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`

5. **إضافة متغيرات البيئة**
   - اذهب إلى "Environment"
   - أضف المتغيرات:
     ```
     TELEGRAM_BOT_TOKEN=your_token_here
     GEMINI_API_KEY=your_api_key_here
     DATABASE_URL=sqlite:///./smart_driver.db
     ```

6. **النشر**
   - اضغط "Create Web Service"
   - سينتظر قليلاً ثم سيبدأ البوت

7. **التحقق**
   - اذهب إلى "Logs" لرؤية السجلات
   - يجب أن ترى: "✅ البوت يعمل بنجاح!"

---

## الخيار 2: Oracle Cloud (مجاني 24/7 بدون حد) 💰

### المتطلبات:
- حساب Oracle Cloud (مجاني)
- اتصال SSH

### الخطوات:

1. **إنشاء Compute Instance**
   - اذهب إلى https://www.oracle.com/cloud/free/
   - سجل حساباً جديداً
   - اذهب إلى Compute > Instances
   - اختر "Create Instance"
   - اختر:
     - Image: Ubuntu 22.04
     - Shape: Ampere (مجاني)
     - اترك الإعدادات الأخرى كما هي

2. **الاتصال بالخادم**
   ```bash
   ssh -i your_key.key ubuntu@your_instance_ip
   ```

3. **تثبيت Python والمكتبات**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip git
   ```

4. **تحميل المشروع**
   ```bash
   git clone your_repo_url smart_driver_bot
   cd smart_driver_bot
   pip install -r requirements.txt
   ```

5. **إعداد متغيرات البيئة**
   ```bash
   nano .env
   ```
   أضف:
   ```
   TELEGRAM_BOT_TOKEN=your_token
   GEMINI_API_KEY=your_api_key
   ```

6. **تشغيل البوت في الخلفية**
   ```bash
   nohup python main.py > bot.log 2>&1 &
   ```

7. **التحقق**
   ```bash
   tail -f bot.log
   ```

---

## الخيار 3: Railway (سهل جداً) 🚂

### الخطوات:

1. **إنشاء حساب**
   - اذهب إلى https://railway.app
   - سجل باستخدام GitHub

2. **إنشاء Project جديد**
   - اختر "New Project"
   - اختر "Deploy from GitHub repo"

3. **ربط المشروع**
   - اختر repository المشروع
   - اختر Branch (عادة `main`)

4. **إضافة متغيرات البيئة**
   - اذهب إلى "Variables"
   - أضف:
     ```
     TELEGRAM_BOT_TOKEN=your_token
     GEMINI_API_KEY=your_api_key
     ```

5. **النشر**
   - سيبدأ النشر تلقائياً
   - تحقق من الـ Logs

---

## الخيار 4: Heroku (مجاني مع قيود) 

**ملاحظة:** Heroku ألغت الطبقة المجانية في نوفمبر 2022، لكن يمكن استخدام خيارات أخرى.

---

## إدارة البوت على السيرفر 🛠️

### عرض السجلات
```bash
tail -f bot.log
```

### إيقاف البوت
```bash
pkill -f "python main.py"
```

### إعادة تشغيل البوت
```bash
nohup python main.py > bot.log 2>&1 &
```

### تحديث الكود
```bash
git pull origin main
pip install -r requirements.txt
pkill -f "python main.py"
nohup python main.py > bot.log 2>&1 &
```

---

## استكشاف الأخطاء 🔍

### البوت توقف عن العمل
- تحقق من السجلات: `tail -f bot.log`
- تأكد من أن توكن البوت لم ينته
- أعد تشغيل البوت

### استهلاك عالي للذاكرة
- قد يكون هناك تسرب في الذاكرة
- أعد تشغيل البوت بشكل دوري

### الرسائل لا تُحلل
- تحقق من مفتاح Gemini API
- تأكد من الاتصال بالإنترنت

---

## نصائح مهمة ⚠️

1. **احفظ المفاتيح بأمان** - لا تضع المفاتيح في الكود
2. **استخدم متغيرات البيئة** - دائماً استخدم `.env`
3. **راقب السجلات** - تحقق من السجلات بانتظام
4. **عمل نسخة احتياطية** - احفظ قاعدة البيانات بانتظام
5. **اختبر محلياً أولاً** - اختبر البوت على جهازك قبل النشر

---

## الدعم 💬

إذا واجهت مشاكل، تحقق من:
- السجلات (Logs)
- متغيرات البيئة
- الاتصال بالإنترنت
- صلاحيات البوت في تليجرام
