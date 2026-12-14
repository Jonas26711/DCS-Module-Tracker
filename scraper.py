import json
import os
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup

DATA_FILE = "data.json"
STEAM_DOMAIN = "https://steampowered.com"
ED_DOMAIN = "https://digitalcombatsimulator.com"

MODULES = [
    {
        "id": "fa18c",
        "name": "DCS: F/A-18C Hornet",
        "category": "Flugzeuge",
        "steam_id": "411950",
        "ed_path": "/en/shop/modules/hornet/",
        "fallback_ed_eur": 73.99
    },
    {
        "id": "f16c",
        "name": "DCS: F-16C Viper",
        "category": "Flugzeuge",
        "steam_id": "1090850",
        "ed_path": "/en/shop/modules/viper/",
        "fallback_ed_eur": 73.99
    },
    {
        "id": "ah64d",
        "name": "DCS: AH-64D Apache",
        "category": "Helikopter",
        "steam_id": "1770580",
        "ed_path": "/en/shop/modules/ah-64d/",
        "fallback_ed_eur": 73.99
    },
    {
        "id": "f14",
        "name": "DCS: F-14 Tomcat",
        "category": "Flugzeuge",
        "steam_id": "411893",
        "ed_path": "/en/shop/modules/tomcat/",
        "fallback_ed_eur": 73.99
    },
    {
        "id": "f4e",
        "name": "DCS: F-4E Phantom II",
        "category": "Flugzeuge",
        "steam_id": "2569580",
        "ed_path": "/en/shop/modules/phantom/",
        "fallback_ed_eur": 73.99
    },
    {
        "id": "syria",
        "name": "DCS: Syria Map",
        "category": "Karten",
        "steam_id": "1120300",
        "ed_path": "/en/shop/terrains/syria_terrain/",
        "fallback_ed_eur": 55.49
    },
    {
        "id": "supercarrier",
        "name": "DCS: Supercarrier",
        "category": "Erweiterungen",
        "steam_id": "1120301",
        "ed_path": "/en/shop/modules/supercarrier/",
        "fallback_ed_eur": 45.99
    },
    {
        "id": "mi24p",
        "name": "DCS: Mi-24P Hind",
        "category": "Helikopter",
        "steam_id": "1514530",
        "ed_path": "/en/shop/modules/hind/",
        "fallback_ed_eur": 64.99
    },
    {
        "id": "persiangulf",
        "name": "DCS: Persian Gulf Map",
        "category": "Karten",
        "steam_id": "411951",
        "ed_path": "/en/shop/terrains/persiangulf_terrain/",
        "fallback_ed_eur": 45.99
    }
]

def load_existing():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return {item["id"]: item for item in json.load(f)}
    return {}

def fetch_steam_data(app_id):
    api_url = f"{STEAM_DOMAIN}/api/appdetails?appids={app_id}&cc=de&l=german"
    shop_url = f"{STEAM_DOMAIN}/app/{app_id}/"
    try:
        res = requests.get(api_url, timeout=10).json()
        if res and res.get(app_id, {}).get("success"):
            data = res[app_id]["data"]
            price_info = data.get("price_overview", {})
            return {
                "price": price_info.get("final", 0) / 100.0,
                "original_price": price_info.get("initial", 0) / 100.0,
                "image": data.get("header_image", ""),
                "url": shop_url
            }
    except Exception as e:
        print(f"Steam Fehler {app_id}: {e}")
    return None

def fetch_ed_price(ed_url, fallback_price):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(ed_url, headers=headers, timeout=10)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, "html.parser")
            price_tags = soup.find_all(string=re.compile(r"\$\d+\.\d{2}"))
            prices = []
            for tag in price_tags:
                match = re.search(r"\$(\d+\.\d{2})", tag)
                if match:
                    val = float(match.group(1))
                    if 10.0 < val < 150.0:
                        prices.append(val)
            if prices:
                return round(min(prices) * 0.92, 2)
    except Exception as e:
        print(f"ED Fehler {ed_url}: {e}")
    return fallback_price

def main():
    existing = load_existing()
    today = datetime.now().strftime("%d.%m.%Y")
    output = []

    for mod in MODULES:
        ed_full_url = ED_DOMAIN + mod["ed_path"]
        steam = fetch_steam_data(mod["steam_id"])
        ed_price = fetch_ed_price(ed_full_url, mod["fallback_ed_eur"])

        steam_price = steam["price"] if steam and steam["price"] > 0 else mod["fallback_ed_eur"]
        original_price = steam["original_price"] if steam and steam["original_price"] > 0 else steam_price
        image_url = steam["image"] if steam else ""
        steam_url = steam["url"] if steam else f"{STEAM_DOMAIN}/app/{mod['steam_id']}/"

        if steam_price <= ed_price:
            best_price = steam_price
            best_shop = "Steam"
            best_url = steam_url
        else:
            best_price = ed_price
            best_shop = "Eagle Dynamics"
            best_url = ed_full_url

        discount_percent = round(((original_price - best_price) / original_price) * 100) if original_price > best_price else 0

        mod_id = mod["id"]
        old_history = existing.get(mod_id, {}).get("history", [])
        if not old_history:
            old_history = [
                {"date": "Start-Ref.", "steam": original_price, "ed": mod["fallback_ed_eur"]}
            ]

        if old_history[-1]["date"] == today:
            old_history[-1] = {"date": today, "steam": steam_price, "ed": ed_price}
        else:
            old_history.append({"date": today, "steam": steam_price, "ed": ed_price})

        output.append({
            "id": mod_id,
            "name": mod["name"],
            "category": mod["category"],
            "image": image_url,
            "steamPrice": steam_price,
            "edPrice": ed_price,
            "originalPrice": original_price,
            "bestPrice": best_price,
            "bestShop": best_shop,
            "bestUrl": best_url,
            "steamUrl": steam_url,
            "edUrl": ed_full_url,
            "discountPercent": discount_percent,
            "lastUpdated": today,
            "history": old_history[-15:]
        })

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
