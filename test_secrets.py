"""
اختبار التحقق من المفاتيح
Test script to verify secrets are working
"""

import os
import sys
import requests
import google.generativeai as genai

def test_telegram_token():
    """اختبار توكن تليجرام"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN غير موجود")
        return False
    
    try:
        response = requests.get(f"https://api.telegram.org/bot{token}/getMe")
        if response.status_code == 200:
            data = response.json()
            if data.get("ok"):
                print(f"✅ توكن تليجرام صحيح - البوت: {data['result']['username']}")
                return True
        print("❌ توكن تليجرام غير صحيح")
        return False
    except Exception as e:
        print(f"❌ خطأ في اختبار تليجرام: {e}")
        return False

def test_gemini_key():
    """اختبار مفتاح Gemini"""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        print("❌ GEMINI_API_KEY غير موجود")
        return False
    
    try:
        genai.configure(api_key=key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content("مرحبا")
        if response.text:
            print(f"✅ مفتاح Gemini صحيح - الرد: {response.text[:50]}...")
            return True
        print("❌ مفتاح Gemini غير صحيح")
        return False
    except Exception as e:
        print(f"❌ خطأ في اختبار Gemini: {e}")
        return False

if __name__ == "__main__":
    print("🔍 اختبار المفاتيح...\n")
    
    telegram_ok = test_telegram_token()
    gemini_ok = test_gemini_key()
    
    print("\n" + "="*50)
    if telegram_ok and gemini_ok:
        print("✅ جميع المفاتيح صحيحة! البوت جاهز للتشغيل")
        sys.exit(0)
    else:
        print("❌ هناك مشكلة في المفاتيح")
        sys.exit(1)
