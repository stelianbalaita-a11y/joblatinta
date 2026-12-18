#!/usr/bin/env python3
"""Generează sursele FICTIVE (feeduri) pentru demonstrație, pe 4 zile.

Tot ce e aici este inventat pentru proiectul de examen: angajatori, anunțuri, linkuri (domeniul rezervat
`.invalid` nu se poate rezolva niciodată). Scenariile acoperă: duplicate, modificări de salariu, anunț retras explicit,
anunț indisponibil temporar, sursă căzută, fraudă, date lipsă, anunț expirat la sosire, sursă cu termeni neverificați.
"""
import json, os, html
from xml.sax.saxutils import escape

RAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources")
BASE = "https://exemplu.invalid"
ALFA, BETA, GAMMA = "Alfa Retail SRL (exemplu)", "Beta Logistic SA (exemplu)", "Gamma Software SRL (exemplu)"
DELTA, EPSILON, ZETA = "Delta Clinic SRL (exemplu)", "Epsilon Servicii SRL (exemplu)", "Zeta Consulting SRL (exemplu)"

LUNG = "Te vei alătura unei echipe prietenoase, cu program clar și instruire la început. "

# s = sursa, k = id extern, zile = zilele în care apare în feed, ov = modificări pe zile, status = ce răspunde URL-ul când lipsește din feed
A = []
def a(k, titlu, firma, loc, sal, desc, cer, ben="", contract="", norma="", mod="", pub="2026-12-15", expira=None, zile=(1,2,3,4), ov=None, status=None, contact="hr@exemplu.invalid", cui=None):
    A.append(dict(s="ex_angajator_a", k=k, titlu=titlu, firma=firma, loc=loc, sal=sal, desc=desc, cer=cer, ben=ben, contract=contract,
                  norma=norma, mod=mod, pub=pub, expira=expira, zile=zile, ov=ov or {}, status=status or {}, contact=contact, cui=cui))
a("a1","Programator Python",GAMMA,"Cluj-Napoca, jud. Cluj","8.000-10.000 lei net",
  LUNG+"Vei dezvolta servicii web și vei scrie teste automate pentru produsele companiei.","Minim 3 ani experiență cu Python. Cunoștințe de SQL și Git. Studii superioare.",
  "Asigurare medicală privată; Tichete de masă","contract pe perioadă nedeterminată","full-time","hibrid", ov={2:{"sal":"9.000-11.000 lei net"}}, cui="RO1234567")
a("a2","Șofer categoria C+E",BETA,"Timișoara","5.000-6.000 lei net",
  LUNG+"Transport intern și național de marfă, cu camioane noi, plecări din depozitul din Timișoara.","Permis C+E, atestat transport marfă, minim 2 ani experiență. Studii liceu.",
  "Diurnă; Telefon de serviciu","contract pe perioadă nedeterminată","full-time","la sediu")
a("a3","Casier magazin",ALFA,"Iași","salariu atractiv + bonusuri",
  LUNG+"Vei lucra la casă într-un magazin alimentar, vei primi clienții și vei ține evidența încasărilor.","Fără experiență, învățăm noi. Studii gimnaziu sau liceu.",
  "Bonusuri lunare","","full-time","la sediu", zile=(1,), status={2:404,3:404,4:404})
a("a4","Asistent medical",DELTA,"Voluntari","salariu negociabil",
  LUNG+"Vei lucra în cabinetul clinicii, cu pacienți programați, alături de medici cu experiență.","Școala postliceală sanitară, 1 an experiență. Aviz de liberă practică.",
  "Abonament medical","contract pe perioadă nedeterminată","full-time","la sediu")
a("a5","QA Tester",GAMMA,"Remote","6.500 lei brut",
  LUNG+"Vei testa aplicații web și vei raporta defectele în echipă, 100% de acasă.","Minim 2 ani experiență în testare. SQL. Limba engleză.",
  "Buget pentru echipament","","full-time","remote")
a("a6","Contabil",ALFA,"București","4.500 lei",
  LUNG+"Vei înregistra documentele contabile, vei face reconcilieri și rapoarte lunare.","Studii superioare economice, 3 ani experiență, Excel.",
  "","contract pe perioadă nedeterminată","full-time","la sediu", zile=(1,), status={2:"expirat",3:"expirat",4:"expirat"})
