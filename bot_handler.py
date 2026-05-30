"""
معالج البوت الرئيسي
Main bot handler for Telegram
"""

from telegram import Update, Chat
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackContext
from telegram.error import TelegramError
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, User, Group, Task, Message, Match, Notification, init_db
from ai_analyzer import analyzer
import os

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


class SmartDriverBot:
    """معالج البوت الذكي"""
    
    def __init__(self):
        self.app = Application.builder().token(TELEGRAM_TOKEN).build()
        self.setup_handlers()
        init_db()
    
    def setup_handlers(self):
        """إعداد معالجات البوت"""
        
        # أوامر البداية والمساعدة
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("tasks", self.list_tasks_command))
        self.app.add_handler(CommandHandler("cancel", self.cancel_task_command))
        
        # معالجات الرسائل
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, self.handle_new_members))
        
        # معالج الأخطاء
        self.app.add_error_handler(self.error_handler)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج أمر /start"""
        user = update.effective_user
        chat = update.effective_chat
        
        db = SessionLocal()
        try:
            # التحقق من وجود المستخدم
            db_user = db.query(User).filter(User.telegram_id == str(user.id)).first()
            
            if not db_user:
                # إنشاء مستخدم جديد
                db_user = User(
                    telegram_id=str(user.id),
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name
                )
                db.add(db_user)
                db.commit()
                logger.info(f"مستخدم جديد: {user.first_name} ({user.id})")
            
            # الرسالة الترحيبية
            welcome_text = f"""
السلام عليكم {user.first_name} 👋

أنا بوت مساعدك الذكي لإدارة طلبات المشاوير.

**كيف تستخدمني:**
1️⃣ قل لي "أنا بطلع من الشوقية للنزهة بعد ساعة" وأنا سأراقب القروبات
2️⃣ عندما يظهر طلب مناسب، سأرسل لك تنبيه فوراً
3️⃣ استخدم /tasks لترى مهامك النشطة
4️⃣ استخدم /cancel لإلغاء مهمة

اكتب أي أمر بالعربية العامية وأنا سأفهمه! 🚗
            """
            
            await update.message.reply_text(welcome_text)
            
        finally:
            db.close()
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج أمر /help"""
        help_text = """
**أوامري المتاحة:**

/start - البداية والترحيب
/help - هذه الرسالة
/tasks - عرض مهامك النشطة
/cancel - إلغاء مهمة

**أمثلة على الأوامر:**
- "أنا بطلع من الشوقية للنزهة بعد ساعة"
- "راقب أي حد يطلب من الجامعة"
- "بطلع الآن من البيت للشغل"
- "الغي آخر مهمة"

فقط اكتب بشكل طبيعي وأنا سأفهمك! 😊
        """
        
        await update.message.reply_text(help_text)
    
    async def list_tasks_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض المهام النشطة"""
        user = update.effective_user
        db = SessionLocal()
        
        try:
            db_user = db.query(User).filter(User.telegram_id == str(user.id)).first()
            
            if not db_user:
                await update.message.reply_text("لم أجد حسابك. استخدم /start أولاً.")
                return
            
            # الحصول على المهام النشطة
            active_tasks = db.query(Task).filter(
                Task.user_id == db_user.id,
                Task.is_active == True,
                (Task.expires_at == None) | (Task.expires_at > datetime.utcnow())
            ).all()
            
            if not active_tasks:
                await update.message.reply_text("ليس لديك مهام نشطة حالياً.")
                return
            
            tasks_text = "**مهامك النشطة:**\n\n"
            for i, task in enumerate(active_tasks, 1):
                tasks_text += f"{i}. {task.task_description}\n"
                if task.origin:
                    tasks_text += f"   من: {task.origin}\n"
                if task.destination:
                    tasks_text += f"   إلى: {task.destination}\n"
                tasks_text += "\n"
            
            await update.message.reply_text(tasks_text)
            
        finally:
            db.close()
    
    async def cancel_task_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إلغاء آخر مهمة"""
        user = update.effective_user
        db = SessionLocal()
        
        try:
            db_user = db.query(User).filter(User.telegram_id == str(user.id)).first()
            
            if not db_user:
                await update.message.reply_text("لم أجد حسابك.")
                return
            
            # الحصول على آخر مهمة نشطة
            last_task = db.query(Task).filter(
                Task.user_id == db_user.id,
                Task.is_active == True
            ).order_by(Task.created_at.desc()).first()
            
            if not last_task:
                await update.message.reply_text("ليس لديك مهام لإلغاؤها.")
                return
            
            # إلغاء المهمة
            last_task.is_active = False
            db.commit()
            
            await update.message.reply_text(f"تم إلغاء المهمة: {last_task.task_description}")
            
        finally:
            db.close()
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج الرسائل العادية"""
        user = update.effective_user
        message = update.message
        text = message.text
        
        db = SessionLocal()
        
        try:
            # التحقق من المستخدم
            db_user = db.query(User).filter(User.telegram_id == str(user.id)).first()
            
            if not db_user:
                db_user = User(
                    telegram_id=str(user.id),
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name
                )
                db.add(db_user)
                db.commit()
            
            # تحليل الأمر باستخدام AI
            command_analysis = analyzer.analyze_user_command(text)
            
            if not command_analysis.get("is_valid"):
                await message.reply_text("معذرة، لم أفهم الأمر. حاول مرة أخرى بصيغة أوضح.")
                return
            
            # إنشاء مهمة جديدة
            new_task = Task(
                user_id=db_user.id,
                task_description=text,
                origin=command_analysis.get("origin"),
                destination=command_analysis.get("destination"),
                task_type=command_analysis.get("task_type"),
                is_active=True,
                expires_at=self._calculate_expiry_time(command_analysis.get("time"))
            )
            
            db.add(new_task)
            db.commit()
            
            # الرد على المستخدم
            response = f"""✅ تم إنشاء المهمة بنجاح!

