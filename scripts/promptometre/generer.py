#!/usr/bin/env python3
"""Fabrique promptometre/index.html et les données publiées à partir des résultats.
Usage : python3 scripts/promptometre/generer.py resultats.json [AAAA-MM-JJ]   (fichier rangé dans le Drive)"""
import json,sys,csv,html,pathlib,random
R=json.load(open(sys.argv[1])); RACINE=pathlib.Path(__file__).resolve().parents[2]; OUT=RACINE/"promptometre"; e=html.escape
ISO=sys.argv[2] if len(sys.argv)>2 else "2026-12-14"; MIN=10
MOIS="janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(); A,M,J=map(int,ISO.split("-")); DATE=f"{'1er' if J==1 else J} {MOIS[M-1]} {A}"
NOM={"Retailleau":("Bruno Retailleau","avecretailleau.fr"),"Polony":("Natacha Polony","npolony.fr"),"Attal":("Gabriel Attal","attalpresident.fr"),"Philippe":("Édouard Philippe",""),"Glucksmann":("Raphaël Glucksmann","glucks2027.fr"),"Mélenchon":("Jean-Luc Mélenchon","melenchon2027.fr"),"Dupont-Aignan":("Nicolas Dupont-Aignan","dupontaignan.fr"),"Arthaud":("Nathalie Arthaud","nathalie-arthaud.info"),"Le Pen":("Marine Le Pen","marinelepen.com"),"Villepin":("Dominique de Villepin","villepin.fr"),"Roussel":("Fabien Roussel","fabienroussel2027.fr"),"Riner":("Teddy Riner","riner2027.fr"),"Lisnard":("David Lisnard","lisnard2027.fr"),"Zemmour":("Éric Zemmour","ericzemmour.fr")}
NOTE={"Mélenchon":"Mesure partielle : le site a bloqué la lecture automatique avant la fin. Trois extraits seulement viennent de la présentation et du programme.","Polony":"Site court. Tous les textes exploitables de présentation, de programme et d’actualités ont été mesurés, sauf la page « État de la France », faite surtout de chiffres. L’accueil, les vidéos, la presse, les agendas, les soutiens et le cahier participatif ne sont pas comptés.","Glucksmann":"Site court. Tous les textes exploitables ont été mesurés.","Retailleau":"Quatre extraits d’actualités seulement. Le programme complète. Sa déclaration de candidature, un discours, n’est pas comptée.","Dupont-Aignan":"Son site de campagne renvoie au projet de Debout la France. Seules les pages marquées « Projet 2027 » sont comptées.","Arthaud":"Site court. Les vidéos et les tracts ne sont pas comptés.","Le Pen":"Site court. Les discours et les tracts en PDF ne sont pas comptés. Pas de programme détaillé en ligne sur ce site le jour de la mesure.","Villepin":"Son site de campagne renvoie au programme publié par La France humaniste : les extraits viennent des deux sites.","Roussel":"Sept extraits utilisables."}
# Hors classement : phrase propre quand un pourcentage seul tromperait.
HORS={"Riner":"Sur le site de Teddy Riner, il n’y a que deux textes assez longs. Sa lettre aux Français, selon Pangram, est considérée comme de l’IA. Le reste de la page d’accueil, pas du tout. Son équipe conteste (<a href=\"https://www.presse-citron.net/100-ia-teddy-riner-fait-rediger-lettre-aux-francais-chatgpt/\" rel=\"noopener\">Presse-citron</a>). En tout cas, trop peu de data pour le classer pour le moment."}
CAT={"presentation":"Présentation","programme":"Programme","actualite":"Actualités"}
def part(L): 
    m=sum(r["mots"] for r in L); return sum(r["mots"]*r["ia"] for r in L)/m if m else None
C=[]
for c,(nom,site) in NOM.items():
    L=[r for r in R if r["cand"]==c]
    if not L: continue
    rnd=random.Random(1); b=sorted(part(rnd.choices(L,k=len(L))) for _ in range(4000))
    if not site: site=L[0]["url"].split("/")[2].replace("www.","")
    C.append({"cle":c,"nom":nom,"site":site,"part":round(part(L),1),"bas":round(b[100]),"haut":round(b[3900]),"mots":sum(r["mots"] for r in L),"n":len(L),"signales":sum(r["ia"]>=50 for r in L),"note":NOTE.get(c,""),
      "types":[{"nom":CAT[k],"n":len(X),"part":None if not X else round(part(X))} for k in CAT for X in [[r for r in L if r["cat"]==k]]],
      "extraits":[{"t":CAT[r["cat"]],"u":r["url"],"m":r["mots"],"ia":r["ia"],"d":" ".join(r["texte"].split()[:12])+"…"} for r in L]})
