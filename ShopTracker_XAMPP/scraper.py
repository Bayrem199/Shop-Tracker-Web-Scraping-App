import sys
sys.stdout.reconfigure(encoding='utf-8')
import re, csv, os
from datetime import datetime
import requests
from bs4 import BeautifulSoup

FICHIER_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultats_prix.csv")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9",
}

def nettoyer_prix(texte):
    if not texte: return None
    texte = texte.replace("\xa0","").replace("\u202f","").replace(" ","")
    texte = texte.replace("DT","").replace("TND","").replace("dt","").replace("€","").replace("EUR","")
    texte = re.sub(r"[^\d,.]","",texte)
    if "," in texte and "." not in texte: texte = texte.replace(",",".")
    elif "," in texte and "." in texte: texte = texte.replace(",","")
    try:
        v = float(texte)
        return v if v > 0 else None
    except: return None

def scraper_liste(url, prix_min, prix_max):
    produits = []
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        if r.status_code != 200: return []
        soup = BeautifulSoup(r.text, "html.parser")
        blocs = (soup.select(".product-miniature") or
                 soup.select(".js-product-miniature") or
                 soup.select("[data-id-product]"))
        for bloc in blocs:
            try:
                nom = "Inconnu"
                for s in [".product-title a",".product-title","h2.product-title","h3.product-title"]:
                    el = bloc.select_one(s)
                    if el and el.get_text(strip=True): nom = el.get_text(strip=True); break
                lien = ""
                el = bloc.select_one(".product-title a, a")
                if el:
                    h = el.get("href","")
                    lien = h if h.startswith("http") else "https://www.tunisianet.com.tn"+h
                prix = None
                for s in [".price",".product-price","span.price",".current-price span","[itemprop='price']"]:
                    for el in bloc.select(s):
                        cls = " ".join(el.get("class",[]))
                        if any(x in cls for x in ["old","regular","crossed"]): continue
                        t = el.get_text(strip=True) or el.get("content","")
                        p = nettoyer_prix(t)
                        if p and p > 1: prix = p; break
                    if prix: break
                note_el = bloc.select_one(".star-content,.ratings,.product-rating")
                note = note_el.get_text(strip=True)[:5] if note_el else "N/A"
                if prix and prix_min <= prix <= prix_max:
                    produits.append({"nom":nom,"prix":prix,"note":note,"lien":lien})
            except: continue
    except Exception as e:
        print(f"[ERREUR] {e}")
    produits.sort(key=lambda x: x["prix"])
    return produits

def sauvegarder_csv(produits):
    d = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(FICHIER_CSV,"w",newline="",encoding="utf-8-sig") as f:
        w = csv.writer(f,delimiter=";",quoting=csv.QUOTE_ALL)
        w.writerow(["Date","Nom","Prix (DT)","Note","Lien"])
        for p in produits:
            w.writerow([d,p["nom"],f"{p['prix']:.3f}",p["note"],p["lien"]])