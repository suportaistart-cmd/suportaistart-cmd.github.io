#!/usr/bin/env python3
"""Generează paginile SEO (meserie × oraș), sitemap, manifest, service worker și iconițele.
Rulează din rădăcina site-ului: python3 tools/genereaza.py  (datele vin din tools/date.json)"""
import json, os, unicodedata, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("SITE_URL", "https://suportaistart-cmd.github.io/")
D = json.load(open(os.path.join(ROOT, "tools", "date.json"), encoding="utf-8"))
E = html.escape
def slug(t): return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn").replace("ș","s").replace("ț","t").replace(" ", "-").replace(",", "")
MESERII = {
 "Instalații sanitare": ("Instalator", "instalator", "instalatori"),
 "Electrice": ("Electrician", "electrician", "electricieni"),
 "Construcții și renovări": ("Echipă de renovări", "renovari", "echipe de renovări"),
 "Zugrăveli și finisaje": ("Zugrav", "zugrav", "zugravi"),
 "Tâmplărie și mobilă": ("Tâmplar și montaj mobilă", "tamplar", "tâmplari"),
 "Lăcătușerie": ("Lăcătuș", "lacatus", "lăcătuși"),
 "Electrocasnice": ("Reparații electrocasnice", "reparatii-electrocasnice", "tehnicieni de electrocasnice"),
 "Centrale și climatizare": ("Centrale termice și aer condiționat", "centrale-aer-conditionat", "tehnicieni de centrale și climatizare"),
 "Acoperișuri": ("Reparații acoperișuri", "acoperisuri", "meseriași de acoperișuri"),
 "Curățenie": ("Firmă de curățenie", "curatenie", "echipe de curățenie"),
 "Grădinărit": ("Grădinar și îngrijire gazon", "gradinar", "grădinari"),
 "Mutări și transport": ("Mutări și transport", "mutari-transport", "echipe de mutări"),
 "IT și electronice": ("Tehnician IT", "tehnician-it", "tehnicieni IT"),
}
# Servicii căutate des pe Google: fiecare are pagină proprie în fiecare oraș
SERVICII = {
 "Instalații sanitare": [("Desfundare canalizare","desfundare-canalizare"),("Reparații țevi și robineți","reparatii-tevi-robineti"),("Montaj obiecte sanitare","montaj-obiecte-sanitare")],
 "Electrice": [("Electrician de urgență","electrician-urgenta"),("Instalații electrice apartament","instalatii-electrice"),("Montaj prize și corpuri de iluminat","montaj-prize-iluminat")],
 "Construcții și renovări": [("Renovare baie","renovare-baie"),("Renovare apartament","renovare-apartament"),("Montaj gresie și faianță","gresie-faianta")],
 "Zugrăveli și finisaje": [("Zugrăveli apartament","zugraveli-apartament"),("Glet și vopsitorie","glet-vopsitorie"),("Tratare mucegai","tratare-mucegai")],
 "Tâmplărie și mobilă": [("Montaj mobilă","montaj-mobila"),("Reglaj termopan","reglaj-termopan"),("Mobilă la comandă","mobila-la-comanda")],
 "Lăcătușerie": [("Deblocare ușă","deblocare-usa"),("Schimbat yală","schimbat-yala")],
 "Electrocasnice": [("Reparații mașini de spălat","reparatii-masini-de-spalat"),("Reparații frigidere","reparatii-frigidere")],
 "Centrale și climatizare": [("Revizie centrală termică","revizie-centrala"),("Montaj aer condiționat","montaj-aer-conditionat"),("Igienizare aer condiționat","igienizare-aer-conditionat")],
 "Acoperișuri": [("Reparații acoperiș","reparatii-acoperis"),("Montaj jgheaburi și burlane","jgheaburi-burlane")],
 "Curățenie": [("Curățenie după constructor","curatenie-dupa-constructor"),("Curățenie apartament","curatenie-apartament"),("Spălare canapele și covoare","spalare-canapele-covoare")],
 "Grădinărit": [("Îngrijire gazon","ingrijire-gazon"),("Tuns gazon","tuns-gazon"),("Tuns gard viu","tuns-gard-viu"),("Toaletare pomi","toaletare-pomi"),("Amenajare grădină","amenajare-gradina")],
 "Mutări și transport": [("Mutare apartament","mutare-apartament"),("Transport mobilă","transport-mobila")],
 "IT și electronice": [("Reparații laptop","reparatii-laptop"),("Instalare Windows","instalare-windows"),("Configurare Wi-Fi","configurare-wifi")],
}
ORASE = D["ORASE"]; EST = D["ESTIMARI"]; REG = D["REGULI"]; ICONS = D["ICONS"]
lei = lambda n: f"{n:,}".replace(",", ".") + " lei"
today = datetime.date.today().isoformat()
pages = []

