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
    # --- FLUGZEUGE ---
    {"id": "fa18c", "name": "DCS: F/A-18C Hornet", "category": "Flugzeuge", "steam_id": "411950", "ed_path": "/en/shop/modules/hornet/", "ed_usd": 79.99},
    {"id": "f16c", "name": "DCS: F-16C Viper", "category": "Flugzeuge", "steam_id": "1090850", "ed_path": "/en/shop/modules/viper/", "ed_usd": 79.99},
    {"id": "f14", "name": "DCS: F-14 Tomcat", "category": "Flugzeuge", "steam_id": "411893", "ed_path": "/en/shop/modules/tomcat/", "ed_usd": 79.99},
    {"id": "f4e", "name": "DCS: F-4E Phantom II", "category": "Flugzeuge", "steam_id": "2385930", "ed_path": "/en/shop/modules/phantom/", "ed_usd": 79.99},
    {"id": "a10c2", "name": "DCS: A-10C II Tank Killer", "category": "Flugzeuge", "steam_id": "1431060", "ed_path": "/en/shop/modules/tank_killer/", "ed_usd": 79.99},
    {"id": "f15e", "name": "DCS: F-15E Strike Eagle", "category": "Flugzeuge", "steam_id": "2139870", "ed_path": "/en/shop/modules/f-15e/", "ed_usd": 79.99},
    {"id": "jf17", "name": "DCS: JF-17 Thunder", "category": "Flugzeuge", "steam_id": "1152060", "ed_path": "/en/shop/modules/jf-17/", "ed_usd": 79.99},
    {"id": "m2000c", "name": "DCS: M-2000C", "category": "Flugzeuge", "steam_id": "411891", "ed_path": "/en/shop/modules/m2000c/", "ed_usd": 59.99},
    {"id": "av8b", "name": "DCS: AV-8B Night Attack V/STOL", "category": "Flugzeuge", "steam_id": "717240", "ed_path": "/en/shop/modules/av8bna/", "ed_usd": 69.99},
    {"id": "ajs37", "name": "DCS: AJS-37 Viggen", "category": "Flugzeuge", "steam_id": "518220", "ed_path": "/en/shop/modules/viggen/", "ed_usd": 59.99},
    {"id": "mig21", "name": "DCS: MiG-21bis", "category": "Flugzeuge", "steam_id": "316964", "ed_path": "/en/shop/modules/mig21bis/", "ed_usd": 49.99},
    {"id": "f5e", "name": "DCS: F-5E Tiger II", "category": "Flugzeuge", "steam_id": "411892", "ed_path": "/en/shop/modules/f-5e/", "ed_usd": 59.99},
    {"id": "f86f", "name": "DCS: F-86F Sabre", "category": "Flugzeuge", "steam_id": "316960", "ed_path": "/en/shop/modules/sabre/", "ed_usd": 49.99},
    {"id": "mig15", "name": "DCS: MiG-15bis", "category": "Flugzeuge", "steam_id": "351920", "ed_path": "/en/shop/modules/mig15bis/", "ed_usd": 49.99},
    {"id": "mig19p", "name": "DCS: MiG-19P Farmer", "category": "Flugzeuge", "steam_id": "957110", "ed_path": "/en/shop/modules/mig19p/", "ed_usd": 49.99},
    {"id": "miragef1", "name": "DCS: Mirage F1", "category": "Flugzeuge", "steam_id": "1958220", "ed_path": "/en/shop/modules/mirage-f1/", "ed_usd": 79.99},
    {"id": "mb339", "name": "DCS: MB-339A/PAN", "category": "Flugzeuge", "steam_id": "2010530", "ed_path": "/en/shop/modules/mb-339/", "ed_usd": 59.99},
    {"id": "l39", "name": "DCS: L-39 Albatros", "category": "Flugzeuge", "steam_id": "388180", "ed_path": "/en/shop/modules/albatros/", "ed_usd": 49.99},
    {"id": "p51d", "name": "DCS: P-51D Mustang", "category": "Flugzeuge", "steam_id": "223770", "ed_path": "/en/shop/modules/dcs_p51d_mustang/", "ed_usd": 29.99},
    {"id": "spitfire", "name": "DCS: Spitfire LF Mk. IX", "category": "Flugzeuge", "steam_id": "518221", "ed_path": "/en/shop/modules/spitfire/", "ed_usd": 49.99},
    {"id": "bf109", "name": "DCS: Bf 109 K-4 Kurfürst", "category": "Flugzeuge", "steam_id": "316963", "ed_path": "/en/shop/modules/kurfurst/", "ed_usd": 49.99},
    {"id": "fw190d9", "name": "DCS: Fw 190 D-9 Dora", "category": "Flugzeuge", "steam_id": "316961", "ed_path": "/en/shop/modules/dora/", "ed_usd": 49.99},
    {"id": "mosquito", "name": "DCS: Mosquito FB VI", "category": "Flugzeuge", "steam_id": "1664030", "ed_path": "/en/shop/modules/mosquito/", "ed_usd": 59.99},
    {"id": "p47d", "name": "DCS: P-47D Thunderbolt", "category": "Flugzeuge", "steam_id": "1267970", "ed_path": "/en/shop/modules/thunderbolt/", "ed_usd": 49.99},

    # --- HELIKOPTER ---
    {"id": "ah64d", "name": "DCS: AH-64D Apache", "category": "Helikopter", "steam_id": "1770580", "ed_path": "/en/shop/modules/ah-64d/", "ed_usd": 79.99},
    {"id": "mi24p", "name": "DCS: Mi-24P Hind", "category": "Helikopter", "steam_id": "1514530", "ed_path": "/en/shop/modules/hind/", "ed_usd": 69.99},
    {"id": "ka50_3", "name": "DCS: Black Shark 3 (Ka-50)", "category": "Helikopter", "steam_id": "2228430", "ed_path": "/en/shop/modules/black_shark_3/", "ed_usd": 69.99},
    {"id": "uh1h", "name": "DCS: UH-1H Huey", "category": "Helikopter", "steam_id": "240500", "ed_path": "/en/shop/modules/dcs_uh1h_huey/", "ed_usd": 49.99},
    {"id": "mi8", "name": "DCS: Mi-8MTV2 Magnificent Eight", "category": "Helikopter", "steam_id": "249320", "ed_path": "/en/shop/modules/dcs_mi8mtv2_magnificent_eight/", "ed_usd": 49.99},
    {"id": "sa342", "name": "DCS: SA342 Gazelle", "category": "Helikopter", "steam_id": "411890", "ed_path": "/en/shop/modules/gazelle/", "ed_usd": 49.99},
    {"id": "oh58d", "name": "DCS: OH-58D Kiowa Warrior", "category": "Helikopter", "steam_id": "2758520", "ed_path": "/en/shop/modules/kiowa/", "ed_usd": 69.99},
    {"id": "ch47f", "name": "DCS: CH-47F Chinook", "category": "Helikopter", "steam_id": "2937010", "ed_path": "/en/shop/modules/chinook/", "ed_usd": 69.99},

    # --- KARTEN ---
    {"id": "syria", "name": "DCS: Syria Map", "category": "Karten", "steam_id": "1120300", "ed_path": "/en/shop/terrains/syria_terrain/", "ed_usd": 59.99},
    {"id": "persiangulf", "name": "DCS: Persian Gulf Map", "category": "Karten", "steam_id": "411951", "ed_path": "/en/shop/terrains/persiangulf_terrain/", "ed_usd": 49.99},
    {"id": "nevada", "name": "DCS: NEVADA Test and Training Range", "category": "Karten", "steam_id": "411894", "ed_path": "/en/shop/terrains/nttr_terrain/", "ed_usd": 49.99},
    {"id": "channel", "name": "DCS: The Channel Map", "category": "Karten", "steam_id": "1120301", "ed_path": "/en/shop/terrains/the_channel_terrain/", "ed_usd": 49.99},
    {"id": "normandy2", "name": "DCS: Normandy 2.0 Map", "category": "Karten", "steam_id": "2244970", "ed_path": "/en/shop/terrains/normandy_2_terrain/", "ed_usd": 59.99},
    {"id": "southatlantic", "name": "DCS: South Atlantic Map", "category": "Karten", "steam_id": "1889660", "ed_path": "/en/shop/terrains/south_atlantic_terrain/", "ed_usd": 69.99},
    {"id": "sinai", "name": "DCS: Sinai Map", "category": "Karten", "steam_id": "2375020", "ed_path": "/en/shop/terrains/sinai_terrain/", "ed_usd": 49.99},
    {"id": "kola", "name": "DCS: Kola Map", "category": "Karten", "steam_id": "2845230", "ed_path": "/en/shop/terrains/kola_terrain/", "ed_usd": 69.99},
    {"id": "afghanistan", "name": "DCS: Afghanistan Map", "category": "Karten", "steam_id": "2937020", "ed_path": "/en/shop/terrains/afghanistan_terrain/", "ed_usd": 69.99},
    {"id": "iraq", "name": "DCS: Iraq Map", "category": "Karten", "steam_id": "3209870", "ed_path": "/en/shop/terrains/iraq_terrain/", "ed_usd": 69.99},

    # --- ERWEITERUNGEN ---
    {"id": "supercarrier", "name": "DCS: Supercarrier", "category": "Erweiterungen", "steam_id": "1120302", "ed_path": "/en/shop/modules/supercarrier/", "ed_usd": 49.99},
    {"id": "combinedarms", "name": "DCS: Combined Arms", "category": "Erweiterungen", "steam_id": "223750", "ed_path": "/en/shop/modules/dcs_combined_arms/", "ed_usd": 39.99},
    {"id": "ww2assets", "name": "DCS: World War II Assets Pack", "category": "Erweiterungen", "steam_id": "628700", "ed_path": "/en/shop/modules/wwii_assets_pack/", "ed_usd": 29.99},
    {"id": "ns430", "name": "DCS: NS 430 Navigation System", "category": "Erweiterungen", "steam_id": "717241", "ed_path": "/en/shop/modules/ns430/", "ed_usd": 14.99},
    {"id": "fc2024", "name": "DCS: Flaming Cliffs 2024", "category": "Erweiterungen", "steam_id": "2937030", "ed_path": "/en/shop/modules/flaming_cliffs_2024/", "ed_usd": 59.99}
]
def load_existing():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return {item["id"]: item for item in json.load(f)}
    return {}

