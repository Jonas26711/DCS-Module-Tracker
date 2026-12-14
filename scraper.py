import json
import os
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup

DATA_FILE = "data.json"
STEAM_BASE = "https://store." + "steampowered.com"
ED_BASE = "https://www." + "digitalcombatsimulator.com"

# Optional: Trage hier deinen eigenen geheimen ntfy.sh Kanalnamen ein (z.B. "jonas-dcs-alarm-99")
# und abonniere ihn in der kostenlosen "ntfy" App auf dem iPad/iPhone für echte Push-Nachrichten bei Sales!
NTFY_TOPIC = ""

MODULES = [
    # --- FLUGZEUGE (PLANES) ---
    {"id": "fa18c", "name": "DCS: F/A-18C Hornet", "category": "Flugzeuge", "ed_path": "/en/shop/modules/hornet/", "ed_usd": 79.99, "keywords": ["f/a-18c"]},
    {"id": "f16c", "name": "DCS: F-16C Viper", "category": "Flugzeuge", "ed_path": "/en/shop/modules/viper/", "ed_usd": 79.99, "keywords": ["f-16c"]},
    {"id": "f14", "name": "DCS: F-14 Tomcat", "category": "Flugzeuge", "ed_path": "/en/shop/modules/tomcat/", "ed_usd": 79.99, "keywords": ["f-14"]},
    {"id": "f4e", "name": "DCS: F-4E Phantom II", "category": "Flugzeuge", "ed_path": "/en/shop/modules/phantom/", "ed_usd": 79.99, "keywords": ["f-4e"]},
    {"id": "a10c2", "name": "DCS: A-10C II Tank Killer", "category": "Flugzeuge", "ed_path": "/en/shop/modules/tank_killer/", "ed_usd": 79.99, "keywords": ["a-10c ii"]},
    {"id": "f15e", "name": "DCS: F-15E Strike Eagle", "category": "Flugzeuge", "ed_path": "/en/shop/modules/f-15e/", "ed_usd": 79.99, "keywords": ["f-15e"]},
    {"id": "jf17", "name": "DCS: JF-17 Thunder", "category": "Flugzeuge", "ed_path": "/en/shop/modules/jf-17/", "ed_usd": 79.99, "keywords": ["jf-17"]},
    {"id": "m2000c", "name": "DCS: M-2000C", "category": "Flugzeuge", "ed_path": "/en/shop/modules/m2000c/", "ed_usd": 59.99, "keywords": ["m-2000c"]},
    {"id": "av8b", "name": "DCS: AV-8B Night Attack V/STOL", "category": "Flugzeuge", "ed_path": "/en/shop/modules/av8bna/", "ed_usd": 69.99, "keywords": ["av-8b"]},
    {"id": "ajs37", "name": "DCS: AJS-37 Viggen", "category": "Flugzeuge", "ed_path": "/en/shop/modules/viggen/", "ed_usd": 59.99, "keywords": ["ajs-37"]},
    {"id": "mig21", "name": "DCS: MiG-21bis", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mig21bis/", "ed_usd": 49.99, "keywords": ["mig-21bis"]},
    {"id": "f5e", "name": "DCS: F-5E Tiger II", "category": "Flugzeuge", "ed_path": "/en/shop/modules/f-5e/", "ed_usd": 59.99, "keywords": ["f-5e"]},
    {"id": "f86f", "name": "DCS: F-86F Sabre", "category": "Flugzeuge", "ed_path": "/en/shop/modules/sabre/", "ed_usd": 49.99, "keywords": ["f-86f"]},
    {"id": "mig15", "name": "DCS: MiG-15bis", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mig15bis/", "ed_usd": 49.99, "keywords": ["mig-15bis"]},
    {"id": "mig19p", "name": "DCS: MiG-19P Farmer", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mig19p/", "ed_usd": 49.99, "keywords": ["mig-19p"]},
    {"id": "miragef1", "name": "DCS: Mirage F1", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mirage-f1/", "ed_usd": 79.99, "keywords": ["mirage f1"]},
    {"id": "mb339", "name": "DCS: MB-339A/PAN", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mb-339/", "ed_usd": 59.99, "keywords": ["mb-339"]},
    {"id": "l39", "name": "DCS: L-39 Albatros", "category": "Flugzeuge", "ed_path": "/en/shop/modules/albatros/", "ed_usd": 49.99, "keywords": ["l-39"]},
    {"id": "p51d", "name": "DCS: P-51D Mustang", "category": "Flugzeuge", "ed_path": "/en/shop/modules/dcs_p51d_mustang/", "ed_usd": 29.99, "keywords": ["p-51d"]},
    {"id": "spitfire", "name": "DCS: Spitfire LF Mk. IX", "category": "Flugzeuge", "ed_path": "/en/shop/modules/spitfire/", "ed_usd": 49.99, "keywords": ["spitfire"]},
    {"id": "bf109", "name": "DCS: Bf 109 K-4 Kurfürst", "category": "Flugzeuge", "ed_path": "/en/shop/modules/kurfurst/", "ed_usd": 49.99, "keywords": ["bf 109"]},
    {"id": "fw190d9", "name": "DCS: Fw 190 D-9 Dora", "category": "Flugzeuge", "ed_path": "/en/shop/modules/dora/", "ed_usd": 49.99, "keywords": ["fw 190 d-9"]},
    {"id": "mosquito", "name": "DCS: Mosquito FB VI", "category": "Flugzeuge", "ed_path": "/en/shop/modules/mosquito/", "ed_usd": 59.99, "keywords": ["mosquito"]},
    {"id": "p47d", "name": "DCS: P-47D Thunderbolt", "category": "Flugzeuge", "ed_path": "/en/shop/modules/thunderbolt/", "ed_usd": 49.99, "keywords": ["p-47d"]},

    # --- HELIKOPTER (HELIS) ---
    {"id": "ah64d", "name": "DCS: AH-64D Apache", "category": "Helikopter", "ed_path": "/en/shop/modules/ah-64d/", "ed_usd": 59.99, "keywords": ["ah-64d"]},
    {"id": "mi24p", "name": "DCS: Mi-24P Hind", "category": "Helikopter", "ed_path": "/en/shop/modules/hind/", "ed_usd": 69.99, "keywords": ["mi-24p"]},
    {"id": "ka50_3", "name": "DCS: Black Shark 3 (Ka-50)", "category": "Helikopter", "ed_path": "/en/shop/modules/black_shark_3/", "ed_usd": 69.99, "keywords": ["black shark 3"]},
    {"id": "uh1h", "name": "DCS: UH-1H Huey", "category": "Helikopter", "ed_path": "/en/shop/modules/dcs_uh1h_huey/", "ed_usd": 49.99, "keywords": ["uh-1h"]},
    {"id": "mi8", "name": "DCS: Mi-8MTV2 Magnificent Eight", "category": "Helikopter", "ed_path": "/en/shop/modules/dcs_mi8mtv2_magnificent_eight/", "ed_usd": 49.99, "keywords": ["mi-8mtv2"]},
    {"id": "sa342", "name": "DCS: SA342 Gazelle", "category": "Helikopter", "ed_path": "/en/shop/modules/gazelle/", "ed_usd": 49.99, "keywords": ["sa342"]},
    {"id": "oh58d", "name": "DCS: OH-58D Kiowa Warrior", "category": "Helikopter", "ed_path": "/en/shop/modules/kiowa/", "ed_usd": 69.99, "keywords": ["oh-58d"]},
    {"id": "ch47f", "name": "DCS: CH-47F Chinook", "category": "Helikopter", "ed_path": "/en/shop/modules/chinook/", "ed_usd": 69.99, "keywords": ["ch-47f"]},

    # --- KARTEN (MAPS) ---
    {"id": "syria", "name": "DCS: Syria Map", "category": "Karten", "ed_path": "/en/shop/terrains/syria_terrain/", "ed_usd": 59.99, "keywords": ["syria"]},
    {"id": "persiangulf", "name": "DCS: Persian Gulf Map", "category": "Karten", "ed_path": "/en/shop/terrains/persiangulf_terrain/", "ed_usd": 49.99, "keywords": ["persian gulf"]},
    {"id": "nevada", "name": "DCS: NEVADA Test and Training Range", "category": "Karten", "ed_path": "/en/shop/terrains/nttr_terrain/", "ed_usd": 49.99, "keywords": ["nevada"]},
    {"id": "channel", "name": "DCS: The Channel Map", "category": "Karten", "ed_path": "/en/shop/terrains/the_channel_terrain/", "ed_usd": 49.99, "keywords": ["the channel"]},
    {"id": "normandy2", "name": "DCS: Normandy 2.0 Map", "category": "Karten", "ed_path": "/en/shop/terrains/normandy_2_terrain/", "ed_usd": 59.99, "keywords": ["normandy 2"]},
    {"id": "southatlantic", "name": "DCS: South Atlantic Map", "category": "Karten", "ed_path": "/en/shop/terrains/south_atlantic_terrain/", "ed_usd": 69.99, "keywords": ["south atlantic"]},
    {"id": "sinai", "name": "DCS: Sinai Map", "category": "Karten", "ed_path": "/en/shop/terrains/sinai_terrain/", "ed_usd": 49.99, "keywords": ["sinai"]},
    {"id": "kola", "name": "DCS: Kola Map", "category": "Karten", "ed_path": "/en/shop/terrains/kola_terrain/", "ed_usd": 69.99, "keywords": ["kola"]},
    {"id": "afghanistan", "name": "DCS: Afghanistan Map", "category": "Karten", "ed_path": "/en/shop/terrains/afghanistan_terrain/", "ed_usd": 69.99, "keywords": ["afghanistan"]},
    {"id": "iraq", "name": "DCS: Iraq Map", "category": "Karten", "ed_path": "/en/shop/terrains/iraq_terrain/", "ed_usd": 69.99, "keywords": ["iraq"]}
]
def load_existing():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return {item["id"]: item for item in json.load(f)}
    return {}

def get_usd_to_eur_rate():
    try:
        res = requests.get("https://open." + "https://er-api.com", timeout=6).json()
        return float(res["rates"]["EUR"])
    except Exception:
        return 0.92

def parse_euro_string(text, pick_first=False):
    if not text:
        return 0.0
    matches = re.findall(r"(\d+)[,.](\d{2})\s*€", text)
    if matches:
        euros, cents = matches[0] if pick_first else matches[-1]
        return float(f"{euros}.{cents}")
    return 0.0

def fetch_steam_search_catalog():
    catalog = {}
    headers = {"User-Agent": "Mozilla/5.0"}
    for start in range(0, 200, 100):
        url = f"{STEAM_BASE}/search/results/?query&start={start}&count=100&term=DCS%3A&category1=21&cc=de&l=german&infinite=1"
        try:
            res = requests.get(url, headers=headers, timeout=12).json()
            html = res.get("results_html", "")
            soup = BeautifulSoup(html, "html.parser")
            for row in soup.find_all("a", class_="search_result_row"):
                title_el = row.find("span", class_="title")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                title_lower = title.lower()
                if "campaign" in title_lower or "kampagne" in title_lower:
                    continue

                app_id = row.get("data-ds-appid", "").split(",")[0]
                price_el = row.find("div", class_="search_price_discount_combined")
                price_text = price_el.get_text(" ", strip=True) if price_el else ""

                final_price = parse_euro_string(price_text, pick_first=False)
                orig_price = parse_euro_string(price_text, pick_first=True)
                header_img = f"https://shared.akamai." + f"https://steamstatic.com{app_id}/header.jpg" if app_id else ""

                catalog[title_lower] = {
                    "app_id": app_id,
                    "title": title,
                    "price": final_price,
                    "original_price": orig_price if orig_price > 0 else final_price,
                    "image": header_img,
                    "url": f"{STEAM_BASE}/app/{app_id}/" if app_id else ""
                }
        except Exception as e:
            print(f"Steam Search Fehler (start={start}): {e}")
    return catalog

def match_steam_item(keywords, catalog):
    for title_lower, info in catalog.items():
        if all(kw in title_lower for kw in keywords):
            return info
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
                ed_image = img_src if img_src.startswith("http") else ED_BASE + img_src

            top_section = soup.find("div", class_=re.compile(r"product|buy|price|detail", re.I))
            search_area = top_section.get_text(" ", strip=True) if top_section else soup.get_text(" ", strip=True)[:2500]
            matches = re.findall(r"\$(\d+\.\d{2})", search_area)
            valid_prices = [float(m) for m in matches if 9.0 <= float(m) <= default_usd + 1.0]
            if valid_prices:
                price_usd = min(valid_prices)
    except Exception as e:
        print(f"ED Fehler {ed_url}: {e}")

    return round(price_usd * usd_eur_rate, 2), ed_image

def send_push_notification(sale_hits):
    if not NTFY_TOPIC or not sale_hits:
        return
    try:
        msg = "Aktuelle DCS Angebote:\n" + "\n".join(sale_hits[:8])
        requests.post(
            f"https://ntfy.sh{NTFY_TOPIC}",
            data=msg.encode("utf-8"),
            headers={"Title": "DCS Sale Radar aktiv!", "Tags": "airplane,moneybag"},
            timeout=6
        )
    except Exception as e:
        print(f"Push Fehler: {e}")

def main():
    existing = load_existing()
    today = datetime.now().strftime("%d.%m.%Y")
    usd_eur = get_usd_to_eur_rate()
    steam_catalog = fetch_steam_search_catalog()
    output = []
    sale_hits = []

    for mod in MODULES:
        ed_full_url = ED_BASE + mod["ed_path"]
        steam = match_steam_item(mod["keywords"], steam_catalog)
        ed_price, ed_image = fetch_ed_details(ed_full_url, mod["ed_usd"], usd_eur)

        steam_price = steam["price"] if steam and steam["price"] > 0 else ed_price
        original_price = steam["original_price"] if steam and steam["original_price"] > 0 else max(steam_price, ed_price)

        steam_img = steam["image"] if steam else ""
        final_image = steam_img if steam_img else ed_image
        steam_url = steam["url"] if steam and steam["url"] else f"{STEAM_BASE}/search/?term={requests.utils.quote(mod['name'])}"

        if steam_price <= ed_price:
            best_price = steam_price
            best_shop = "Steam"
            best_url = steam_url
        else:
            best_price = ed_price
            best_shop = "Eagle Dynamics"
            best_url = ed_full_url

        discount_percent = round(((original_price - best_price) / original_price) * 100) if original_price > best_price else 0
        if discount_percent > 0:
            sale_hits.append(f"- {mod['name']}: {best_price:.2f} € (-{discount_percent}%)")

        mod_id = mod["id"]
        prev_item = existing.get(mod_id, {})
        old_history = prev_item.get("history", [])
        if not old_history:
            old_history = [{"date": "Start-Ref.", "steam": original_price, "ed": ed_price}]

        if old_history[-1]["date"] == today:
            old_history[-1] = {"date": today, "steam": steam_price, "ed": ed_price}
        else:
            old_history.append({"date": today, "steam": steam_price, "ed": ed_price})

        # Allzeit-Tief & Durchschnitt berechnen
        prev_atl = prev_item.get("allTimeLow", best_price)
        all_time_low = round(min(prev_atl, best_price), 2)
        hist_min_values = [min(h["steam"], h["ed"]) for h in old_history[-30:]]
        avg_price = round(sum(hist_min_values) / len(hist_min_values), 2)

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
            "allTimeLow": all_time_low,
            "avgPrice": avg_price,
            "lastUpdated": today,
            "history": old_history[-30:]
        })

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    send_push_notification(sale_hits)

if __name__ == "__main__":
    main()