def icon(cat): return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(cat, ICONS["Altele"])}</svg>'

def shell(rel, title, desc, canon, h1, body, ld, kw=""):
    return f'''<!doctype html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">{f'<meta name="keywords" content="{E(kw)}">' if kw else ""}<link rel="canonical" href="{BASE}{canon}">
<meta name="theme-color" content="#1F5A45"><link rel="icon" href="{rel}icon.svg" type="image/svg+xml"><link rel="manifest" href="{rel}manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:locale" content="ro_RO"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{BASE}{canon}"><meta property="og:image" content="{BASE}og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{rel}fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{rel}fonts/fonts.css">
<link rel="stylesheet" href="{rel}meserii/seo.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body>
<header class="top"><div class="wrap bar"><a class="brand" href="{rel}"><img src="{rel}icon.svg" alt="" width="32" height="32"><span>Meșteri la Ușă</span></a><a class="btn signal" href="{rel}#posteaza">+ Postează gratuit</a></div></header>
<main class="wrap"><nav class="crumbs" aria-label="Navigare">{body[0]}</nav><h1>{E(h1)}</h1>{body[1]}</main>
<footer class="wrap foot"><span>© 2026 Meșteri la Ușă · gratuit pentru clienți și meseriași</span><span><a href="{rel}">Platforma</a> · <a href="{rel}meserii/">Toate meseriile și orașele</a> · <a href="{rel}#devino-meserias">Devino meseriaș</a> · <a href="{rel}legal/termeni.html">Termeni</a> · <a href="{rel}legal/confidentialitate.html">Confidențialitate</a> · <a href="{rel}legal/cookies.html">Cookies</a> · <a href="https://anpc.ro/" rel="noopener">ANPC</a></span><span class="meta" style="flex-basis:100%">Meșteri la Ușă este doar intermediar între clienți și meseriași și nu este parte în contractele dintre ei.</span></footer>
</body></html>
'''