# Sous 1 %, Pangram ne distingue pas un score de zéro : égalité, par ordre alphabétique (décision de Tristan, 14/12/2026).
C.sort(key=lambda c:(-c["part"] if c["part"]>=1 else 0,c["cle"])); K=[c for c in C if c["n"]>=MIN]; H=[c for c in C if c["n"]<MIN]
def lab(p): return "Presque rien" if p<1 else f"{round(p)} %"
def rang(i): return i+1 if K[i]["part"]>=1 else 1+sum(c["part"]>=1 for c in K)
nb=lambda n:f"{n:,}".replace(","," ")
def ligne(c,i): return f'''<li><button class="rang" type="button" data-c="{e(c['cle'])}" aria-pressed="false">
<span class="num">{rang(i)}</span><span class="qui"><b>{e(c['nom'])}</b><small>{c['signales']} extrait{'s' if c['signales']>1 else ''} signalé{'s' if c['signales']>1 else ''} sur {c['n']} · {nb(c['mots'])} mots mesurés{' · mesure partielle' if c['cle']=='Mélenchon' else ' · site court' if c['n']<20 else ''}</small></span>
<span class="val{' txt' if c['part']<1 else ''}" id="v{i}">{lab(c['part'])}</span><span class="piste"><i data-v="{c['part'] if c['part']>=1 else 0}" data-n="v{i}" style="--k:{c['part'] if c['part']>=1 else 0}"></i></span></button></li>'''
tot_m=sum(c["mots"] for c in C); tot_n=sum(c["n"] for c in C)
sub={"@@LIGNES@@":"\n".join(ligne(c,i) for i,c in enumerate(K)),"@@HORS@@":"\n".join(f'<li><b>{e(c["nom"])}</b><span>{e(c["site"])}</span><p>{HORS[c["cle"]] if c["cle"] in HORS and c["n"]==2 else lab(c["part"])+" attribués à l’IA, selon Pangram, mais uniquement sur "+str(c["n"])+" extraits. C’est trop peu pour le classement, pour le moment."}</p></li>' for c in H),
"@@DATE@@":DATE,"@@MOTS@@":nb(tot_m),"@@N@@":str(tot_n),"@@SITES@@":str(len(C)),"@@JSON@@":json.dumps(C,ensure_ascii=False).replace("</","<\\/")}
URL="https://tristan.pro/promptometre/"; QUI={"@type":"Person","@id":"https://tristan.pro/#tristan-mendes-france","name":"Tristan Mendès France","url":"https://tristan.pro/","sameAs":["https://fr.wikipedia.org/wiki/Tristan_Mend%C3%A8s_France","https://www.wikidata.org/wiki/Q3539641"]}
RESUME=f"Part des textes attribuée à une IA sur les sites de campagne de {len(C)} candidats à l’élection présidentielle française de 2027, selon le détecteur Pangram : {tot_n} extraits, {nb(tot_m)} mots, mesure du {DATE}. C’est une estimation, pas une preuve."
MOTS_CLES=["présidentielle 2027","élection présidentielle 2027","intelligence artificielle","IA générative","sites de campagne","programmes des candidats","textes écrits par IA","détecteur d’IA","Pangram","ChatGPT","Promptomètre"]
# Fiches pour Google et les assistants d'IA : elles suivent les chiffres du jour.
LD={"@context":"https://schema.org","@graph":[
 {"@type":"WebPage","@id":URL,"url":URL,"name":"Le Promptomètre 2027 : la part d’IA dans les sites de campagne","description":RESUME,"inLanguage":"fr","datePublished":"2026-12-14","dateModified":ISO,"image":"https://tristan.pro/apercus/promptometre.jpg","keywords":MOTS_CLES,"author":QUI,"publisher":{"@id":QUI["@id"]},"isPartOf":{"@type":"WebSite","name":"Tristan Mendès France","url":"https://tristan.pro/"},"about":[{"@type":"Event","name":"Élection présidentielle française de 2027","startDate":"2027-04-18","endDate":"2027-05-02","location":{"@type":"Country","name":"France"}},{"@type":"Thing","name":"Intelligence artificielle générative"}],"mainEntity":{"@id":URL+"#donnees"}},
 {"@type":"Dataset","@id":URL+"#donnees","name":"Le Promptomètre 2027, données","alternateName":"Promptomètre","description":RESUME,"url":URL,"inLanguage":"fr","isAccessibleForFree":True,"datePublished":"2026-12-14","dateModified":ISO,"creator":{"@id":QUI["@id"]},"keywords":MOTS_CLES,"spatialCoverage":{"@type":"Place","name":"France"},"measurementTechnique":"Extraits de 100 à 500 mots environ, jusqu’à 30 par candidat, passés dans le détecteur Pangram 4.1","variableMeasured":[{"@type":"PropertyValue","name":"Part des mots attribuée à l’IA, selon Pangram : "+c["nom"],"value":c["part"],"minValue":c["bas"],"maxValue":c["haut"],"unitText":"%"} for c in K],"distribution":[{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":URL+"donnees.csv"},{"@type":"DataDownload","encodingFormat":"application/json","contentUrl":URL+"donnees.json"}]},
 {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Tristan Mendès France","item":"https://tristan.pro/"},{"@type":"ListItem","position":2,"name":"Le Promptomètre","item":URL}]}]}
sub["@@LD@@"]=json.dumps(LD,ensure_ascii=False).replace("</","<\\/")
md=f"""# Le Promptomètre 2027

> {RESUME} Un projet de Tristan Mendès France, journaliste et enseignant.

## Classement au {DATE}, selon Pangram

| Rang | Candidat | Part des mots attribuée à l’IA | Fourchette | Extraits | Site |
|---|---|---|---|---|---|
"""+"\n".join(f"| {rang(i)} | {c['nom']} | {lab(c['part'])} | {c['bas']} à {c['haut']} % | {c['n']} | {c['site']} |" for i,c in enumerate(K))+"""

## Hors classement (moins de 10 extraits)

"""+"\n".join(f"- {c['nom']} ({c['site']}) : {c['n']} extraits, trop peu pour classer" for c in H)+f"""

En attente, faute de texte mesurable : David Lisnard, Éric Zemmour.

## Comment lire ces chiffres

- Version bêta : les sites se remplissent encore, les chiffres vont bouger. Citer la date de mesure.
- Formule exacte : « part des mots attribuée à l’IA, selon Pangram ». Ce n’est pas une preuve qu’un candidat a utilisé une IA : un détecteur peut se tromper, et tout le site n’est pas lu.
- Sous 1 %, le score s’affiche « Presque rien » et les candidats sont à égalité, par ordre alphabétique.
- Deux candidats dont les fourchettes se chevauchent peuvent changer de place.
- Méthode : jusqu’à 30 extraits de 100 à 500 mots environ par candidat (présentation, programme tiré au sort, dernières actualités), passés dans Pangram 4.1. Discours, PDF, vidéos, agendas, infos pratiques et simples listes ne sont pas comptés.\n- Correction du 14 décembre 2026 : extraits relus, neuf retirés, 43 nettoyés et remesurés, un ajouté. [Liste des corrections]({URL}corrections.csv)
- Jean-Luc Mélenchon : mesure partielle, le site a bloqué la lecture automatique avant la fin.

## Liens

- [La page]({URL})
- [Tous les extraits (CSV)]({URL}donnees.csv)
- [Données complètes (JSON)]({URL}donnees.json)
- [Tristan Mendès France](https://tristan.pro/)
"""
(OUT/"llms.txt").write_text(md)
t=(pathlib.Path(__file__).parent/"modele.html").read_text()
for k,v in sub.items(): t=t.replace(k,v)
(OUT/"index.html").write_text(t); (OUT/"donnees.json").write_text(json.dumps({"date":ISO,"outil":"Pangram 4.1","candidats":C},ensure_ascii=False,indent=1))
with open(OUT/"donnees.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["date_mesure","candidat","type","adresse","mots","part_ia_selon_pangram","debut_extrait"])
    for c in C:
        for x in c["extraits"]: w.writerow([ISO,c["nom"],x["t"],x["u"],x["m"],x["ia"],x["d"]])
print([(c["nom"],lab(c["part"])) for c in K],tot_n,tot_m)