📝 المهمة: {command_analysis.get('task_type')}
📍 من: {command_analysis.get('origin') or 'غير محدد'}
📍 إلى: {command_analysis.get('destination') or 'غير محدد'}
⏱️ الوقت: {command_analysis.get('time') or 'غير محدد'}

سأراقب القروبات وأرسل لك تنبيه عندما يظهر طلب مناسب! 🚗
            """
            
            await message.reply_text(response)
            
            logger.info(f"مهمة جديدة من {user.first_name}: {text}")
            
        except Exception as e:
            logger.error(f"خطأ في معالجة الرسالة: {e}")
            await message.reply_text("حدث خطأ. حاول مرة أخرى.")
        
        finally:
            db.close()
    
    async def handle_new_members(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج انضمام أعضاء جدد (تسجيل القروب)"""
        chat = update.effective_chat
        
        db = SessionLocal()
        
        try:
            # التحقق من وجود القروب
            db_group = db.query(Group).filter(Group.group_id == str(chat.id)).first()
            
            if not db_group:
                db_group = Group(
                    group_id=str(chat.id),
                    group_name=chat.title,
                    is_monitored=True
                )
                db.add(db_group)
                db.commit()
                logger.info(f"قروب جديد: {chat.title} ({chat.id})")
        
        finally:
            db.close()
    
    async def handle_group_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج رسائل القروبات (للمراقبة التلقائية)"""
        message = update.message
        chat = update.effective_chat
        
        # تجاهل الرسائل من البوت نفسه
        if message.from_user.is_bot:
            return
        
        db = SessionLocal()
        
        try:
            # التحقق من وجود القروب
            db_group = db.query(Group).filter(Group.group_id == str(chat.id)).first()
            
            if not db_group or not db_group.is_monitored:
                return
            
            # تحليل الرسالة
            message_analysis = analyzer.analyze_message(message.text)
            
            if not message_analysis.get("is_ride_request"):
                return
            
            # حفظ الرسالة
            db_message = Message(
                group_id=db_group.id,
                message_id=str(message.message_id),
                sender_id=str(message.from_user.id),
                sender_name=message.from_user.first_name,
                text=message.text,
                origin=message_analysis.get("origin"),
                destination=message_analysis.get("destination"),
                message_type=message_analysis.get("message_type"),
                confidence_score=message_analysis.get("confidence", 0.0)
            )
            
            db.add(db_message)
            db.commit()
            
            # البحث عن المهام المطابقة
            active_tasks = db.query(Task).filter(
                Task.is_active == True,
                (Task.expires_at == None) | (Task.expires_at > datetime.utcnow())
            ).all()
            
            for task in active_tasks:
                match_score = analyzer.calculate_match_score(message_analysis, {
                    "origin": task.origin,
                    "destination": task.destination,
                    "time": task.task_description
                })
                
                if match_score > 0.5:  # عتبة التطابق
                    # إنشاء مطابقة
                    match = Match(
                        task_id=task.id,
                        message_id=db_message.id,
                        match_score=match_score,
                        match_reason=f"تطابق الوجهة والمنطقة (درجة: {match_score:.2f})"
                    )
                    
                    db.add(match)
                    
                    # إنشاء تنبيه
                    notification = Notification(
                        user_id=task.user_id,
                        match_id=match.id,
                        title="🚗 طلب مشوار مناسب!",
                        content=f"وجدت طلب مشوار مناسب لك!\\n\\n{message.text}",
                        message_link=f"https://t.me/c/{chat.id}/{message.message_id}"
                    )
                    
                    db.add(notification)
                    db.commit()
                    
                    # إرسال التنبيه للمستخدم
                    await self.send_notification(context, task.user, notification)
            
            logger.info(f"رسالة محللة من القروب {chat.title}")
            
        except Exception as e:
            logger.error(f"خطأ في معالجة رسالة القروب: {e}")
        
        finally:
            db.close()
    
    async def send_notification(self, context: ContextTypes.DEFAULT_TYPE, user: User, notification: Notification):
        """إرسال تنبيه للمستخدم"""
        try:
            notification_text = f"""
{notification.title}

{notification.content}

📍 الرسالة الأصلية:
{notification.message_link}
            """
            
            await context.bot.send_message(
                chat_id=user.telegram_id,
                text=notification_text,
                parse_mode="HTML"
            )
            
            # تحديث حالة التنبيه
            db = SessionLocal()
            notification.sent_to_telegram = True
            db.commit()
            db.close()
            
        except TelegramError as e:
            logger.error(f"خطأ في إرسال التنبيه: {e}")
    
    def _calculate_expiry_time(self, time_str: str) -> datetime:
        """حساب وقت انتهاء المهمة"""
        if not time_str:
            return datetime.utcnow() + timedelta(hours=24)
        
        # تبسيط: إذا كان يحتوي على "ساعة" أضف ساعة واحدة
        if "ساعة" in time_str:
            return datetime.utcnow() + timedelta(hours=1)
        elif "ساعتين" in time_str:
            return datetime.utcnow() + timedelta(hours=2)
        elif "يوم" in time_str:
            return datetime.utcnow() + timedelta(days=1)
        
        return datetime.utcnow() + timedelta(hours=24)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج الأخطاء"""
        logger.error(f"خطأ: {context.error}")
    
    def run(self):
        """تشغيل البوت"""
        logger.info("🤖 البوت يبدأ التشغيل...")
        self.app.run_polling()


if __name__ == "__main__":
    bot = SmartDriverBot()
    bot.run()