def live(rel, cat, oras):
    return f'''<section class="card"><h2>Acum pe platformă{" în " + E(oras) if oras else ""}</h2><div id="live" class="live"><p class="meta">Se încarcă anunțurile și meseriașii…</p></div></section>
<script src="{rel}config.js"></script>
<script>(async()=>{{const cat={json.dumps(cat, ensure_ascii=False)},oras={json.dumps(oras, ensure_ascii=False)},rel={json.dumps(rel)};const box=document.getElementById("live");const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
const get=async u=>{{const c=new AbortController();setTimeout(()=>c.abort(),7000);const r=await fetch(u,{{cache:"no-store",signal:c.signal}});if(!r.ok)throw 0;const j=await r.json();return Array.isArray(j)?((j[0]||{{}}).doc||{{}}):j;}};
let d=null;const cfg=window.MLA_CONFIG||{{}};try{{if(cfg.store)d=await get(cfg.store);}}catch{{}}if(!d){{try{{d=await get(rel+"data.json");}}catch{{}}}}d=d||{{}};
const real=(d.anunturi||[]).filter(a=>!a.demo).length>=8;const ok=x=>!(real&&x.demo)&&!((x.raportari||[]).length>=3);
const an=(d.anunturi||[]).filter(a=>ok(a)&&a.status!=="atribuit"&&a.categorie===cat&&(!oras||a.oras===oras)).sort((a,b)=>(b.creatLa||0)-(a.creatLa||0)).slice(0,5);
const ms=(d.meseriasi||[]).filter(m=>ok(m)&&(m.categorii||[]).includes(cat)&&(!oras||(m.orase||[]).includes(oras))).slice(0,6);
box.innerHTML=(an.length?`<h3>Anunțuri deschise</h3><ul class="lst">${{an.map(a=>`<li><a href="${{rel}}#anunt-${{esc(a.id)}}">${{esc(a.titlu)}}</a><span class="meta">${{esc(a.oras)}}${{a.buget?" · buget "+esc(a.buget)+" lei":""}}</span></li>`).join("")}}</ul>`:"")+
(ms.length?`<h3>Meseriași disponibili</h3><ul class="lst">${{ms.map(m=>`<li><a href="${{rel}}#meserias-${{esc(m.id)}}">${{esc(m.nume)}}</a><span class="meta">${{esc((m.orase||[]).join(", "))}}${{m.tarif?" · de la "+esc(m.tarif)+" lei/oră":""}}</span></li>`).join("")}}</ul>`:"")+
(!an.length&&!ms.length?`<p class="meta">Încă nu sunt anunțuri pentru această meserie${{oras?" în "+esc(oras):""}}. Fii primul: postarea durează un minut, iar meseriașii din zonă sunt anunțați.</p>`:"");}})();</script>'''