def get_usd_to_eur_rate():
    try:
        res = requests.get("https://er-api.com", timeout=6).json()
        return float(res["rates"]["EUR"])
    except Exception:
        return 0.92

def fetch_steam_data(app_id):
    api_url = f"{STEAM_DOMAIN}/api/appdetails?appids={app_id}&cc=de&l=german"
    shop_url = f"{STEAM_DOMAIN}/app/{app_id}/"
    try:
        res = requests.get(api_url, timeout=10).json()
        if res and res.get(app_id, {}).get("success"):
            data = res[app_id]["data"]
            title = data.get("name", "")
            # Sicherheits-Check: Nur übernehmen, wenn es wirklich zu DCS gehört!
            if "DCS" not in title.upper() and data.get("fullgame", {}).get("appid") != "223750":
                return None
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

def fetch_ed_details(ed_url, default_usd, usd_eur_rate):
    price_usd = default_usd
    ed_image = ""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(ed_url, headers=headers, timeout=10)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, "html.parser")
            og_img = soup.find("meta", property="og:image")
            if og_img and og_img.get("content"):
                img_src = og_img["content"]
                ed_image = img_src if img_src.startswith("http") else ED_DOMAIN + img_src
            if not ed_image:
                for img in soup.find_all("img", src=True):
                    if "/upload/iblock/" in img["src"]:
                        ed_image = img["src"] if img["src"].startswith("http") else ED_DOMAIN + img["src"]
                        break

            top_section = soup.find("div", class_=re.compile(r"product|buy|price|detail", re.I))
            search_area = top_section.get_text(" ", strip=True) if top_section else soup.get_text(" ", strip=True)[:2500]
            matches = re.findall(r"\$(\d+\.\d{2})", search_area)
            valid_prices = [float(m) for m in matches if 9.0 <= float(m) <= default_usd + 1.0]
            if valid_prices:
                price_usd = min(valid_prices)
    except Exception as e:
        print(f"ED Fehler {ed_url}: {e}")

    return round(price_usd * usd_eur_rate, 2), ed_image