a("a7","Operator call center limba germană",EPSILON,"Remote","2.800 lei net",
  LUNG+"Vei prelua apeluri de la clienți din Germania și le vei rezolva solicitările în sistemul intern.","Limba germană nivel B2, 1 an experiență.",
  "","","part-time","remote")
a("a8","Depozitar",BETA,"Sânpetru","3.900 lei net",
  LUNG+"Vei primi și vei așeza marfa în depozit și vei pregăti comenzile pentru livrare.","Fără experiență, învățăm noi.",
  "","contract pe perioadă nedeterminată","full-time","la sediu")
a("a9","Agent vânzări online","Omega Rapid","Oriunde","15.000 lei/lună",
  "Câștigi rapid 15.000 lei pe lună fără experiență! Pentru a începe, plătești o taxă de înscriere de 200 lei, apoi primești materialele.","Fără experiență.",
  "","","","", contact="")
a("a10","Muncitor",EPSILON,"Cluj-Napoca","", "Muncitor necesar. Sunați.","", "","","","")
a("a11","Manager vânzări",ALFA,"București","450.000 lei net",
  LUNG+"Vei coordona echipa de vânzări a magazinelor din București și vei raporta direcției comerciale.","Minim 5 ani experiență în vânzări, 2 ani în management. Studii superioare.",
  "","contract pe perioadă nedeterminată","full-time","la sediu")
a("a12","Recepționer clinică",DELTA,"Voluntari","3.500 lei net",
  LUNG+"Vei primi pacienții, vei face programări și vei gestiona fișele în sistemul clinicii.","Fără experiență, comunicare bună. Studii liceu.",
  "","","full-time","la sediu", zile=(2,3,4), pub="2026-12-19")
a("a13","DevOps Engineer",GAMMA,"Cluj-Napoca","10.000-12.000 lei net",
  LUNG+"Vei administra infrastructura cloud și pipeline-urile de livrare ale echipelor de produs.","Minim 4 ani experiență DevOps. Linux, Docker. Limba engleză.",
  "Zile de concediu în plus","contract pe perioadă nedeterminată","full-time","hibrid", zile=(3,4), pub="2026-12-20")
a("a15","Contabil",BETA,"Timișoara","5.500-7.000 lei net",
  LUNG+"Vei ține contabilitatea în partidă dublă, vei întocmi balanțele lunare și declarațiile fiscale pentru clienții firmei.","Minim 3 ani experiență în contabilitate. Cunoștințe de Excel și de programe de contabilitate. Studii superioare economice.",
  "Tichete de masă; Program flexibil","contract pe perioadă nedeterminată","full-time","hibrid", pub="2026-12-16")
a("a16","Asistent contabil",ZETA,"Brașov","4.000-4.800 lei net",
  LUNG+"Vei introduce documente contabile, vei reconcilia conturile și vei sprijini echipa de contabilitate la închiderea lunii.","Minim 1 an experiență în contabilitate. Excel. Studii liceu sau superioare.",
  "Tichete de masă","contract pe perioadă nedeterminată","full-time","la sediu", pub="2026-12-16")
a("a14","Livrator",BETA,"Timișoara","4.200 lei net",
  LUNG+"Livrezi colete în oraș cu mașina companiei. Căutăm doar bărbați sub 35 de ani, disponibili în weekend.","Permis categoria B.",
  "","","full-time","la sediu")

B = []
def b(k, title, company, city, county, smin, smax, cur, typ, period, desc, req, pub="2026-12-16", zile=(1,2,3,4), status=None):
    B.append(dict(s="ex_agentie_b", k=k, title=title, company=company, city=city, county=county, smin=smin, smax=smax, cur=cur, typ=typ,
                  period=period, desc=desc, req=req, pub=pub, zile=zile, status=status or {}))
b("b1","Python Developer",GAMMA,"Cluj-Napoca","Cluj",8000,10000,"RON","net","month",
  "Dezvoltare de servicii web și teste automate pentru produsele companiei, într-o echipă prietenoasă, cu program clar.","Minimum 3 ani experiență Python, SQL, Git. Studii superioare.")
