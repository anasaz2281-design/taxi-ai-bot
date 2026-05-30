# دليل البدء السريع 🚀
# Quick Start Guide

## ✅ تم إعداد البوت بنجاح!

البوت الآن جاهز للتشغيل الفوري على سيرفر دائم.

---

## الخطوة 1: اختر طريقة النشر

### الخيار الأول: Render (الأسهل) ⭐

1. اذهب إلى https://render.com
2. سجل حساب جديد (استخدم GitHub)
3. اضغط "New Web Service"
4. اختر "Deploy from GitHub"
5. اختر repository المشروع
6. في الإعدادات:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
7. أضف متغيرات البيئة:
   - `TELEGRAM_BOT_TOKEN` = `YOUR_TELEGRAM_BOT_TOKEN`
   - `GEMINI_API_KEY` = `YOUR_GEMINI_API_KEY`
8. اضغط "Create Web Service"

**خلاص! البوت يعمل 24/7** ✅

---

### الخيار الثاني: Oracle Cloud (مجاني 24/7)

1. اذهب إلى https://www.oracle.com/cloud/free/
2. أنشئ حساب جديد
3. أنشئ Compute Instance (Ubuntu 22.04)
4. اتصل عبر SSH:
   ```bash
   ssh -i your_key.key ubuntu@your_instance_ip
   ```
5. ثبت المتطلبات:
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip git
   ```
6. حمل المشروع:
   ```bash
   git clone your_repo_url
   cd smart_driver_bot_standalone
   pip install -r requirements.txt
   ```
7. أنشئ ملف `.env`:
   ```bash
   cat > .env << 'ENVFILE'
   TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
   GEMINI_API_KEY=YOUR_GEMINI_API_KEY
   ENVFILE
   ```
8. شغل البوت:
   ```bash
   nohup python main.py > bot.log 2>&1 &
   ```

---

### الخيار الثالث: Railway (سهل جداً)

1. اذهب إلى https://railway.app
2. سجل باستخدام GitHub
3. اضغط "New Project"
4. اختر "Deploy from GitHub repo"
5. اختر repository
6. أضف متغيرات البيئة
7. Deploy!

---

## الخطوة 2: اختبر البوت

بعد النشر:

1. افتح تليجرام
2. ابحث عن `@taxi1aibot`
3. اكتب `/start`
4. جرب أمر مثل: "أنا بطلع من الشوقية للنزهة بعد ساعة"

---

## الخطوة 3: أضف البوت كمشرف في القروبات

1. افتح القروب
2. اضغط على اسم القروب
3. اختر "Add Members"
4. ابحث عن `@taxi1aibot`
5. أضفه
6. اذهب إلى "Administrators"
7. اختر البوت وأعطِه صلاحيات المشرف

**الآن البوت سيراقب القروب تلقائياً!** 👁️

---

## الأوامر المتاحة

| الأمر | الوصف |
|------|-------|
| `/start` | البداية والترحيب |
| `/help` | عرض المساعدة |
| `/tasks` | عرض المهام النشطة |
| `/cancel` | إلغاء آخر مهمة |

---

## أمثلة على الأوامر

```
"أنا بطلع من الشوقية للنزهة بعد ساعة"
"راقب أي حد يطلب من الجامعة للعزيزية"
"بطلع الآن من البيت للشغل"
"أي طلب من الشرائع للدمام يبهدلني"
"الغي آخر مهمة"
```

---

## استكشاف الأخطاء

### البوت لا يستجيب
- تأكد من أن البوت مشرف في القروب
- تحقق من السجلات (Logs) في Render

### الرسائل لا تُحلل
- جرب رسالة أكثر وضوحاً
- تأكد من الاتصال بالإنترنت

### خطأ في المفاتيح
- تأكد من نسخ المفاتيح بشكل صحيح
- جرب الاختبار مرة أخرى

---

## الدعم

إذا واجهت مشاكل:
1. تحقق من السجلات (Logs)
2. اقرأ README.md للتفاصيل
3. اقرأ DEPLOYMENT.md لمزيد من الخيارات

---

**البوت الآن جاهز للعمل! 🚗✨**
