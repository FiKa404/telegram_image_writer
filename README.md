# 🎨 Advanced Telegram Design Bot

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue.svg)](https://core.telegram.org/bots)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Arabic Support](https://img.shields.io/badge/Arabic-Supported-success.svg)]()
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()

**بوت تيليغرام احترافي لإنشاء تصاميم نصية مخصصة على صورك الحقيقية**

> 🚀 **تطوير احترافي** مبني على فكرة [FiKa404/telegram_image_writer](https://github.com/FiKa404/telegram_image_writer) مع تحسينات شاملة

---

## ✨ المميزات الاحترافية

### 🖼️ **دعم الصور الحقيقية**
- استخدام صورك الخاصة كخلفيات للتصميم
- دعم جميع صيغ الصور الشائعة (JPG, PNG, BMP, TIFF, WEBP)
- نظام احتياطي ذكي في حالة عدم وجود الصور
- معاينة فورية لحالة الصور

### 🎨 **قوالب متقدمة (4 أنواع)**
| القالب | الوصف | الألوان | الخط |
|---------|--------|---------|------|
| 🔥 **Modern** | تصميم عصري وأنيق | أبيض على رمادي | 80px |
| 🎭 **Vintage** | طراز كلاسيكي | ذهبي على بني | 75px |
| ⚡ **Neon** | تصميم نيون مشع | سيان/ماجنتا | 85px |
| 👑 **Elegant** | راقي ومميز | أبيض على بنفسجي | 70px |

### 📍 **مواقع النص (9 خيارات)**
```
↖️  ⬆️  ↗️
⬅️  🎯  ➡️  
↙️  ⬇️  ↘️
```
- **المنتصف**: الأوضح والأجمل (مُوصى به)
- **الجوانب**: للعناوين والتوقيعات
- **الزوايا**: للمؤثرات الخاصة

### 🚀 **مميزات تقنية متقدمة**
- ✅ **معالجة ذكية للنصوص العربية والإنجليزية**
- ✅ **حفظ تلقائي للتفضيلات**
- ✅ **إحصائيات مفصلة لكل مستخدم**
- ✅ **نظام سجلات احترافي**
- ✅ **معالجة شاملة للأخطاء**
- ✅ **تخزين مؤقت للخطوط لتحسين الأداء**
- ✅ **واجهات تفاعلية متطورة**

---

## 🛠️ متطلبات التشغيل

### 📋 **المتطلبات الأساسية**
- Python 3.8 أو أحدث
- توكن بوت تيليغرام
- مساحة تخزين للصور والتصاميم

### 📦 **المكتبات المطلوبة**
```python
pip install -r requirements.txt
```

**محتويات `requirements.txt`:**
```txt
pyTelegramBotAPI==4.14.0
Pillow==10.1.0
aiofiles==23.2.1
asyncio
pathlib
dataclasses
```

---

## 🚀 خطوات التشغيل

### 1️⃣ **استنساخ المشروع**
```bash
git clone https://github.com/YOUR_USERNAME/advanced-telegram-design-bot
cd advanced-telegram-design-bot
```

### 2️⃣ **تثبيت المتطلبات**
```bash
pip install -r requirements.txt
```

### 3️⃣ **إعداد التوكن**
```python
# في ملف bot.py، غيّر هذا السطر:
API_TOKEN = "YOUR_BOT_TOKEN_HERE"
```

### 4️⃣ **إعداد هيكل المجلدات**
```
project_folder/
├── bot.py                 # الملف الرئيسي
├── requirements.txt       # المتطلبات
├── README.md             # هذا الملف
├── templates/            # ضع صورك هنا
│   ├── modern_bg.jpg     # صورة القالب العصري
│   ├── vintage_bg.jpg    # صورة القالب الكلاسيكي
│   ├── neon_bg.jpg       # صورة قالب النيون
│   └── elegant_bg.jpg    # صورة القالب الأنيق
├── gens/                 # التصاميم المنجزة (تلقائي)
└── logs/                 # السجلات (تلقائي)
    └── bot.log
```

### 5️⃣ **إضافة صورك**
ضع صورك في مجلد `templates/` بالأسماء التالية:
- `modern_bg.jpg` - للقالب العصري
- `vintage_bg.jpg` - للقالب الكلاسيكي  
- `neon_bg.jpg` - لقالب النيون
- `elegant_bg.jpg` - للقالب الأنيق

### 6️⃣ **تشغيل البوت**
```bash
python bot.py
```

---

## 📱 كيفية الاستخدام

### 🎯 **الأوامر المتاحة**
- `/start` - بدء استخدام البوت
- `/help` - دليل الاستخدام التفصيلي
- `/stats` - عرض إحصائياتك الشخصية

### 🎨 **خطوات إنشاء التصميم**
1. **اضغط "🎨 تصميم جديد"**
2. **اختر القالب المفضل**
3. **حدد موقع النص**
4. **اكتب النص المطلوب**
5. **احصل على تصميمك!**

### 🧪 **اختبار الصور**
استخدم "🧪 اختبار الصور" للتأكد من:
- ✅ وجود صورك في المكان الصحيح
- ✅ قدرة البوت على فتحها
- ✅ جودة النتيجة النهائية

---

## 🎨 أمثلة على التصاميم

### 🔥 **القالب العصري**
![Modern Template](https://via.placeholder.com/400x300/1e1e1e/ffffff?text=Modern+Design)

### 🎭 **القالب الكلاسيكي**  
![Vintage Template](https://via.placeholder.com/400x300/654321/ffd700?text=Vintage+Style)

### ⚡ **قالب النيون**
![Neon Template](https://via.placeholder.com/400x300/141428/00ffff?text=Neon+Effect)

### 👑 **القالب الأنيق**
![Elegant Template](https://via.placeholder.com/400x300/192335/ffffff?text=Elegant+Design)

---

## 🔧 الإعدادات المتقدمة

### 📝 **تخصيص القوالب**
يمكنك تعديل إعدادات القوالب في ملف `bot.py`:

```python
"modern": TemplateConfig(
    name="modern",
    bg_image=str(TEMPLATES_DIR / "modern_bg.jpg"),
    fallback_color=(30, 30, 30),        # لون احتياطي
    text_color=(255, 255, 255),         # لون النص
    stroke_color=(100, 100, 100),       # لون الحدود
    stroke_width=3,                     # سماكة الحدود
    font_size=80,                       # حجم الخط
    description="تصميم عصري وأنيق",
    emoji="🔥"
)
```

### 📍 **إضافة مواقع نص جديدة**
```python
"custom_position": TextPosition(
    "الموقع المخصص", 
    "وصف الموقع", 
    "🔸"
)
```

---

## 🐛 استكشاف الأخطاء وحلولها

### ❌ **مشاكل شائعة وحلولها**

| المشكلة | السبب | الحل |
|---------|--------|------|
| `ModuleNotFoundError` | مكتبة مفقودة | `pip install -r requirements.txt` |
| `Image not found` | صورة مفقودة | تأكد من وجود الصور في `templates/` |
| `Font loading error` | خط غير متاح | سيستخدم البوت الخط الافتراضي |
| `Bot token invalid` | توكن خاطئ | تأكد من التوكن الصحيح |

### 📋 **فحص النظام**
```bash
# فحص الملفات المطلوبة
ls -la templates/
# فحص السجلات
tail -f logs/bot.log
```

---

## 📊 الإحصائيات والمراقبة

### 📈 **ما يتم تتبعه**
- عدد التصاميم المنجزة لكل مستخدم
- القوالب والمواقع المفضلة
- أوقات الاستخدام وتواريخ الانضمام
- حالة الصور والأخطاء

### 📝 **السجلات**
جميع الأنشطة تُسجل في `logs/bot.log` مع التفاصيل التالية:
- معلومات المستخدمين
- العمليات المنجزة
- الأخطاء والتحذيرات
- إحصائيات الأداء

---

## 🤝 المساهمة في المشروع

### 🔄 **كيفية المساهمة**
1. **Fork** المشروع
2. إنشاء **branch** جديد (`git checkout -b feature/AmazingFeature`)
3. **Commit** التغييرات (`git commit -m 'Add some AmazingFeature'`)
4. **Push** إلى البرانش (`git push origin feature/AmazingFeature`)
5. فتح **Pull Request**

### 🐛 **تقرير الأخطاء**
لتقرير أي خطأ، يرجى فتح [Issue جديد](https://github.com/YOUR_USERNAME/advanced-telegram-design-bot/issues) مع:
- وصف مفصل للمشكلة
- خطوات إعادة إنتاج الخطأ
- لقطات شاشة إن أمكن
- محتويات ملف السجل ذات الصلة

---

## 📜 الترخيص

هذا المشروع مرخص تحت رخصة MIT - راجع ملف [LICENSE](LICENSE) للتفاصيل.

---

## 🙏 شكر وتقدير

### 💡 **الإلهام الأصلي**
- **شكر خاص** لـ [@FiKa404](https://github.com/FiKa404) صاحب الفكرة الأصلية
- مشروع [telegram_image_writer](https://github.com/FiKa404/telegram_image_writer) كان نقطة انطلاق ممتازة

### 🛠️ **التقنيات المستخدمة**
- [pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI) - مكتبة تيليغرام
- [Pillow](https://pillow.readthedocs.io/) - معالجة الصور
- [Python](https://python.org) - لغة البرمجة


---

<div align="center">

**⭐ إذا أعجبك المشروع، لا تنس إعطاءه نجمة! ⭐**

[![Star History Chart](https://api.star-history.com/svg?repos=LechehebDjaafar/advanced-telegram-design-bot&type=Date)](https://star-history.com/#LechehebDjaafar/advanced-telegram-design-bot&Date)

---

**🚀 صُنع بـ ❤️ لمجتمع المطورين العرب**

**📅 آخر تحديث**: ديسمبر 2024

</div>