b("b2","Șofer C+E",BETA,"Timișoara","Timiș",5000,6000,"RON","net","month",
  "Transport național de marfă cu camioane noi, plecări din depozitul din Timișoara, echipă prietenoasă.","Permis C+E, atestat transport marfă, minimum 2 ani experiență. Studii liceu.")
b("b3","Project Manager IT",ZETA,"București","București",3000,4000,"EUR","gross","month",
  "Coordonezi proiecte software pentru clienți din Europa, ții legătura cu echipele tehnice și cu clientul.","Minim 5 ani experiență în IT, limba engleză, studii superioare.")
b("b4","Casier magazin",ALFA,"Cluj-Napoca","Cluj",None,None,"RON","","month",
  "Lucrezi la casă într-un magazin alimentar, primești clienții și ții evidența încasărilor, cu program în ture.","Fără experiență, învățăm noi.")
b("b5","Curier",BETA,"București","București",28,28,"RON","net","hour",
  "Livrezi colete în București cu scuterul companiei, program flexibil și plată pe oră, echipament oferit.","Fără experiență. Permis categoria B.", zile=(1,4), status={2:503,3:503})
b("b6","Specialist HR",ZETA,"Brașov","Brașov",6000,8000,"RON","net","month",
  "Recrutezi, organizezi interviuri și ții evidența dosarelor de personal pentru echipa din Brașov.","Minim 3 ani experiență în HR. Studii superioare.", zile=(2,3,4), pub="2026-12-19")

C = []
def c(k, title, org, city, region, smin, smax, cur, desc, pub, expira=None, zile=(1,2,3,4), emp="FULL_TIME"):
    C.append(dict(s="ex_cariere_c", k=k, title=title, org=org, city=city, region=region, smin=smin, smax=smax, cur=cur, desc=desc,
                  pub=pub, expira=expira, zile=zile, emp=emp))
c("c1","Inginer mentenanță",EPSILON,"Pitești","Argeș",9500,11000,"RON",
  "Asiguri mentenanța liniilor de producție din uzina din Pitești. Salariu brut: 9.500-11.000 lei. Minim 5 ani experiență, studii superioare tehnice.","2026-12-14")
c("c2","Programator Python (Python Developer)",GAMMA,"Cluj-Napoca","Cluj",None,None,"RON",
  "Dezvolți servicii web și scrii teste automate pentru produsele companiei. Minim 3 ani experiență Python, SQL, Git. Studii superioare.","2026-12-13")
c("c3","Avocat junior",ZETA,"Oradea","Bihor",5000,5000,"RON",
  "Consiliezi clienții și pregătești dosare pentru instanță, alături de avocați seniori. Salariu net: 5.000 lei. Licența în drept este obligatorie, fără experiență.","2026-12-17")
c("c4","Vânzător",ALFA,"Cluj-Napoca","Cluj",None,None,"RON",
  "Vinzi produse în magazin și consiliezi clienții. Anunț cu termen depășit, trebuie să fie marcat expirat la sosire. Fără experiență.","2026-11-20", expira="2026-12-10")

D = [dict(s="ex_neverificat_d", k="d1", titlu="Operator introducere date", firma=ALFA, loc="Iași", sal="3.000 lei net",
          desc="Operezi date în sistemul intern al companiei, cu program de lucru fix, într-o echipă mică.", cer="Fără experiență.")]

