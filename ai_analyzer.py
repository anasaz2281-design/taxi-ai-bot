"""
محرك تحليل الذكاء الاصطناعي
AI Analysis engine using Google Gemini
"""

import google.generativeai as genai
import json
import os
from typing import Dict, Optional

# إعداد Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"


class AIAnalyzer:
    """محلل الذكاء الاصطناعي للرسائل والأوامر"""
    
    def __init__(self):
        self.model = genai.GenerativeModel(MODEL)
    
    def analyze_message(self, text: str) -> Dict:
        """
        تحليل رسالة من القروب لاستخراج معلومات المشوار
        
        Args:
            text: نص الرسالة
            
        Returns:
            قاموس يحتوي على:
            - is_ride_request: هل هي طلب مشوار
            - origin: نقطة الانطلاق
            - destination: الوجهة
            - time: الوقت المطلوب
            - message_type: نوع الرسالة
            - confidence: درجة الثقة (0-1)
        """
        
        prompt = f"""أنت محلل ذكي متخصص في فهم طلبات المشاوير باللغة العربية العامية.
        
حلل الرسالة التالية واستخرج المعلومات:

الرسالة: "{text}"

أرجع النتيجة كـ JSON بالصيغة التالية (بدون أي نص إضافي):
{{
    "is_ride_request": true/false,
    "origin": "نقطة الانطلاق أو null",
    "destination": "الوجهة أو null",
    "time": "الوقت المطلوب أو null",
    "message_type": "نوع الرسالة (طلب مشوار، إلخ) أو null",
    "confidence": 0.0-1.0,
    "notes": "ملاحظات إضافية"
}}

ملاحظات مهمة:
- تعامل مع الأخطاء الإملائية والاختصارات
- افهم اللهجات المختلفة (سعودي، خليجي، مصري، إلخ)
- استخرج المعلومات حتى لو كانت الرسالة غير واضحة تماماً
- ركز على الأماكن والوجهات المعروفة
- confidence يجب أن تعكس مدى ثقتك من التحليل"""
        
        try:
            response = self.model.generate_content(prompt)
            
            # محاولة استخراج JSON من الرد
            response_text = response.text.strip()
            
            # إذا كان الرد يحتوي على markdown code block
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(response_text)
            return result
            
        except Exception as e:
            print(f"خطأ في تحليل الرسالة: {e}")
            return {
                "is_ride_request": False,
                "origin": None,
                "destination": None,
                "time": None,
                "message_type": None,
                "confidence": 0.0,
                "notes": f"خطأ في التحليل: {str(e)}"
            }
    
    def analyze_user_command(self, text: str) -> Dict:
        """
        تحليل أمر من المستخدم (السائق) لإنشاء مهمة
        
        Args:
            text: نص الأمر من السائق
            
        Returns:
            قاموس يحتوي على:
            - task_type: نوع المهمة
            - origin: نقطة الانطلاق
            - destination: الوجهة
            - time: الوقت
            - description: وصف المهمة
            - confidence: درجة الثقة
        """
        
        prompt = f"""أنت مساعد ذكي متخصص في فهم أوامر السائقين باللغة العربية العامية.

حلل الأمر التالي من السائق واستخرج المعلومات:

الأمر: "{text}"

أرجع النتيجة كـ JSON بالصيغة التالية (بدون أي نص إضافي):
{{
    "task_type": "نوع المهمة (مراقبة منطقة، مراقبة وجهة، طلب محدد، إلخ)",
    "origin": "نقطة الانطلاق أو null",
    "destination": "الوجهة أو null",
    "time": "الوقت أو المدة الزمنية أو null",
    "keywords": ["كلمات مفتاحية للمطابقة"],
    "description": "وصف المهمة",
    "confidence": 0.0-1.0,
    "is_valid": true/false
}}

أمثلة على الأوامر:
- "أنا بطلع من الشوقية للنزهة بعد ساعة"
- "راقب أي حد يطلب من الجامعة للعزيزية"
- "بطلع من البيت للشغل بعد شوية"
- "أي طلب من الشرائع للدمام يبهدلني"

ركز على:
- استخراج الأماكن بدقة
- فهم الأوقات (بعد ساعة، الآن، غداً، إلخ)
- نوع المهمة المطلوبة"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(response_text)
            return result
            
        except Exception as e:
            print(f"خطأ في تحليل الأمر: {e}")
            return {
                "task_type": None,
                "origin": None,
                "destination": None,
                "time": None,
                "keywords": [],
                "description": text,
                "confidence": 0.0,
                "is_valid": False
            }
    
    def calculate_match_score(self, message_data: Dict, task_data: Dict) -> float:
        """
        حساب درجة التطابق بين رسالة ومهمة
        
        Args:
            message_data: بيانات الرسالة المحللة
            task_data: بيانات المهمة
            
        Returns:
            درجة التطابق (0-1)
        """
        
        score = 0.0
        
        # التطابق على الوجهة
        if message_data.get("destination") and task_data.get("destination"):
            if message_data["destination"].lower() == task_data["destination"].lower():
                score += 0.4
            elif self._is_similar(message_data["destination"], task_data["destination"]):
                score += 0.2
        
        # التطابق على نقطة الانطلاق
        if message_data.get("origin") and task_data.get("origin"):
            if message_data["origin"].lower() == task_data["origin"].lower():
                score += 0.3
            elif self._is_similar(message_data["origin"], task_data["origin"]):
                score += 0.15
        
        # التطابق على الوقت (إذا كان هناك وقت محدد)
        if message_data.get("time") and task_data.get("time"):
            if self._is_time_match(message_data["time"], task_data["time"]):
                score += 0.3
        
        # الثقة من التحليل
        score *= message_data.get("confidence", 0.5)
        
        return min(score, 1.0)
    
    def _is_similar(self, text1: str, text2: str) -> bool:
        """التحقق من تشابه النصوص"""
        # تنظيف النصوص
        t1 = text1.lower().strip()
        t2 = text2.lower().strip()
        
        # التحقق من التطابق الجزئي
        return t1 in t2 or t2 in t1 or self._levenshtein_distance(t1, t2) < 3
    
    def _is_time_match(self, time1: str, time2: str) -> bool:
        """التحقق من تطابق الأوقات"""
        # تبسيط: إذا كانا يحتويان على نفس الكلمات الرئيسية
        keywords1 = set(time1.lower().split())
        keywords2 = set(time2.lower().split())
        
        return len(keywords1 & keywords2) > 0
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """حساب مسافة Levenshtein بين نصين"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]


# إنشاء نسخة عامة من المحلل
analyzer = AIAnalyzer()