def trade_city(cat, oras, serv=None):
    nume, s, plural_ = MESERII[cat]
    crumb_trade = (nume, s)
    if serv: nume, s = serv
    rel = "../../"
    canon = f"meserii/{s}-{slug(oras)}/"
    kw = ", ".join([f"{nume.lower()} {oras}", f"{MESERII[cat][0].lower()} {oras}"] + [f"{x[0].lower()} {oras}" for x in SERVICII.get(cat, [])] + [f"{plural_} {oras}", "meseriași " + oras, "oferte meseriași"])
    q = f"?cat={cat}&oras={oras}".replace(" ", "%20")
    est = EST.get(cat, [])
    probs = [r for r in REG if r["cat"] == cat]
    title = f"{nume} {oras} · oferte gratuite cu preț și garanție | Meșteri la Ușă"
    desc = f"Cauți {nume.lower()} în {oras}? Postezi gratuit problema și primești oferte cu preț, termen și garanție de la {plural_} evaluați de clienți. Prețuri orientative {datetime.date.today().year}."
    faq = [
      (f"Cât costă un {nume.lower()} în {oras}?", "Prețurile orientative de manoperă: " + "; ".join(f"{e[0]}: {e[1]}–{e[2]} lei" for e in est) + ". Prețul final îl afli din ofertele primite."),
      (f"Cum găsesc rapid un {nume.lower()} în {oras}?", f"Postezi gratuit ce ai de rezolvat, alegi orașul {oras}, iar {plural_} din zonă îți trimit oferte cu preț, termen și garanție. Compari ofertele una lângă alta și o alegi pe cea potrivită."),
      ("Cât costă să folosesc platforma?", "Nimic. Postarea anunțurilor și trimiterea ofertelor sunt gratuite, fără comision și fără cont."),
    ]
    ld = [{"@context":"https://schema.org","@type":"Service","name":f"{nume} în {oras}","serviceType":nume,"areaServed":{"@type":"City","name":oras},"provider":{"@type":"Organization","name":"Meșteri la Ușă","url":BASE},
           "offers":[{"@type":"Offer","name":e[0],"priceSpecification":{"@type":"PriceSpecification","minPrice":e[1],"maxPrice":e[2],"priceCurrency":"RON"}} for e in est]},
          {"@context":"https://schema.org","@type":"LocalBusiness","name":f"Meșteri la Ușă · {nume} {oras}","url":BASE+canon,"image":BASE+"og.png","priceRange":"$$","address":{"@type":"PostalAddress","addressLocality":oras,"addressCountry":"RO"},"areaServed":oras,"makesOffer":{"@type":"Offer","itemOffered":{"@type":"Service","name":nume}}},
          {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":a,"acceptedAnswer":{"@type":"Answer","text":b}} for a,b in faq]},
          {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Meșteri la Ușă","item":BASE},{"@type":"ListItem","position":2,"name":crumb_trade[0],"item":f"{BASE}meserii/{crumb_trade[1]}/"},{"@type":"ListItem","position":3,"name":oras,"item":BASE+canon}]}]
    crumbs = f'<a href="{rel}">Acasă</a> › <a href="{rel}meserii/">Meserii</a> › <a href="../{crumb_trade[1]}/">{E(crumb_trade[0])}</a> › <span>{E(oras)}</span>'
    body = f'''<p class="lead">Postezi gratuit ce ai de rezolvat, iar {E(plural_)} din {E(oras)} îți trimit oferte cu preț, termen și garanție. Le compari una lângă alta și alegi tu. Fără cont, fără comision.</p>
<div class="cta"><a class="btn signal big" href="{rel}{q}#posteaza">{icon(cat)} Postează problema gratuit</a><a class="btn ghost big" href="{rel}{q}#meseriasi">Vezi {E(plural_)} din {E(oras)}</a></div>
<ul class="pluses"><li>Diagnostic automat pe loc: afli ce poate fi, cât de urgent e și cât costă</li><li>Oferte cu preț verificat față de piață</li><li>Recenzii doar de la clienți cu lucrare confirmată</li></ul>
{live(rel, cat, oras)}
<section class="card"><h2>Prețuri orientative {E(nume.lower())} în {E(oras)}</h2><table><thead><tr><th>Lucrare</th><th>Manoperă</th></tr></thead><tbody>{"".join(f"<tr><td>{E(e[0])}</td><td class='mono'>{lei(e[1])} – {lei(e[2])}</td></tr>" for e in est)}</tbody></table><p class="meta">Estimări de piață pentru manoperă, actualizate {datetime.date.today().year}. Prețul exact îl primești în oferte.</p></section>
{f'<section class="card"><h2>Probleme frecvente</h2>' + "".join(f'<div class="prob"><h3>{E(r["diag"])}</h3>' + (f'<p>Cauze posibile: {E(", ".join(r["cauze"]).lower())}.</p>' if r["cauze"] else "") + (f'<p class="warn"><b>Până vine meseriașul:</b> {E(r["sig"])}</p>' if r.get("sig") else "") + '</div>' for r in probs) + '</section>' if probs else ""}
<section class="card"><h2>Întrebări frecvente</h2>{"".join(f"<details><summary>{E(a)}</summary><p>{E(b)}</p></details>" for a,b in faq)}</section>
<section class="card"><h2>Ești {E(nume.lower())} în {E(oras)}?</h2><p>Îți faci profil gratuit în două minute și primești anunțuri din zona ta. Adună puncte, urcă de la Ucenic la Maestru și primește link și cod QR de recomandare.</p><a class="btn" href="{rel}{q}#devino-meserias">Devino meseriaș pe platformă</a></section>
<section class="card"><h2>Servicii {E(MESERII[cat][0].lower())} în {E(oras)}</h2><p class="chips">{" ".join(f'<a class="chip" href="../{x[1]}-{slug(oras)}/">{E(x[0])}</a>' for x in SERVICII.get(cat, []))}</p></section>
<section class="links"><h2>{E(nume)} în alte orașe</h2><p>{" · ".join(f'<a href="../{s}-{slug(o)}/">{E(o)}</a>' for o in ORASE if o != oras)}</p>
<h2>Alți meseriași în {E(oras)}</h2><p>{" · ".join(f'<a href="../{MESERII[c][1]}-{slug(oras)}/">{E(MESERII[c][0])}</a>' for c in MESERII if c != cat)}</p></section>'''
    out = shell(rel, title, desc, canon, f"{nume} în {oras}", (crumbs, body), ld, kw)
    write(canon + "index.html", out); pages.append(canon)

def trade(cat):
    nume, s, plural_ = MESERII[cat]; rel = "../../"; canon = f"meserii/{s}/"
    est = EST.get(cat, [])
    title = f"{nume} · oferte gratuite în orașul tău | Meșteri la Ușă"
    desc = f"Găsește {nume.lower()} în {len(ORASE)} orașe din România. Postezi gratuit și primești oferte cu preț, termen și garanție."
    ld = {"@context":"https://schema.org","@type":"Service","name":nume,"serviceType":nume,"areaServed":[{"@type":"City","name":o} for o in ORASE],"provider":{"@type":"Organization","name":"Meșteri la Ușă","url":BASE}}
    body = f'''<p class="lead">Alege orașul și postează gratuit. {E(plural_.capitalize())} din zonă îți trimit oferte, iar tu alegi după preț, notă și garanție.</p>
<div class="grid">{"".join(f'<a class="tile" href="../{s}-{slug(o)}/">{icon(cat)}<b>{E(nume)}</b><span>{E(o)}</span></a>' for o in ORASE)}</div>
{live(rel, cat, "")}
<section class="card"><h2>Servicii</h2>{"".join(f'<p><b>{E(x[0])}:</b> ' + " · ".join(f'<a href="../{x[1]}-{slug(o)}/">{E(o)}</a>' for o in ORASE) + '</p>' for x in SERVICII.get(cat, []))}</section>
<section class="card"><h2>Prețuri orientative</h2><table><tbody>{"".join(f"<tr><td>{E(e[0])}</td><td class='mono'>{lei(e[1])} – {lei(e[2])}</td></tr>" for e in est)}</tbody></table></section>'''
    write(canon + "index.html", shell(rel, title, desc, canon, f"{nume} în orașul tău", (f'<a href="{rel}">Acasă</a> › <a href="../">Meserii</a> › <span>{E(nume)}</span>', body), ld)); pages.append(canon)

def hub():
    rel = "../"; canon = "meserii/"
    body = '<p class="lead">Toate meseriile, în toate orașele. Alege ce ai de rezolvat.</p>' + "".join(
        f'<section class="card"><h2>{icon(c)} <a href="{MESERII[c][1]}/">{E(MESERII[c][0])}</a></h2><p>{" · ".join(f"<a href=\"{MESERII[c][1]}-{slug(o)}/\">{E(o)}</a>" for o in ORASE)}</p></section>' for c in MESERII)
    ld = {"@context":"https://schema.org","@type":"CollectionPage","name":"Meserii și orașe","url":BASE+canon}
    write(canon + "index.html", shell(rel, "Meseriași pe orașe și meserii | Meșteri la Ușă", "Instalatori, electricieni, zugravi, lăcătuși și alți meseriași în orașele din România. Oferte gratuite cu preț și garanție.", canon, "Meseriași pe meserii și orașe", (f'<a href="{rel}">Acasă</a> › <span>Meserii</span>', body), ld)); pages.append(canon)

def write(path, txt):
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(txt)

for c in MESERII:
    trade(c)
    for o in ORASE:
        trade_city(c, o)
        for sv in SERVICII.get(c, []): trade_city(c, o, sv)
hub()
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      f"<url><loc>{BASE}</loc><lastmod>{today}</lastmod><changefreq>hourly</changefreq><priority>1.0</priority></url>\n" +
      "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>{'0.8' if p.count('/')<3 and p!='meserii/' else '0.7'}</priority></url>\n" for p in pages) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
print(len(pages), "pagini")

# ---------------- pagini legale ----------------
OPERATOR = os.environ.get("OPERATOR", "Meșteri la Ușă")  # denumirea, CUI și adresa operatorului se completează aici când firma e înregistrată
EMAIL = os.environ.get("CONTACT_EMAIL", "")  # adresa operatorului; se completează la înregistrarea firmei
CONTACT = 'prin <a href="contact.html">pagina de contact</a>'
UPD = "26 noiembrie 2026"
def legal(fname, title, desc, h1, sections):
    rel = "../"
    toc = "".join(f'<a href="#{sid}">{E(t)}</a>' for sid, t, _ in sections)
    body = f'<p class="meta">Ultima actualizare: {UPD}</p><nav class="card toc" aria-label="Cuprins">{toc}</nav>' + "".join(f'<section class="card" id="{sid}"><h2>{E(t)}</h2>{txt}</section>' for sid, t, txt in sections)
    ld = {"@context":"https://schema.org","@type":"WebPage","name":h1,"url":f"{BASE}legal/{fname}"}
    write(f"legal/{fname}", shell(rel, f"{title} | Meșteri la Ușă", desc, f"legal/{fname}", h1, (f'<a href="{rel}">Acasă</a> › <span>{E(h1)}</span>', body), ld))
    pages.append(f"legal/{fname}")

legal("termeni.html", "Termeni și condiții", "Termenii de utilizare ai platformei Meșteri la Ușă: rolul de intermediar, obligațiile utilizatorilor, răspundere, reclamații.", "Termeni și condiții", [
 ("despre", "1. Cine suntem și ce face platforma", f"<p>Platforma Meșteri la Ușă (denumită în continuare „Platforma”), operată de {E(OPERATOR)}, este un serviciu online gratuit prin care persoanele care au nevoie de o lucrare („Clienți”) publică anunțuri, iar meseriașii și firmele („Meseriași”) trimit oferte. Folosirea Platformei înseamnă acceptarea acestor termeni.</p>"),
 ("intermediar", "2. Platforma este doar intermediar", "<p><b>Platforma nu prestează lucrări, nu angajează meseriași și nu este parte în niciun contract dintre Client și Meseriaș.</b> Orice înțelegere privind lucrarea, prețul, termenul, materialele, plata, garanția sau facturarea se încheie direct și exclusiv între Client și Meseriaș.</p><p>Platforma nu încasează și nu intermediază plăți, nu reține comisioane și nu garantează executarea lucrărilor.</p>"),
 ("raspundere", "3. Limitarea răspunderii", "<p>În limitele permise de lege, Platforma nu răspunde pentru: calitatea, siguranța sau legalitatea lucrărilor; corectitudinea informațiilor publicate de utilizatori (anunțuri, oferte, profiluri, recenzii, reclame); întârzieri, neexecutări, prejudicii materiale sau corporale produse de părți; plăți, avansuri sau garanții convenite între părți; autorizațiile profesionale ale Meseriașilor (de ex. ANRE, ISCIR).</p><p>Estimările de preț și diagnosticul automat sunt orientative și nu înlocuiesc evaluarea la fața locului.</p>"),
 ("obligatii", "4. Obligațiile utilizatorilor", "<ul><li>Publicați doar informații reale, care vă aparțin.</li><li>Meseriașii declară că dețin autorizațiile cerute de lege pentru lucrările oferite și că își îndeplinesc obligațiile fiscale (emit documente justificative).</li><li>Nu publicați conținut ofensator, înșelător, date ale altor persoane fără acordul lor, spam sau linkuri nesolicitate.</li><li>Recomandăm încheierea unui contract scris și cererea unei facturi sau chitanțe pentru orice lucrare.</li></ul>"),
 ("continut", "5. Moderare și conținut", "<p>Platforma filtrează automat limbajul nepotrivit, spamul și numerele de telefon din mesaje înainte de acceptarea ofertei. Conținutul raportat de 3 utilizatori este ascuns automat. Anunțurile expiră după 30 de zile și se șterg după 180 de zile. Putem elimina orice conținut care încalcă acești termeni sau legea.</p>"),
 ("recenzii", "6. Recenzii", "<p>Recenziile pot fi lăsate doar de Clienții care au acceptat o ofertă de la Meseriașul respectiv. Recenziile trebuie să reflecte o experiență reală.</p>"),
 ("reclame", "7. Reclame și conținut sponsorizat", "<p>Firmele își pot publica singure reclame, marcate vizibil „Sponsorizat”. Firma răspunde integral pentru conținutul reclamei, pentru veridicitatea ofertelor și pentru respectarea legislației privind publicitatea și protecția consumatorilor. Reclamele expiră automat după 30 de zile. Exemplele marcate „exemplu” sunt firme fictive, afișate demonstrativ.</p>"),
 ("reclamatii", "8. Reclamații și soluționarea litigiilor", "<p>Problemele legate de o lucrare se rezolvă direct între Client și Meseriaș; Platforma oferă pe fiecare ofertă acceptată un buton de reclamație vizibil pe profilul Meseriașului. Pentru sesizări privind Platforma ne puteți contacta " + CONTACT + ".</p><p>Consumatorii se pot adresa Autorității Naționale pentru Protecția Consumatorilor (<a href=\"https://anpc.ro/\" rel=\"noopener\">anpc.ro</a>) și pot folosi procedura de soluționare alternativă a litigiilor (<a href=\"https://anpc.ro/ce-este-sal/\" rel=\"noopener\">SAL</a>).</p>"),
 ("modificari", "9. Modificări și legea aplicabilă", "<p>Putem actualiza acești termeni; versiunea în vigoare este cea publicată pe această pagină. Termenii sunt guvernați de legea română, iar eventualele litigii se soluționează de instanțele competente din România.</p>"),
])
legal("confidentialitate.html", "Politica de confidențialitate (GDPR)", "Cum prelucrează Meșteri la Ușă datele personale, conform Regulamentului (UE) 2016/679 (GDPR).", "Politica de confidențialitate", [
 ("operator", "1. Operatorul datelor", f"<p>Datele sunt prelucrate de {E(OPERATOR)}, în calitate de operator, conform Regulamentului (UE) 2016/679 (GDPR) și Legii nr. 190/2018. Ne puteți contacta {CONTACT}.</p>"),
 ("date", "2. Ce date prelucrăm", "<ul><li><b>Anunțuri:</b> nume (sau prenume), oraș, zonă, descrierea problemei, poze, telefon sau e-mail de contact.</li><li><b>Profil de meseriaș:</b> nume sau firmă, telefon, meserii, orașe, experiență, tarif, descriere, poze cu lucrări.</li><li><b>Oferte, mesaje, recenzii și reclame</b> pe care le publicați.</li><li><b>Identificator tehnic</b> generat aleator și păstrat în browserul dvs., ca să vă recunoaștem activitatea fără cont.</li></ul><p>Nu cerem CNP, adresă exactă, date bancare sau parole.</p>"),
 ("scop", "3. Scopuri și temei legal", "<ul><li>Funcționarea serviciului (publicare anunțuri, oferte, contact între părți): executarea contractului de utilizare, art. 6 (1) (b) GDPR.</li><li>Siguranță, moderare și prevenirea abuzurilor: interes legitim, art. 6 (1) (f).</li><li>Obligații legale, când este cazul: art. 6 (1) (c).</li></ul>"),
 ("vizibil", "4. Cine vede datele", "<p>Anunțurile, profilurile, ofertele și recenziile sunt publice. <b>Telefonul Clientului devine vizibil doar Meseriașului a cărui ofertă a fost acceptată.</b> Telefonul Meseriașului este afișat pe profilul său public, ca să poată fi contactat. Datele sunt găzduite la furnizori de infrastructură (GitHub Pages pentru site și un serviciu de stocare JSON pentru datele comune), care pot procesa date și în afara SEE, cu garanțiile prevăzute de GDPR.</p>"),
 ("durata", "5. Cât timp păstrăm datele", "<p>Anunțurile expiră după 30 de zile și se șterg automat după 180 de zile, împreună cu ofertele și mesajele lor. Reclamele expiră după 30 de zile. Puteți șterge oricând anunțurile, profilul sau reclamele din „Contul meu”.</p>"),
 ("drepturi", "6. Drepturile dvs.", f"<p>Aveți dreptul de acces, rectificare, ștergere, restricționare, portabilitate și opoziție, precum și dreptul de a depune plângere la Autoritatea Națională de Supraveghere a Prelucrării Datelor cu Caracter Personal (<a href=\"https://www.dataprotection.ro/\" rel=\"noopener\">dataprotection.ro</a>). Pentru exercitarea drepturilor ne contactați {CONTACT}.</p>"),
 ("minori", "7. Minori", "<p>Platforma se adresează persoanelor de peste 18 ani.</p>"),
])
legal("cookies.html", "Politica de cookies", "Ce tehnologii de stocare folosește Meșteri la Ușă și cum le controlați.", "Politica de cookies", [
 ("ce", "1. Ce folosim", "<p>Platforma <b>nu folosește cookies de publicitate, de profilare sau de analiză</b>. Folosim doar stocarea locală a browserului (localStorage), strict necesară pentru funcționare:</p><ul><li><code>mla-uid</code>: identificator aleator, ca să vă recunoaștem anunțurile și ofertele fără cont;</li><li><code>mla-draft-*</code>: ciornele formularelor, ca să nu pierdeți ce ați scris;</li><li><code>mla-ui</code>, <code>mla-theme</code>: filtrele și tema alese;</li><li><code>mla-seen*</code>: momentul ultimei vizite, ca să vă arătăm ce e nou;</li><li>cache-ul aplicației (service worker), ca site-ul să se încarce rapid și să meargă fără semnal.</li></ul>"),
 ("terti", "2. Servicii terțe", "<p>Fonturile și toate fișierele site-ului sunt găzduite pe același domeniu, deci nu trimitem adresa IP către Google sau alte rețele. Datele comune (anunțuri, oferte, profiluri) se citesc de la serviciul de stocare JSON folosit de platformă, care vede adresa IP ca orice server web. Butoanele de partajare (WhatsApp, Facebook) și traducerea deschid site-urile respective doar când le apăsați.</p>"),
 ("control", "3. Cum controlați", "<p>Puteți șterge oricând datele locale din setările browserului (Date de site). Din „Contul meu” → „Datele tale” puteți descărca sau șterge definitiv tot ce ați publicat. Pentru că folosim doar stocare strict necesară, nu vă cerem consimțământ printr-un banner (art. 4 alin. (5) din Legea nr. 506/2004).</p>"),
])
legal("contact.html", "Contact", "Cum contactați Meșteri la Ușă și cum vă rezolvați singuri, imediat, cererile despre date, conținut și lucrări.", "Contact", [
 ("rapid", "1. Rezolvați pe loc, fără să așteptați un răspuns", "<ul><li><b>Datele dvs. (GDPR):</b> în „Contul meu” → „Datele tale” le descărcați sau le ștergeți definitiv, imediat.</li><li><b>Conținut nepotrivit:</b> butonul „Raportează” de pe anunț sau profil; la 3 raportări conținutul se ascunde automat.</li><li><b>O lucrare care nu a ieșit bine:</b> butonul de reclamație de pe oferta acceptată; reclamația rămâne vizibilă pe profilul meseriașului până o rezolvă.</li><li><b>Un anunț sau un profil al dvs.:</b> îl reînnoiți sau îl ștergeți din pagina lui.</li></ul>"),
 ("operator", "2. Operatorul platformei", (f'<p>{E(OPERATOR)} · e-mail: <a href="mailto:{E(EMAIL)}">{E(EMAIL)}</a>. Răspundem în cel mult 30 de zile, cum cere GDPR.</p>' if EMAIL else f'<p>{E(OPERATOR)}. Datele de identificare și adresa de e-mail ale operatorului se publică aici la înregistrarea firmei. Până atunci, toate cererile de mai sus se rezolvă direct din platformă, fără intermediar.</p>')),
 ("autoritati", "3. Autorități", '<p>Protecția consumatorilor: <a href="https://anpc.ro/" rel="noopener">ANPC</a> și <a href="https://anpc.ro/ce-este-sal/" rel="noopener">SAL</a>. Protecția datelor: <a href="https://www.dataprotection.ro/" rel="noopener">ANSPDCP</a>.</p>'),
])
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      f"<url><loc>{BASE}</loc><lastmod>{today}</lastmod><changefreq>hourly</changefreq><priority>1.0</priority></url>\n" +
      "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in pages) + "</urlset>\n")
print("legal ok", len(pages))