def url(s,k): return f"{BASE}/{s}/{k}"

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def main():
    import shutil
    if os.path.isdir(RAD): shutil.rmtree(RAD)
    for zi in (1,2,3,4):
        d = lambda s: os.path.join(RAD, s, f"ziua{zi}")
        # ---- A: JSON
        items=[]; st={"sursa":200,"urls":{},"indicatori":{}}
        for x in A:
            y = {**x}
            for zo in sorted(x["ov"]):  # o modificare rămâne în vigoare și în zilele următoare
                if zo <= zi:
                    y.update(x["ov"][zo])
            if zi in x["zile"]:
                items.append({"id":y["k"],"titlu":y["titlu"],"angajator":y["firma"],"cui":y["cui"],"locatie":y["loc"],"salariu":y["sal"],"descriere":y["desc"],
                              "cerinte":y["cer"],"beneficii":y["ben"],"tip_contract":y["contract"],"norma":y["norma"],"mod_lucru":y["mod"],
                              "publicat":y["pub"],"expira":y["expira"],"url":url(y["s"],y["k"]),"contact_email":y["contact"],"aplicare_url":url(y["s"],y["k"])+"/aplica"})
            elif zi > min(x["zile"]):
                code = x["status"].get(zi,404)
                if code=="expirat": st["indicatori"][url(x["s"],x["k"])]="expirat"
                else: st["urls"][url(x["s"],x["k"])]=code
        write(os.path.join(d("ex_angajator_a"),"joburi.json"), json.dumps({"sursa":"ex_angajator_a","joburi":items},ensure_ascii=False,indent=1))
        write(os.path.join(d("ex_angajator_a"),"_status.json"), json.dumps(st))
        # ---- B: XML
        st={"sursa":200,"urls":{},"indicatori":{}}; xml=['<?xml version="1.0" encoding="UTF-8"?>','<feed>']
        for x in B:
            if zi in x["zile"]:
                xml.append("<job>"+"".join(f"<{t}>{escape(str(v))}</{t}>" for t,v in [("id",x["k"]),("title",x["title"]),("company",x["company"]),("city",x["city"]),("county",x["county"]),
                    ("salary_min","" if x["smin"] is None else x["smin"]),("salary_max","" if x["smax"] is None else x["smax"]),("currency",x["cur"]),("salary_type",x["typ"]),("period",x["period"]),
                    ("description",x["desc"]),("requirements",x["req"]),("url",url(x["s"],x["k"])),("date",x["pub"]),("contact","recrutare@exemplu.invalid")])+"</job>")
            elif zi > min(x["zile"]):
                code=x["status"].get(zi,404)
                st["indicatori" if code=="expirat" else "urls"][url(x["s"],x["k"])] = "expirat" if code=="expirat" else code
        xml.append("</feed>")
        write(os.path.join(d("ex_agentie_b"),"feed.xml"),"\n".join(xml)); write(os.path.join(d("ex_agentie_b"),"_status.json"),json.dumps(st))
        # ---- C: HTML + JSON-LD (ziua 3: sursa e căzută)
        st={"sursa":503 if zi==3 else 200,"urls":{},"indicatori":{}}
        if zi!=3:
            links=[]
            for x in C:
                if zi not in x["zile"]: continue
                ld={"@context":"https://schema.org","@type":"JobPosting","title":x["title"],"description":x["desc"],"datePosted":x["pub"],"employmentType":x["emp"],
                    "hiringOrganization":{"@type":"Organization","name":x["org"]},
                    "jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":x["city"],"addressRegion":x["region"],"addressCountry":"RO"}},
                    "url":url(x["s"],x["k"])}
                if x["expira"]: ld["validThrough"]=x["expira"]
                if x["smin"] is not None:
                    ld["baseSalary"]={"@type":"MonetaryAmount","currency":x["cur"],"value":{"@type":"QuantitativeValue","minValue":x["smin"],"maxValue":x["smax"],"unitText":"MONTH"}}
                write(os.path.join(d("ex_cariere_c"),f"job-{x['k']}.html"),
                      f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(x["title"])}</title><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head><body><h1>{html.escape(x["title"])}</h1><p>{html.escape(x["desc"])}</p></body></html>')
                links.append(f'<li><a href="job-{x["k"]}.html" data-id="{x["k"]}">{html.escape(x["title"])}</a></li>')
            write(os.path.join(d("ex_cariere_c"),"index.html"),"<!doctype html><ul>"+"".join(links)+"</ul>")
        write(os.path.join(d("ex_cariere_c"),"_status.json"),json.dumps(st))
        # ---- D: sursă cu termeni neverificați (zi 1)
        if zi==1:
            write(os.path.join(d("ex_neverificat_d"),"joburi.json"), json.dumps({"sursa":"ex_neverificat_d","joburi":[{"id":x["k"],"titlu":x["titlu"],"angajator":x["firma"],"locatie":x["loc"],"salariu":x["sal"],"descriere":x["desc"],"cerinte":x["cer"],"url":url(x["s"],x["k"])} for x in D]},ensure_ascii=False))
    print("Surse demo generate în", os.path.abspath(RAD))

if __name__=="__main__": main()
