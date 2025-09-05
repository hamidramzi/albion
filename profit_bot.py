import requests
from telegram.ext import Updater, CommandHandler

# ⬅️ توکن ربات خودت رو جایگزین کن
TOKEN = "8254353702:AAGyEyyBahiObFr4srgUkmfQtMrFcY37H0Y"

# آیتم‌ها (می‌تونی بیشتر هم اضافه کنی)
ITEMS = [
    "T4_ORE", "T5_ORE", "T6_ORE", "T7_ORE", "T8_ORE",
    "T4_WOOD", "T5_WOOD", "T6_WOOD", "T7_WOOD", "T8_WOOD",
    "T4_HIDE", "T5_HIDE", "T6_HIDE", "T7_HIDE", "T8_HIDE",
    "T4_FIBER", "T5_FIBER", "T6_FIBER", "T7_FIBER", "T8_FIBER",
    "T4_ROCK", "T5_ROCK", "T6_ROCK", "T7_ROCK", "T8_ROCK"
]

# همه شهرهای سلطنتی
CITIES = ["Thetford", "Fort Sterling", "Lymhurst", "Martlock", "Bridgewatch", "Caerleon"]

def get_prices(item_id):
    url = f"https://www.albion-online-data.com/api/v2/stats/prices/{item_id}?locations={','.join(CITIES)}"
    r = requests.get(url)
    return r.json()

def check_profit(update, context):
    results = []
    for item in ITEMS:
        data = get_prices(item)

        # همه شهرها رو بررسی کن
        city_prices = {entry["city"]: entry["sell_price_min"] for entry in data if entry["sell_price_min"] > 0}

        for city_buy in city_prices:
            for city_sell in city_prices:
                if city_buy != city_sell:
                    buy_price = city_prices[city_buy]
                    sell_price = city_prices[city_sell]
                    profit = sell_price - buy_price
                    percent = (profit / buy_price) * 100 if buy_price > 0 else 0

                    if percent > 15 and profit > 500:  # فیلتر: بالای 15% و حداقل 500 سود
                        results.append((item, city_buy, buy_price, city_sell, sell_price, round(percent, 2)))

    if results:
        msg = "📊 آیتم‌های پر سود بین شهرها:\n\n"
        for item, buy_city, buy, sell_city, sell, percent in sorted(results, key=lambda x: x[5], reverse=True)[:15]:
            msg += f"{item} | بخر از {buy_city} ({buy}) → بفروش در {sell_city} ({sell}) | سود: {percent}%\n"
    else:
        msg = "❌ آیتم پر سودی پیدا نشد."

    update.message.reply_text(msg)

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("profit", check_profit))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
