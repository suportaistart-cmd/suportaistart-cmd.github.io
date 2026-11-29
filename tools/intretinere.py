#!/usr/bin/env python3
"""Robotul de întreținere (rulează singur zilnic în GitHub Actions, gratuit):
1. verifică baza de date comună; dacă a dispărut, o recreează din copia de siguranță și actualizează config.js;
2. șterge anunțurile mai vechi de 180 de zile (cu ofertele și mesajele lor) și micșorează datele dacă se apropie de limită;
3. salvează o copie de siguranță în data.json (din ea pornește site-ul și când baza comună nu răspunde)."""
import json, os, re, time, datetime, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "config.js"); BACKUP = os.path.join(ROOT, "data.json")
API = "https://jsonblob.com/api/jsonBlob"
COLS = ["anunturi", "meseriasi", "oferte", "recenzii", "mesaje", "reclame", "rezolvari"]
H = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "mesteri-la-usa-intretinere"}
DAY = 864e5; now = time.time() * 1000

def req(method, url, body=None):
    sb = "/rest/v1/" in url
    if sb and method == "PUT": method, body = "PATCH", {"doc": body}
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    h = dict(H, Prefer="return=minimal") if sb else H
    r = urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=30)
    raw = r.read()
    if sb and method == "GET":
        j = json.loads(raw or b"[]"); raw = json.dumps((j[0] or {}).get("doc") or {} if j else {}).encode()
    return r, raw

def store_url():
    m = re.search(r'"store"\s*:\s*"([^"]*)"', open(CFG, encoding="utf-8").read()); return m.group(1) if m else ""

def set_store(u):
    open(CFG, "w", encoding="utf-8").write('/* Adresa datelor comune. O completează singur robotul de întreținere (.github/workflows/intretinere.yml). */\nwindow.MLA_CONFIG = ' + json.dumps({"store": u}) + ';\n')

def load_backup():
    try: return json.load(open(BACKUP, encoding="utf-8"))
    except Exception: return {}

def clean(d):
    d = {**d}; [d.setdefault(c, []) for c in COLS]
    for c in COLS: d[c] = [x for x in d[c] if isinstance(x, dict) and x.get("id")]
    age = lambda a: now - max(a.get("creatLa") or 0, a.get("reinnoitLa") or 0)
    old = {a["id"] for a in d["anunturi"] if not a.get("demo") and age(a) > 180 * DAY}
    d["anunturi"] = [a for a in d["anunturi"] if a["id"] not in old]
    d["oferte"] = [o for o in d["oferte"] if o.get("anuntId") not in old]
    d["reclame"] = [r for r in d["reclame"] if r.get("demo") or now - (r.get("creatLa") or now) < 60 * DAY]
    d["mesaje"] = [m for m in d["mesaje"] if m.get("anuntId") not in old and now - (m.get("creatLa") or now) < 180 * DAY]
    # dacă datele cresc peste ~1,4 MB, scoate pozele începând cu cele mai vechi anunțuri
    for a in sorted(d["anunturi"], key=lambda a: a.get("creatLa") or 0):
        if len(json.dumps(d)) < 1_400_000: break
        if a.get("poze"): a["poze"] = []
    return d

def main():
    url, data = store_url(), None
    if url:
        try: data = json.loads(req("GET", url)[1] or b"{}"); print("Baza comună răspunde:", url)
        except Exception as e: print("Baza comună nu răspunde:", e)
    if data is None:
        seed = load_backup() or {}
        try:
            r, _ = req("POST", API, seed)
            loc = r.headers.get("Location") or ""
            if not loc.startswith("http"): loc = API + "/" + loc.rsplit("/", 1)[-1]
            set_store(loc.replace("http://", "https://")); url, data = loc, seed
            print("Am creat baza comună:", loc)
        except Exception as e:
            print("Nu am putut crea baza comună (site-ul rămâne pe copia de siguranță):", e); return
    cleaned = clean(data)
    if any(cleaned[c] != (data.get(c) or []) for c in COLS):
        try:
            fresh = json.loads(req("GET", url)[1] or b"{}"); cleaned = clean(fresh)  # recitește chiar înainte de scriere
            cleaned["v"] = (fresh.get("v") or 0) + 1; req("PUT", url, cleaned); print("Am curățat datele vechi.")
        except Exception as e: print("Curățarea nu a putut fi salvată:", e)
    old = load_backup()
    if any((old.get(c) or []) != cleaned.get(c) for c in COLS) or "seeded" in cleaned and old.get("seeded") != cleaned.get("seeded"):
        public = json.loads(json.dumps(cleaned))
        for c in COLS:
            for x in public.get(c, []):
                for k in ("contact", "telefon"): x.pop(k, None)
        json.dump(public, open(BACKUP, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        if "/rest/v1/" in url:
            try:
                b = url.split("?")[0]; k = url.split("apikey=")[1].split("&")[0]
                urllib.request.urlopen(urllib.request.Request(b + "?apikey=" + k, data=json.dumps({"id": "copie", "doc": cleaned}, ensure_ascii=False).encode(), method="POST", headers=dict(H, Prefer="resolution=merge-duplicates,return=minimal")), timeout=30)
            except Exception as e: print("Copia completă în Supabase nu s-a salvat:", e)
        print("Copie de siguranță actualizată.")
    # semn de viață săptămânal, ca GitHub să nu oprească robotul pe un repository fără activitate
    hb = os.path.join(ROOT, "tools", "ultima-verificare.txt")
    if datetime.date.today().weekday() == 0 or not os.path.exists(hb):
        open(hb, "w").write(datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC") + "\n")

if __name__ == "__main__": main()
