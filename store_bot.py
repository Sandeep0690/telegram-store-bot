from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = "8184464789:AAGU1gFfdhazNnpgK-jtiFObrzzAZd93emA"

# Sample Products
products = {
    1: {
        "name": "Gaming Mouse",
        "price": 999,
        "description": "RGB Gaming Mouse"
    },
    2: {
        "name": "Mechanical Keyboard",
        "price": 2999,
        "description": "Blue Switch Keyboard"
    },
    3: {
        "name": "Gaming Headset",
        "price": 1999,
        "description": "7.1 Surround Headset"
    },
}

# User carts
carts = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🛒 View Products", callback_data="products")],
        [InlineKeyboardButton("📦 View Cart", callback_data="cart")],
        [InlineKeyboardButton("💳 Checkout", callback_data="checkout")],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🔥 Welcome to Gaming Store Bot 🔥\nChoose an option:",
        reply_markup=reply_markup,
    )


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in carts:
        carts[user_id] = []

    data = query.data

    if data == "products":
        keyboard = []

        for pid, product in products.items():
            keyboard.append([
                InlineKeyboardButton(
                    f"{product['name']} - ₹{product['price']}",
                    callback_data=f"product_{pid}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton("⬅ Back", callback_data="back")
        ])

        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "🛍 Available Products:",
            reply_markup=reply_markup
        )

    elif data.startswith("product_"):
        pid = int(data.split("_")[1])
        product = products[pid]

        keyboard = [
            [InlineKeyboardButton("➕ Add to Cart", callback_data=f"add_{pid}")],
            [InlineKeyboardButton("⬅ Back", callback_data="products")],
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        text = (
            f"🛒 {product['name']}\n\n"
            f"💰 Price: ₹{product['price']}\n"
            f"📄 {product['description']}"
        )

        await query.edit_message_text(text, reply_markup=reply_markup)

    elif data.startswith("add_"):
        pid = int(data.split("_")[1])
        carts[user_id].append(pid)

        await query.answer("Added to cart ✅", show_alert=True)

    elif data == "cart":
        cart = carts[user_id]

        if not cart:
            await query.edit_message_text("🛒 Your cart is empty")
            return

        total = 0
        text = "🛒 Your Cart:\n\n"

        for pid in cart:
            product = products[pid]
            total += product["price"]
            text += f"• {product['name']} - ₹{product['price']}\n"

        text += f"\n💰 Total: ₹{total}"

        keyboard = [
            [InlineKeyboardButton("💳 Checkout", callback_data="checkout")],
            [InlineKeyboardButton("⬅ Back", callback_data="back")],
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(text, reply_markup=reply_markup)

    elif data == "checkout":
        cart = carts[user_id]

        if not cart:
            await query.edit_message_text("❌ Cart is empty")
            return

        total = 0

        for pid in cart:
            total += products[pid]["price"]

        carts[user_id] = []

        await query.edit_message_text(
            f"✅ Order placed successfully!\n\n"
            f"💰 Amount: ₹{total}\n"
            f"📦 Your order will be processed soon."
        )

    elif data == "back":
        keyboard = [
            [InlineKeyboardButton("🛒 View Products", callback_data="products")],
            [InlineKeyboardButton("📦 View Cart", callback_data="cart")],
            [InlineKeyboardButton("💳 Checkout", callback_data="checkout")],
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "🔥 Welcome to Gaming Store Bot 🔥",
            reply_markup=reply_markup,
        )


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))

print("Bot Running...")
app.run_polling()