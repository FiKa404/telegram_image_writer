"""
Advanced Telegram Design Bot
==========================
A professional Telegram bot for creating custom text designs on user images.

Features:
- Support for custom background images
- Multiple design templates
- 9 text positioning options
- Professional error handling
- User preferences management
- Real-time image testing
"""

import asyncio
import uuid
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

from telebot.async_telebot import AsyncTeleBot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, Message
from telebot.asyncio_handler_backends import State, StatesGroup
from telebot.asyncio_storage import StateMemoryStorage
from telebot import asyncio_filters
import aiofiles

# ===============================
# Configuration & Constants
# ===============================

# Bot Configuration
API_TOKEN = "8289855813:AAFgHiSg5q3YCEmTRwUrCRD1Itrf6LVbr6w"
TEMPLATES_DIR = Path("templates")
OUTPUT_DIR = Path("gens")
LOGS_DIR = Path("logs")

# Create necessary directories
for directory in [TEMPLATES_DIR, OUTPUT_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / 'bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ===============================
# Data Classes & Enums
# ===============================

@dataclass
class TemplateConfig:
    """Configuration for a design template"""
    name: str
    bg_image: str
    fallback_color: Tuple[int, int, int]
    text_color: Tuple[int, int, int]
    stroke_color: Tuple[int, int, int]
    stroke_width: int
    font_size: int
    description: str
    emoji: str

@dataclass
class TextPosition:
    """Text position configuration"""
    name: str
    description: str
    emoji: str

@dataclass
class UserPreferences:
    """User preferences and statistics"""
    user_id: int
    name: str
    designs_count: int = 0
    selected_template: str = "modern"
    selected_position: str = "center"
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

# ===============================
# Bot States
# ===============================

class BotStates(StatesGroup):
    """Bot conversation states"""
    waiting_text = State()
    waiting_custom_settings = State()

# ===============================
# Main Bot Class
# ===============================

class AdvancedDesignBot:
    """
    Advanced Telegram Design Bot
    
    A professional bot for creating custom text designs on user images
    with multiple templates, positions, and error handling.
    """
    
    def __init__(self, token: str):
        """Initialize the bot with all necessary components"""
        self.bot = AsyncTeleBot(token)
        self.templates = self._load_templates()
        self.text_positions = self._load_text_positions()
        self.user_preferences: Dict[int, UserPreferences] = {}
        self.font_cache: Dict[int, ImageFont.ImageFont] = {}
        
        # Setup state storage
        state_storage = StateMemoryStorage()
        self.bot.add_custom_filter(asyncio_filters.StateFilter(self.bot))
        
        # Setup handlers
        self._setup_handlers()
        
        logger.info("✅ Bot initialized successfully")
    
    # ===============================
    # Configuration Methods
    # ===============================
    
    def _load_templates(self) -> Dict[str, TemplateConfig]:
        """Load design templates configuration"""
        templates = {
            "modern": TemplateConfig(
                name="modern",
                bg_image=str(TEMPLATES_DIR / "modern_bg.jpg"),
                fallback_color=(30, 30, 30),
                text_color=(255, 255, 255),
                stroke_color=(100, 100, 100),
                stroke_width=3,
                font_size=80,
                description="تصميم عصري وأنيق",
                emoji="🔥"
            ),
            "vintage": TemplateConfig(
                name="vintage",
                bg_image=str(TEMPLATES_DIR / "vintage_bg.jpg"),
                fallback_color=(101, 67, 33),
                text_color=(255, 215, 0),
                stroke_color=(139, 69, 19),
                stroke_width=4,
                font_size=75,
                description="طراز كلاسيكي وأنيق",
                emoji="🎭"
            ),
            "neon": TemplateConfig(
                name="neon",
                bg_image=str(TEMPLATES_DIR / "neon_bg.jpg"),
                fallback_color=(20, 20, 40),
                text_color=(0, 255, 255),
                stroke_color=(255, 0, 255),
                stroke_width=5,
                font_size=85,
                description="تصميم نيون مشع",
                emoji="⚡"
            ),
            "elegant": TemplateConfig(
                name="elegant",
                bg_image=str(TEMPLATES_DIR / "elegant_bg.jpg"),
                fallback_color=(25, 25, 35),
                text_color=(255, 255, 255),
                stroke_color=(100, 0, 200),
                stroke_width=3,
                font_size=70,
                description="تصميم راقي ومميز",
                emoji="👑"
            )
        }
        
        logger.info(f"📋 Loaded {len(templates)} templates")
        return templates
    
    def _load_text_positions(self) -> Dict[str, TextPosition]:
        """Load text positioning options"""
        positions = {
            "center": TextPosition("المنتصف", "في وسط الصورة تماماً", "🎯"),
            "top": TextPosition("الأعلى", "في أعلى الصورة", "⬆️"),
            "bottom": TextPosition("الأسفل", "في أسفل الصورة", "⬇️"),
            "left": TextPosition("اليسار", "في يسار الصورة", "⬅️"),
            "right": TextPosition("اليمين", "في يمين الصورة", "➡️"),
            "top_left": TextPosition("الأعلى اليسار", "في الزاوية العلوية اليسرى", "↖️"),
            "top_right": TextPosition("الأعلى اليمين", "في الزاوية العلوية اليمنى", "↗️"),
            "bottom_left": TextPosition("الأسفل اليسار", "في الزاوية السفلية اليسرى", "↙️"),
            "bottom_right": TextPosition("الأسفل اليمين", "في الزاوية السفلية اليمنى", "↘️")
        }
        
        logger.info(f"📍 Loaded {len(positions)} text positions")
        return positions
    
    # ===============================
    # Handler Setup
    # ===============================
    
    def _setup_handlers(self):
        """Setup all message and callback handlers"""
        
        @self.bot.message_handler(commands=['start'])
        async def start_handler(message: Message):
            await self._handle_start_command(message)
        
        @self.bot.message_handler(commands=['help'])
        async def help_handler(message: Message):
            await self._show_help_message(message)
        
        @self.bot.message_handler(commands=['stats'])
        async def stats_handler(message: Message):
            await self._show_user_stats(message)
        
        @self.bot.callback_query_handler(func=lambda call: True)
        async def callback_handler(call: CallbackQuery):
            await self._handle_callback_query(call)
        
        @self.bot.message_handler(state=BotStates.waiting_text)
        async def text_handler(message: Message):
            await self._handle_text_input(message)
        
        logger.info("🔧 Handlers setup completed")
    
    # ===============================
    # User Management
    # ===============================
    
    def _get_or_create_user(self, user_id: int, user_name: str = None) -> UserPreferences:
        """Get existing user or create new one"""
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = UserPreferences(
                user_id=user_id,
                name=user_name or "مستخدم"
            )
            logger.info(f"👤 New user created: {user_id} ({user_name})")
        
        return self.user_preferences[user_id]
    
    # ===============================
    # Command Handlers
    # ===============================
    
    async def _handle_start_command(self, message: Message):
        """Handle /start command"""
        try:
            user_id = message.from_user.id
            user_name = message.from_user.first_name or "مستخدم"
            
            user = self._get_or_create_user(user_id, user_name)
            
            keyboard = self._create_main_keyboard()
            
            current_template = self.templates[user.selected_template]
            current_position = self.text_positions[user.selected_position]
            
            welcome_text = f"""
🎉 **أهلاً وسهلاً {user.name}!**

**🤖 بوت التصميم الاحترافي المطور**

✨ **المميزات:**
🖼️ **يدعم صورك الحقيقية** من مجلد templates/
📍 **{len(self.text_positions)} مواقع مختلفة** للنص
🎨 **{len(self.templates)} قوالب احترافية** مع تصاميم مخصصة
🔧 **نظام احتياطي ذكي** في حالة عدم وجود الصور
📊 **إحصائيات المستخدم** وحفظ التفضيلات

📁 **ضع صورك في المسارات التالية:**
{self._get_templates_paths_text()}

🚀 **إعداداتك الحالية:**
🎨 القالب: **{current_template.name.title()}** {current_template.emoji}
📍 موقع النص: **{current_position.name}** {current_position.emoji}
📈 التصاميم المنجزة: **{user.designs_count}**

**👆 استخدم الأزرار أدناه للبدء**
            """
            
            await self.bot.send_message(
                message.chat.id,
                welcome_text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"❌ Error in start command: {e}")
            await self._send_error_message(message.chat.id, "حدث خطأ في بدء التشغيل")
    
    async def _show_help_message(self, message: Message):
        """Show detailed help message"""
        help_text = self._get_help_text()
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🧪 اختبار الصور", callback_data="test_images")],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
        ])
        
        await self.bot.send_message(
            message.chat.id,
            help_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _show_user_stats(self, message: Message):
        """Show user statistics"""
        user_id = message.from_user.id
        
        if user_id not in self.user_preferences:
            await self.bot.send_message(
                message.chat.id,
                "❌ لا توجد إحصائيات متاحة. استخدم /start للبدء."
            )
            return
        
        user = self.user_preferences[user_id]
        current_template = self.templates[user.selected_template]
        current_position = self.text_positions[user.selected_position]
        
        stats_text = f"""
📊 **إحصائياتك الشخصية**

👤 **المستخدم:** {user.name}
🆔 **المعرف:** `{user.user_id}`
📅 **تاريخ الانضمام:** {user.created_at.strftime('%Y-%m-%d %H:%M')}

🎨 **النشاط:**
📈 التصاميم المنجزة: **{user.designs_count}**
🔧 القالب الحالي: **{current_template.name.title()}** {current_template.emoji}
📍 الموقع الحالي: **{current_position.name}** {current_position.emoji}

🖼️ **حالة القوالب:**
{self._get_templates_status_text()}
        """
        
        await self.bot.send_message(
            message.chat.id,
            stats_text,
            parse_mode='Markdown'
        )
    
    # ===============================
    # Callback Query Handlers
    # ===============================
    
    async def _handle_callback_query(self, call: CallbackQuery):
        """Handle all callback queries"""
        try:
            data = call.data
            user_id = call.from_user.id
            
            # Route callbacks to appropriate handlers
            if data == "new_design":
                await self._start_new_design(call)
            elif data == "choose_template":
                await self._show_templates_menu(call)
            elif data.startswith("template_"):
                template_name = data.replace("template_", "")
                await self._select_template(call, template_name)
            elif data == "choose_position":
                await self._show_positions_menu(call)
            elif data.startswith("position_"):
                position_name = data.replace("position_", "")
                await self._select_position(call, position_name)
            elif data == "test_images":
                await self._test_real_images(call)
            elif data == "help":
                await self._show_help_callback(call)
            elif data == "main_menu":
                await self._show_main_menu(call)
            elif data == "user_stats":
                await self._show_user_stats_callback(call)
            else:
                await self.bot.answer_callback_query(call.id, "❌ خيار غير معروف")
                
        except Exception as e:
            logger.error(f"❌ Error in callback handler: {e}")
            await self.bot.answer_callback_query(call.id, "❌ حدث خطأ، حاول مرة أخرى")
    
    # ===============================
    # Menu Creation Methods
    # ===============================
    
    def _create_main_keyboard(self) -> InlineKeyboardMarkup:
        """Create main menu keyboard"""
        keyboard = InlineKeyboardMarkup()
        
        keyboard.row(
            InlineKeyboardButton("🎨 تصميم جديد", callback_data="new_design"),
            InlineKeyboardButton("🎯 اختيار القالب", callback_data="choose_template")
        )
        keyboard.row(
            InlineKeyboardButton("📍 موقع النص", callback_data="choose_position"),
            InlineKeyboardButton("🧪 اختبار الصور", callback_data="test_images")
        )
        keyboard.row(
            InlineKeyboardButton("📊 الإحصائيات", callback_data="user_stats"),
            InlineKeyboardButton("ℹ️ المساعدة", callback_data="help")
        )
        
        return keyboard
    
    def _create_templates_keyboard(self) -> InlineKeyboardMarkup:
        """Create templates selection keyboard"""
        keyboard = InlineKeyboardMarkup()
        
        for template_name, template in self.templates.items():
            status = "✅" if os.path.exists(template.bg_image) else "❌"
            keyboard.row(
                InlineKeyboardButton(
                    f"{template.emoji} {template.name.title()} {status}",
                    callback_data=f"template_{template_name}"
                )
            )
        
        keyboard.row(InlineKeyboardButton("🔙 العودة", callback_data="main_menu"))
        return keyboard
    
    def _create_positions_keyboard(self) -> InlineKeyboardMarkup:
        """Create text positions selection keyboard"""
        keyboard = InlineKeyboardMarkup()
        
        # First row: center, top, bottom
        keyboard.row(
            InlineKeyboardButton("🎯 المنتصف", callback_data="position_center"),
            InlineKeyboardButton("⬆️ الأعلى", callback_data="position_top"),
            InlineKeyboardButton("⬇️ الأسفل", callback_data="position_bottom")
        )
        
        # Second row: left, right
        keyboard.row(
            InlineKeyboardButton("⬅️ اليسار", callback_data="position_left"),
            InlineKeyboardButton("➡️ اليمين", callback_data="position_right")
        )
        
        # Third row: corners
        keyboard.row(
            InlineKeyboardButton("↖️ أعلى يسار", callback_data="position_top_left"),
            InlineKeyboardButton("↗️ أعلى يمين", callback_data="position_top_right")
        )
        keyboard.row(
            InlineKeyboardButton("↙️ أسفل يسار", callback_data="position_bottom_left"),
            InlineKeyboardButton("↘️ أسفل يمين", callback_data="position_bottom_right")
        )
        
        keyboard.row(InlineKeyboardButton("🔙 العودة", callback_data="main_menu"))
        return keyboard
    
    # ===============================
    # Template and Position Handlers
    # ===============================
    
    async def _show_templates_menu(self, call: CallbackQuery):
        """Show templates selection menu"""
        keyboard = self._create_templates_keyboard()
        
        templates_text = "🎨 **اختر القالب المناسب:**\n\n"
        
        for name, template in self.templates.items():
            status = "✅ (صورة موجودة)" if os.path.exists(template.bg_image) else "❌ (صورة مفقودة)"
            templates_text += f"{template.emoji} **{template.name.title()}**: {template.description} {status}\n"
        
        await self.bot.edit_message_text(
            templates_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _show_positions_menu(self, call: CallbackQuery):
        """Show text positions selection menu"""
        keyboard = self._create_positions_keyboard()
        
        positions_text = """
📍 **اختر موقع النص على الصورة:**

🎯 **المنتصف**: الموقع الأمثل والأوضح
⬆️⬇️ **الأعلى/الأسفل**: مثالي للعناوين والتوقيعات
⬅️➡️ **الجانبين**: للنصوص الجانبية والشعارات
↖️↗️↙️↘️ **الزوايا**: للمؤثرات الخاصة والتفاصيل

**💡 نصيحة:** المنتصف يعطي أفضل النتائج مع معظم الصور
        """
        
        await self.bot.edit_message_text(
            positions_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _select_template(self, call: CallbackQuery, template_name: str):
        """Select a specific template"""
        user_id = call.from_user.id
        user = self._get_or_create_user(user_id)
        user.selected_template = template_name
        
        template = self.templates[template_name]
        image_status = "✅ سيستخدم صورتك الحقيقية" if os.path.exists(template.bg_image) else "⚠️ سيستخدم خلفية افتراضية"
        
        success_text = f"""
✅ **تم اختيار القالب: {template.name.title()}** {template.emoji}

📝 **الوصف:** {template.description}
🖼️ **حالة الصورة:** {image_status}
📂 **مسار الصورة:** `{template.bg_image}`
🎨 **لون النص:** RGB{template.text_color}
🔲 **لون الحدود:** RGB{template.stroke_color}

**الآن يمكنك:**
        """
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ كتابة النص", callback_data="new_design")],
            [InlineKeyboardButton("📍 تغيير موقع النص", callback_data="choose_position")],
            [InlineKeyboardButton("🔙 العودة", callback_data="main_menu")]
        ])
        
        await self.bot.edit_message_text(
            success_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _select_position(self, call: CallbackQuery, position_name: str):
        """Select text position"""
        user_id = call.from_user.id
        user = self._get_or_create_user(user_id)
        user.selected_position = position_name
        
        position = self.text_positions[position_name]
        
        success_text = f"""
✅ **تم اختيار الموقع: {position.name}** {position.emoji}

📝 **الوصف:** {position.description}

**الآن اكتب النص الذي تريد إضافته:**
        """
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ كتابة النص", callback_data="new_design")],
            [InlineKeyboardButton("🔙 العودة", callback_data="main_menu")]
        ])
        
        await self.bot.edit_message_text(
            success_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    # ===============================
    # Design Creation Handlers
    # ===============================
    
    async def _start_new_design(self, call: CallbackQuery):
        """Start new design creation"""
        user_id = call.from_user.id
        user = self._get_or_create_user(user_id)
        
        template = self.templates[user.selected_template]
        position = self.text_positions[user.selected_position]
        
        instruction_text = f"""
✏️ **إنشاء تصميم جديد**

🎨 **القالب المختار:** {template.name.title()} {template.emoji}
📍 **موقع النص:** {position.name} {position.emoji}

**الآن اكتب النص الذي تريد إضافته على الصورة:**

💡 **نصائح:**
• يمكنك استخدام نصوص عربية أو إنجليزية
• النصوص القصيرة تعطي نتائج أفضل
• سيتم تنسيق النص تلقائياً ليناسب الصورة
        """
        
        await self.bot.edit_message_text(
            instruction_text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown'
        )
        
        await self.bot.set_state(call.from_user.id, BotStates.waiting_text, call.message.chat.id)
    
    async def _handle_text_input(self, message: Message):
        """Handle text input from user"""
        try:
            user_id = message.from_user.id
            text = message.text.strip()
            
            if not text:
                await self.bot.reply_to(message, "❌ يرجى إدخال نص صحيح")
                return
            
            user = self._get_or_create_user(user_id)
            template = self.templates[user.selected_template]
            position = self.text_positions[user.selected_position]
            
            # Show processing message
            processing_msg = await self.bot.reply_to(
                message,
                f"""
🎨 **جاري إنشاء التصميم...**

📝 **النص:** {text}
🎨 **القالب:** {template.name.title()} {template.emoji}
📍 **الموقع:** {position.name} {position.emoji}
🖼️ **الصورة:** {"صورتك الحقيقية" if os.path.exists(template.bg_image) else "خلفية افتراضية"}

⏳ **يرجى الانتظار...**
                """,
                parse_mode='Markdown'
            )
            
            # Create the design
            image_path = await self._create_professional_design(
                text, user.selected_template, user.selected_position, user_id
            )
            
            # Send the result
            with open(image_path, 'rb') as photo:
                caption = f"""
✨ **تصميمك جاهز!** ✨

📝 **النص:** {text}
🎨 **القالب:** {template.name.title()} {template.emoji}
📍 **الموقع:** {position.name} {position.emoji}
🖼️ **استخدم:** {"صورتك الحقيقية" if os.path.exists(template.bg_image) else "خلفية افتراضية"}

🎉 **مبروك! تصميم رقم {user.designs_count + 1}**
                """
                
                await self.bot.send_photo(
                    message.chat.id,
                    photo,
                    caption=caption,
                    parse_mode='Markdown'
                )
            
            # Update user stats
            user.designs_count += 1
            
            # Clean up
            await self.bot.delete_message(message.chat.id, processing_msg.message_id)
            await self.bot.delete_state(user_id, message.chat.id)
            
            # Show continue options
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🎨 تصميم آخر", callback_data="new_design")],
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
            ])
            
            await self.bot.send_message(
                message.chat.id,
                "**🎉 تم الانتهاء بنجاح!**\n\nماذا تريد أن تفعل الآن؟",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"❌ Error in text input handler: {e}")
            await self.bot.reply_to(message, f"❌ **حدث خطأ في إنشاء التصميم:**\n`{str(e)}`")
    
    # ===============================
    # Image Creation Methods
    # ===============================
    
    async def _create_professional_design(self, text: str, template_name: str, position_name: str, user_id: int) -> str:
        """Create professional design with user's real images"""
        try:
            template = self.templates[template_name]
            
            # Load background image
            base_image = await self._load_background_image(template)
            width, height = base_image.size
            
            # Create drawing context
            draw = ImageDraw.Draw(base_image)
            
            # Load and cache font
            font = await self._get_cached_font(template.font_size)
            
            # Prepare text
            formatted_text = self._format_text_for_display(text)
            
            # Calculate text dimensions and position
            text_bbox = draw.textbbox((0, 0), formatted_text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            text_x, text_y = self._calculate_text_position(
                position_name, width, height, text_width, text_height
            )
            
            # Draw text with stroke effect
            await self._draw_text_with_stroke(
                draw, formatted_text, text_x, text_y, font, template
            )
            
            # Save the final image
            filename = self._generate_unique_filename(user_id, template_name, position_name)
            base_image.save(filename, "PNG", quality=100, optimize=True)
            
            logger.info(f"🎨 Design created successfully: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"❌ Error creating design: {e}")
            raise
    
    async def _load_background_image(self, template: TemplateConfig) -> Image.Image:
        """Load background image or create fallback"""
        try:
            if os.path.exists(template.bg_image):
                image = Image.open(template.bg_image)
                logger.info(f"✅ Loaded real image: {template.bg_image}")
                
                # Convert to RGB if necessary
                if image.mode not in ('RGB', 'RGBA'):
                    image = image.convert('RGB')
                
                return image
            else:
                logger.warning(f"⚠️ Image not found: {template.bg_image} - Using fallback")
                return Image.new('RGB', (800, 600), template.fallback_color)
                
        except Exception as e:
            logger.error(f"❌ Error loading image: {e}")
            return Image.new('RGB', (800, 600), template.fallback_color)
    
    async def _get_cached_font(self, font_size: int) -> ImageFont.ImageFont:
        """Get cached font or load new one"""
        if font_size in self.font_cache:
            return self.font_cache[font_size]
        
        # Try to load system fonts
        font_paths = [
            "arial.ttf", "Arial.ttf", "calibri.ttf", "Calibri.ttf",
            "tahoma.ttf", "Tahoma.ttf", "verdana.ttf", "Verdana.ttf",
            "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf",
            "/System/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ]
        
        font = None
        for font_path in font_paths:
            try:
                font = ImageFont.truetype(font_path, font_size)
                logger.info(f"📝 Loaded font: {font_path}")
                break
            except (IOError, OSError):
                continue
        
        if font is None:
            font = ImageFont.load_default()
            logger.warning("⚠️ Using default font")
        
        # Cache the font
        self.font_cache[font_size] = font
        return font
    
    def _format_text_for_display(self, text: str) -> str:
        """Format text for better display"""
        # Handle Arabic and English text
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            # If line is too long, break it into multiple lines
            if len(line) > 20:
                words = line.split(' ')
                current_line = ""
                for word in words:
                    if len(current_line + " " + word) <= 20:
                        current_line = current_line + " " + word if current_line else word
                    else:
                        if current_line:
                            formatted_lines.append(current_line)
                        current_line = word
                if current_line:
                    formatted_lines.append(current_line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def _calculate_text_position(self, position_key: str, image_width: int, image_height: int, 
                               text_width: int, text_height: int) -> Tuple[int, int]:
        """Calculate precise text position"""
        margin = 50
        
        positions = {
            "center": ((image_width - text_width) // 2, (image_height - text_height) // 2),
            "top": ((image_width - text_width) // 2, margin),
            "bottom": ((image_width - text_width) // 2, image_height - text_height - margin),
            "left": (margin, (image_height - text_height) // 2),
            "right": (image_width - text_width - margin, (image_height - text_height) // 2),
            "top_left": (margin, margin),
            "top_right": (image_width - text_width - margin, margin),
            "bottom_left": (margin, image_height - text_height - margin),
            "bottom_right": (image_width - text_width - margin, image_height - text_height - margin)
        }
        
        return positions.get(position_key, positions["center"])
    
    async def _draw_text_with_stroke(self, draw: ImageDraw.ImageDraw, text: str, x: int, y: int, 
                                   font: ImageFont.ImageFont, template: TemplateConfig):
        """Draw text with stroke effect"""
        stroke_width = template.stroke_width
        stroke_color = template.stroke_color
        text_color = template.text_color
        
        # Draw stroke (outline)
        for adj_x in range(-stroke_width, stroke_width + 1):
            for adj_y in range(-stroke_width, stroke_width + 1):
                if adj_x != 0 or adj_y != 0:
                    draw.text(
                        (x + adj_x, y + adj_y),
                        text,
                        font=font,
                        fill=stroke_color
                    )
        
        # Draw main text
        draw.text((x, y), text, font=font, fill=text_color)
    
    def _generate_unique_filename(self, user_id: int, template_name: str, position_name: str) -> str:
        """Generate unique filename for the design"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{OUTPUT_DIR}/{user_id}_{template_name}_{position_name}_{timestamp}_{unique_id}.png"
        return filename
    
    # ===============================
    # Testing and Utility Methods
    # ===============================
    
    async def _test_real_images(self, call: CallbackQuery):
        """Test real images functionality"""
        await self.bot.edit_message_text(
            "🧪 **اختبار الصور الحقيقية**\n\nجاري فحص جميع الصور...",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='Markdown'
        )
        
        try:
            results = []
            for template_name, template in self.templates.items():
                if os.path.exists(template.bg_image):
                    # Test creating a design
                    try:
                        test_image = await self._create_professional_design(
                            "اختبار", template_name, "center", call.from_user.id
                        )
                        
                        with open(test_image, 'rb') as photo:
                            await self.bot.send_photo(
                                call.message.chat.id,
                                photo,
                                caption=f"""
✅ **{template_name.title()}** {template.emoji}
📂 **المسار:** `{template.bg_image}`
🎨 **يستخدم صورتك الحقيقية!**
                                """
                            )
                        
                        # Clean up test image
                        os.remove(test_image)
                        results.append(f"✅ {template_name.title()}: يعمل بشكل مثالي")
                        
                    except Exception as e:
                        results.append(f"❌ {template_name.title()}: خطأ - {str(e)}")
                else:
                    results.append(f"⚠️ {template_name.title()}: الصورة مفقودة - `{template.bg_image}`")
            
            # Send summary
            summary = "📊 **ملخص نتائج الاختبار:**\n\n" + "\n".join(results)
            
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
            ])
            
            await self.bot.send_message(
                call.message.chat.id,
                summary,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"❌ Error in image testing: {e}")
            await self.bot.send_message(
                call.message.chat.id,
                f"❌ **خطأ في اختبار الصور:**\n`{str(e)}`"
            )
    
    # ===============================
    # Helper Methods
    # ===============================
    
    def _get_templates_paths_text(self) -> str:
        """Get formatted templates paths text"""
        paths = []
        for template in self.templates.values():
            paths.append(f"📂 `{template.bg_image}` - {template.description}")
        return "\n".join(paths)
    
    def _get_templates_status_text(self) -> str:
        """Get templates status text"""
        statuses = []
        for template in self.templates.values():
            status = "✅ موجودة" if os.path.exists(template.bg_image) else "❌ مفقودة"
            statuses.append(f"{template.emoji} **{template.name.title()}**: {status}")
        return "\n".join(statuses)
    
    def _get_help_text(self) -> str:
        """Get comprehensive help text"""
        return f"""
ℹ️ **دليل الاستخدام الشامل**

**🚀 كيفية البدء:**
1️⃣ ضع صورك في مجلد `templates/`
2️⃣ استخدم الأسماء الصحيحة للملفات
3️⃣ اضغط "🧪 اختبار الصور" للتأكد
4️⃣ ابدأ بإنشاء تصميمك الأول!

**📁 هيكل المجلدات المطلوب:**
```
project_folder/
├── templates/
│   ├── modern_bg.jpg    ← القالب العصري
│   ├── vintage_bg.jpg   ← القالب الكلاسيكي  
│   ├── neon_bg.jpg      ← قالب النيون
│   └── elegant_bg.jpg   ← القالب الأنيق
├── gens/               ← مجلد التصاميم (تلقائي)
└── logs/               ← مجلد السجلات (تلقائي)
```

**🎨 أنواع الصور المدعومة:**
• JPG, JPEG, PNG, BMP, TIFF, WEBP
• أي أبعاد أو أحجام
• RGB, RGBA, أو أي نمط ألوان

**📍 مواقع النص ({len(self.text_positions)} خيارات):**
🎯 **المنتصف**: الأوضح والأجمل (مُوصى به)
⬆️⬇️ **الأعلى/الأسفل**: مثالي للعناوين
⬅️➡️ **الجانبين**: للنصوص الجانبية
↖️↗️↙️↘️ **الزوايا**: للمؤثرات الخاصة

**⚙️ النظام الذكي:**
• إذا لم توجد صورتك، سيُستخدم لون احتياطي
• حفظ تلقائي للتفضيلات
• إحصائيات مفصلة لكل مستخدم
• معالجة ذكية للنصوص العربية والإنجليزية

**💡 نصائح للحصول على أفضل النتائج:**
✅ استخدم صوراً عالية الجودة (HD)
✅ اختر النصوص القصيرة والواضحة  
✅ جرب مواقع مختلفة للنص
✅ استخدم "🧪 اختبار الصور" دورياً

**🔧 استكشاف الأخطاء:**
• تأكد من أسماء الملفات الصحيحة
• تحقق من صيغة الصور المدعومة
• استخدم مسارات مطلقة إذا لزم الأمر
• راجع السجلات في مجلد `logs/`

**📊 الإحصائيات المتاحة:**
• عدد التصاميم المنجزة
• القوالب والمواقع المفضلة
• تاريخ الانضمام والنشاط
• حالة الصور في الوقت الفعلي
        """
    
    async def _show_help_callback(self, call: CallbackQuery):
        """Show help via callback"""
        help_text = self._get_help_text()
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🧪 اختبار الصور", callback_data="test_images")],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
        ])
        
        await self.bot.edit_message_text(
            help_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _show_main_menu(self, call: CallbackQuery):
        """Show main menu"""
        user_id = call.from_user.id
        user = self._get_or_create_user(user_id, call.from_user.first_name)
        
        current_template = self.templates[user.selected_template]
        current_position = self.text_positions[user.selected_position]
        
        menu_text = f"""
🏠 **القائمة الرئيسية**

👋 **مرحباً {user.name}!**

🚀 **إعداداتك الحالية:**
🎨 القالب: **{current_template.name.title()}** {current_template.emoji}
📍 موقع النص: **{current_position.name}** {current_position.emoji}
📈 التصاميم المنجزة: **{user.designs_count}**

**👆 استخدم الأزرار للتنقل**
        """
        
        keyboard = self._create_main_keyboard()
        
        await self.bot.edit_message_text(
            menu_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _show_user_stats_callback(self, call: CallbackQuery):
        """Show user statistics via callback"""
        user_id = call.from_user.id
        
        if user_id not in self.user_preferences:
            await self.bot.answer_callback_query(call.id, "❌ لا توجد إحصائيات")
            return
        
        user = self.user_preferences[user_id]
        current_template = self.templates[user.selected_template]
        current_position = self.text_positions[user.selected_position]
        
        stats_text = f"""
📊 **إحصائياتك الشخصية**

👤 **المستخدم:** {user.name}
🆔 **المعرف:** `{user.user_id}`
📅 **تاريخ الانضمام:** {user.created_at.strftime('%Y-%m-%d %H:%M')}

🎨 **النشاط:**
📈 التصاميم المنجزة: **{user.designs_count}**
🔧 القالب الحالي: **{current_template.name.title()}** {current_template.emoji}
📍 الموقع الحالي: **{current_position.name}** {current_position.emoji}

🖼️ **حالة القوالب:**
{self._get_templates_status_text()}

⏰ **آخر نشاط:** الآن
🏆 **المستوى:** {"مبتدئ" if user.designs_count < 5 else "متقدم" if user.designs_count < 20 else "خبير"}
        """
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🎨 تصميم جديد", callback_data="new_design")],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
        ])
        
        await self.bot.edit_message_text(
            stats_text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    
    async def _send_error_message(self, chat_id: int, error_message: str):
        """Send formatted error message"""
        await self.bot.send_message(
            chat_id,
            f"❌ **خطأ:**\n{error_message}\n\n"
            "💡 إذا استمر الخطأ، استخدم /help للمساعدة"
        )
    
    # ===============================
    # Bot Control Methods
    # ===============================
    
    async def start(self):
        """Start the bot"""
        try:
            logger.info("🚀 Starting Advanced Design Bot...")
            logger.info(f"📁 Templates directory: {TEMPLATES_DIR}")
            logger.info(f"📁 Output directory: {OUTPUT_DIR}")
            logger.info(f"📁 Logs directory: {LOGS_DIR}")
            logger.info("🖼️ Make sure to place your images in templates/ folder!")
            
            await self.bot.polling(non_stop=True, interval=0, timeout=30)
            
        except Exception as e:
            logger.error(f"❌ Critical error starting bot: {e}")
            raise
    
    async def stop(self):
        """Stop the bot gracefully"""
        try:
            logger.info("⏹️ Stopping bot...")
            await self.bot.close_session()
            logger.info("✅ Bot stopped successfully")
        except Exception as e:
            logger.error(f"❌ Error stopping bot: {e}")

# ===============================
# Main Execution
# ===============================

async def main():
    """Main function to run the bot"""
    bot_instance = None
    try:
        # Check if token is provided
        if not API_TOKEN or API_TOKEN == "YOUR_BOT_TOKEN_HERE":
            logger.error("❌ Please provide a valid bot token in API_TOKEN")
            return
        
        # Create bot instance
        bot_instance = AdvancedDesignBot(API_TOKEN)
        
        # Start the bot
        await bot_instance.start()
        
    except KeyboardInterrupt:
        logger.info("⏹️ Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
    finally:
        if bot_instance:
            await bot_instance.stop()

# ===============================
# Entry Point
# ===============================

if __name__ == "__main__":
    """
    Entry point for the Advanced Telegram Design Bot
    
    Before running:
    1. Replace API_TOKEN with your actual bot token
    2. Create templates/ directory
    3. Add your background images to templates/
    4. Run: python bot.py
    """
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")