def main():
    existing = load_existing()
    today = datetime.now().strftime("%d.%m.%Y")
    usd_eur = get_usd_to_eur_rate()
    output = []

    for mod in MODULES:
        ed_full_url = ED_DOMAIN + mod["ed_path"]
        steam = fetch_steam_data(mod["steam_id"])
        ed_price, ed_image = fetch_ed_details(ed_full_url, mod["ed_usd"], usd_eur)

        fallback_eur = round(mod["ed_usd"] * usd_eur, 2)
        steam_price = steam["price"] if steam and steam["price"] > 0 else fallback_eur
        original_price = steam["original_price"] if steam and steam["original_price"] > 0 else max(steam_price, fallback_eur)

        steam_img = steam["image"] if steam else ""
        final_image = steam_img if steam_img else ed_image
        steam_url = steam["url"] if steam else f"{STEAM_DOMAIN}/search/?term={requests.utils.quote(mod['name'])}"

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
            old_history = [{"date": "Start-Ref.", "steam": original_price, "ed": fallback_eur}]

        if old_history[-1]["date"] == today:
            old_history[-1] = {"date": today, "steam": steam_price, "ed": ed_price}
        else:
            old_history.append({"date": today, "steam": steam_price, "ed": ed_price})

        output.append({
            "id": mod_id,
            "name": mod["name"],
            "category": mod["category"],
            "image": final_image,
            "fallbackImage": ed_image,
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
