"""
نقطة البداية الرئيسية للبوت
Main entry point for the smart driver bot
"""

import os
import asyncio
import logging
from dotenv import load_dotenv
from bot_handler import SmartDriverBot
from database import init_db

# تحميل متغيرات البيئة
load_dotenv()

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def main():
    """الدالة الرئيسية"""
    
    # التحقق من المتغيرات المطلوبة
    required_vars = ["TELEGRAM_BOT_TOKEN", "GEMINI_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"❌ متغيرات البيئة المفقودة: {', '.join(missing_vars)}")
        logger.error("الرجاء تعيين المتغيرات التالية في ملف .env:")
        for var in missing_vars:
            logger.error(f"  {var}=your_value")
        return
    
    logger.info("✅ جميع متغيرات البيئة موجودة")
    
    # إنشاء قاعدة البيانات
    logger.info("📊 إنشاء قاعدة البيانات...")
    init_db()
    logger.info("✅ قاعدة البيانات جاهزة")
    
    # إنشاء وتشغيل البوت
    logger.info("🤖 بدء تشغيل البوت الذكي...")
    bot = SmartDriverBot()
    
    try:
        await bot.app.initialize()
        await bot.app.start()
        await bot.app.updater.start_polling()
        
        logger.info("✅ البوت يعمل بنجاح! الآن يراقب القروبات...")
        
        # الاستمرار في التشغيل
        await asyncio.Event().wait()
        
    except KeyboardInterrupt:
        logger.info("⏹️ إيقاف البوت...")
    except Exception as e:
        logger.error(f"❌ خطأ: {e}")
    finally:
        await bot.app.stop()


if __name__ == "__main__":
    asyncio.run(main())
