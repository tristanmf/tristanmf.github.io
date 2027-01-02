#!/usr/bin/env python3
"""Fabrique promptometre/index.html et les données publiées à partir des résultats.
Usage : python3 scripts/promptometre/generer.py resultats.json [AAAA-MM-JJ]   (fichier rangé dans le Drive)"""
import json,sys,csv,html,pathlib,random
R=json.load(open(sys.argv[1])); RACINE=pathlib.Path(__file__).resolve().parents[2]; OUT=RACINE/"promptometre"; e=html.escape
ISO=sys.argv[2] if len(sys.argv)>2 else "2026-12-14"; MIN=3000  # mots mesurés pour être classé (seuil fixé avant les mesures, 14/12/2026)
MOIS="janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(); A,M,J=map(int,ISO.split("-")); DATE=f"{'1er' if J==1 else J} {MOIS[M-1]} {A}"
NOM={"Retailleau": ["Bruno Retailleau", "avecretailleau.fr"], "Polony": ["Natacha Polony", "npolony.fr"], "Attal": ["Gabriel Attal", "attalpresident.fr"], "Philippe": ["Édouard Philippe", "edouardphilippe.fr"], "Glucksmann": ["Raphaël Glucksmann", "glucks2027.fr"], "Mélenchon": ["Jean-Luc Mélenchon", "melenchon2027.fr"], "Dupont-Aignan": ["Nicolas Dupont-Aignan", "dupontaignan.fr"], "Arthaud": ["Nathalie Arthaud", "nathalie-arthaud.info"], "Le Pen": ["Marine Le Pen", "marinelepen.com"], "Villepin": ["Dominique de Villepin", "lafrancehumaniste.fr"], "Roussel": ["Fabien Roussel", "fabienroussel2027.fr"], "Riner": ["Teddy Riner", "riner2027.fr"], "Lisnard": ["David Lisnard", "unenouvelleenergie.fr"], "Zemmour": ["Éric Zemmour", "ericzemmour.fr"]}
# Candidats absents des sondages récents (moins de deux instituts en 45 jours) : même mesure, liste à part.
AUTRES={"Dubuisson": ["Emmanuel Dubuisson", "dubuisson2027.fr"], "Samis": ["Tristan Samis", "uneautrevoix2027.fr"], "Revillon d'Apreval": ["Rémi Revillon d’Apreval", "2027.odanie.org"], "Cazeneuve": ["Bernard Cazeneuve", "la-convention.fr"], "Egger": ["Clara Egger", "solutiondemocratique.fr"], "Becht": ["Olivier Becht", "becht2027.fr"], "Chevé": ["Joël Chevé", "joelcheve.fr"], "Branco": ["Juan Branco", "ruches.org"], "Mikolajczak": ["Antoine Mikolajczak", "parti-equinoxe.fr"], "Batho": ["Delphine Batho", "delphinebatho.fr"], "Labib": ["Selma Labib", "npa-revolutionnaires.org"], "Mathieu": ["Benoît Mathieu", "benoitmathieu2027.fr"], "Lalanne": ["Francis Lalanne", "dieudolalanne2027.com"], "Mlekuz": ["Manolo Mlekuz", "trajectoire2027.fr"], "Kazib": ["Anasse Kazib", "anasse2027.fr"], "Markovic": ["Mira Markovic", "parti-animaliste.fr"], "Bertrand": ["Xavier Bertrand", "nousfrance.fr"], "Juving-Brunet": ["Alexandre Juving-Brunet", "ajb2027.fr"]}
NOTE={"Polony": "Une seule page fait 60 % des mots analysés, c’est son programme sur les Outre-mer. Sans elle, son score descend à 43 %. Ne sont pas comptés les témoignages de son cahier citoyen et les messages de soutien.", "Retailleau": "Un discours, celui de sa déclaration de candidature, n’est pas compté.", "Lisnard": "On attend l’ouverture de son site de campagne. En attendant, les textes viennent de son parti, Nouvelle Énergie.", "Attal": "Ne sont pas comptés les pages de son équipe et les résumés.", "Roussel": "Juste au-dessus du seuil des 3 000 mots.", "Dupont-Aignan": "Son site renvoie au projet de Debout la France, et donc seules les pages dédiées au projet 2027 sont comptées.", "Le Pen": "Au jour de la mesure, pas de programme détaillé en ligne sur son site. Ses grands discours et ses tracts ne sont pas comptés.", "Villepin": "L’essentiel des textes vient de La France humaniste, où son programme et ses chroniques sont publiés. On ne compte pas son discours de la Sorbonne.", "Mélenchon": "Sont comptés son livre-programme, les plans thématiques, les communiqués et sa lettre. Sont exclues ses archives de 2022-2025, comme les accords écrits avec d’autres partis.", "Arthaud": "Les tracts et les vidéos ne sont pas comptés.", "Glucksmann": "Ne sont pas comptées les pages pratiques et de meeting.", "Cazeneuve": "Un seul texte analysé, sa longue « Lettre aux Français ».", "Egger": "L’essentiel des textes analyse surtout les programmes des autres candidats.", "Batho": "Ne sont pas comptés les entretiens à la radio, à la télé et dans la presse.", "Labib": "L’essentiel de ses textes vient du site de son parti. Les discours de meeting ne sont pas comptés.", "Mikolajczak": "Les textes viennent des pages 2027 de son parti, Équinoxe."}
HORS={"Riner": "Sa lettre aux Français, selon Pangram, est considérée comme de l’IA. Son équipe conteste (<a href=\"https://www.presse-citron.net/100-ia-teddy-riner-fait-rediger-lettre-aux-francais-chatgpt/\" rel=\"noopener\">Presse-citron</a>)."}
# Ont renoncé : hors classement et hors totaux, dernier score gardé pour mémoire (décision de Tristan, 31/12/2026).
RENONCE={"Cazeneuve": ("18 décembre 2026","Il soutient Raphaël Glucksmann","https://lcp.fr/actualites/presidentielle-2027-bernard-cazeneuve-officialise-son-soutien-a-la-candidature-de","LCP")}
CAT={"presentation":"Présentation","programme":"Programme","actualite":"Actualités"}
def part(L): 
    m=sum(r["mots"] for r in L); return sum(r["mots"]*r["ia"] for r in L)/m if m else None
# Évolution (16/12/2026) : un point par jour de mesure, tiré de historique.csv, rangé à côté de resultats.json.
HIST={}
_h=pathlib.Path(sys.argv[1]).resolve().parent/"historique.csv"
if _h.exists():
    for _r in csv.DictReader(open(_h)):
        if _r["date"]<=ISO: HIST.setdefault(_r["candidat"],[]).append({"d":_r["date"],"p":float(_r["part_ia"]),"b":float(_r["bas"]),"h":float(_r["haut"]),"n":int(_r["extraits"]),"m":int(_r["mots"])})
C=[]
for c,(nom,site) in {**NOM,**AUTRES}.items():
    L=[r for r in R if r["cand"]==c]
    if not L: continue
    C.append({"cle":c,"nom":nom,"site":site,"part":round(part(L),1),"mots":sum(r["mots"] for r in L),"n":len(L),"pages":len({r["url"] for r in L}),"groupe":"renonce" if c in RENONCE else ("A" if c in NOM else "B") if sum(r["mots"] for r in L)>=MIN else "petit","signales":sum(r["ia"]>=50 for r in L),"note":NOTE.get(c,""),"histo":sorted(HIST.get(c,[]),key=lambda x:x["d"]),
      "types":[{"nom":CAT[k],"n":len(X),"part":None if not X else round(part(X))} for k in CAT for X in [[r for r in L if r["cat"]==k]]],
      "extraits":[{"t":CAT[r["cat"]],"u":r["url"],"m":r["mots"],"ia":r["ia"],"d":" ".join(r["texte"].split()[:12])+"…"} for r in L]})
# Sous 1 %, Pangram ne distingue pas un score de zéro : égalité, par ordre alphabétique (décision de Tristan, 14/12/2026).
C.sort(key=lambda c:(-c["part"] if c["part"]>=1 else 0,c["cle"])); ACTIFS=[c for c in C if c["groupe"]!="renonce"]; Z=[c for c in C if c["groupe"]=="renonce"]; K=[c for c in C if c["groupe"]=="A"]; B=[c for c in C if c["groupe"]=="B"]; H=sorted((c for c in C if c["groupe"]=="petit"),key=lambda c:(c["cle"] not in NOM,-c["mots"]))
def lab(p): return "Presque rien" if p<1 else f"{round(p)} %"
def rang(i,K=K): return i+1 if K[i]["part"]>=1 else 1+sum(c["part"]>=1 for c in K)
nb=lambda n:f"{n:,}".replace(","," ")
s_=lambda n:"s" if n>1 else ""
def ligne(c,i,K=K,p="v"): return f'''<li><button class="rang" type="button" data-c="{e(c['cle'])}" aria-pressed="false">
<span class="num">{rang(i,K)}</span><span class="qui"><b>{e(c['nom'])}</b><small><strong>{nb(c['mots'])} mots analysés</strong> · {c['pages']} page{s_(c['pages'])}{' · site du parti' if c['cle'] in PARTI else ''}</small></span>
<span class="val{' txt' if c['part']<1 else ''}" id="{p}{i}">{lab(c['part'])}</span><span class="piste"><i data-v="{c['part'] if c['part']>=1 else 0}" data-n="{p}{i}" style="--k:{c['part'] if c['part']>=1 else 0}"></i></span></button></li>'''
PARTI={"Lisnard","Egger","Mikolajczak","Labib","Markovic","Cazeneuve"}
def petit(c): return f'''<li><b>{e(c["nom"])}</b><span>{e(c["site"])}</span><p>{lab(c["part"]) if c["part"]>=1 else "Rien détecté" if c["part"]==0 else "Moins de 1 %"}{" attribués à l’IA" if c["part"]>=1 else ""} sur {nb(c["mots"])} mots seulement. {HORS.get(c["cle"],"")}</p></li>'''
def renonce(c):
    d,quoi,u,src=RENONCE[c["cle"]]; return f'''<li><b>{e(c["nom"])}</b><span>{e(c["site"])}</span><p>A renoncé le {d}. {quoi} (<a href="{u}" rel="noopener">{src}</a>). Dernier score : {lab(c["part"])} sur {nb(c["mots"])} mots.</p></li>'''
tot_m=sum(c["mots"] for c in ACTIFS); tot_n=sum(c["n"] for c in ACTIFS)
sub={"@@LIGNES@@":"\n".join(ligne(c,i) for i,c in enumerate(K)),"@@AUTRES@@":"\n".join(ligne(c,i,B,"w") for i,c in enumerate(B)),"@@HORS@@":"\n".join(petit(c) for c in H),
"@@DATE@@":DATE,"@@MOTS@@":nb(tot_m),"@@N@@":str(tot_n),"@@SITES@@":str(len(ACTIFS)),"@@RENONCE@@":f'<section><h2>Ont renoncé</h2><p class="sous">Plus candidats, donc hors classement et plus mesurés.</p><ul class="petits">{"".join(renonce(c) for c in Z)}</ul></section>' if Z else "","@@JSON@@":json.dumps(C,ensure_ascii=False).replace("</","<\\/")}
URL="https://tristan.pro/promptometre/"; QUI={"@type":"Person","@id":"https://tristan.pro/#tristan-mendes-france","name":"Tristan Mendès France","url":"https://tristan.pro/","sameAs":["https://fr.wikipedia.org/wiki/Tristan_Mend%C3%A8s_France","https://www.wikidata.org/wiki/Q3539641"]}
RESUME=f"Part des textes attribuée à une IA sur les sites de campagne de {len(ACTIFS)} candidats à l’élection présidentielle française de 2027, selon le détecteur Pangram : {nb(tot_m)} mots analysés, mesure du {DATE}. C’est une estimation, pas une preuve."
MOTS_CLES=["présidentielle 2027","élection présidentielle 2027","intelligence artificielle","IA générative","sites de campagne","programmes des candidats","textes écrits par IA","détecteur d’IA","Pangram","ChatGPT","Promptomètre"]
# Fiches pour Google et les assistants d'IA : elles suivent les chiffres du jour.
LD={"@context":"https://schema.org","@graph":[
 {"@type":"WebPage","@id":URL,"url":URL,"name":"Le Promptomètre 2027 : la part d’IA dans les sites de campagne","alternateName":["Le Promptomètre","promptometre.fr"],"sameAs":["https://promptometre.fr/"],"description":RESUME,"inLanguage":"fr","datePublished":"2026-12-14","dateModified":ISO,"image":"https://tristan.pro/apercus/promptometre.jpg","keywords":MOTS_CLES,"author":QUI,"publisher":{"@id":QUI["@id"]},"isPartOf":{"@type":"WebSite","name":"Tristan Mendès France","url":"https://tristan.pro/"},"about":[{"@type":"Thing","name":"Élection présidentielle française de 2027","sameAs":"https://fr.wikipedia.org/wiki/%C3%89lection_pr%C3%A9sidentielle_fran%C3%A7aise_de_2027"},{"@type":"Thing","name":"Intelligence artificielle générative"}],"mainEntity":{"@id":URL+"#donnees"}},
 {"@type":"Dataset","@id":URL+"#donnees","name":"Le Promptomètre 2027, données","alternateName":"Promptomètre","description":RESUME,"url":URL,"inLanguage":"fr","isAccessibleForFree":True,"license":"https://creativecommons.org/licenses/by/4.0/","datePublished":"2026-12-14","dateModified":ISO,"creator":{"@id":QUI["@id"]},"keywords":MOTS_CLES,"spatialCoverage":{"@type":"Place","name":"France"},"measurementTechnique":"Lecture complète des textes politiques publiés sur chaque site, passés dans le détecteur Pangram (version 4.1 jusqu’au 23 décembre 2026, version 4.2 ensuite)","variableMeasured":[{"@type":"PropertyValue","name":"Part des mots attribuée à l’IA, selon Pangram : "+c["nom"],"value":c["part"],"unitText":"%"} for c in K],"distribution":[{"@type":"DataDownload","encodingFormat":"text/csv","contentUrl":URL+"donnees.csv"},{"@type":"DataDownload","encodingFormat":"application/json","contentUrl":URL+"donnees.json"},{"@type":"DataDownload","name":"Évolution des scores, mesure après mesure","encodingFormat":"text/csv","contentUrl":URL+"evolution.csv"}]},
 {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Tristan Mendès France","item":"https://tristan.pro/"},{"@type":"ListItem","position":2,"name":"Le Promptomètre","item":URL}]}]}
# Contrôle « sans les textes courts » (ajouté le 15/12/2026, après des remarques sur Bluesky)
def _pond(xs):
    m=sum(x["m"] for x in xs); return (sum(x["m"]*x["ia"] for x in xs)/m if m else None, m, len(xs))
def _pc(v): return "—" if v is None else ("presque rien" if v<1 else f"{round(v)}\u202f%")
_tous=[x for c in ACTIFS for x in c["extraits"]]; _court=sum(x["m"] for x in _tous if x["m"]<300)*100/max(1,sum(x["m"] for x in _tous))
_lig="".join(f'<tr><td>{c["nom"]}</td><td class="n">{_pc(c["part"])}</td><td class="n">{_pc(_pond([x for x in c["extraits"] if x["m"]>=300])[0])}</td><td class="n">{_pond([x for x in c["extraits"] if x["m"]>=300])[1]:,}</td></tr>'.replace(",","\u202f") for c in K)
_lim=[]
for c in K:
    s5,m5,n5=_pond([x for x in c["extraits"] if x["m"]>=500])
    if c["mots"]>=10000 and m5<0.3*c["mots"]:
        _lim.append(f"le site de {c['nom']} est fait surtout de fiches de 300 à 500 mots : avec un seuil à 500 mots, il ne resterait que {n5} textes, et son score passerait à {_pc(s5)}")
sub["@@COURTS@@"]=(f'<h3>Et sans les textes courts ?</h3><p>Les détecteurs sont moins sûrs sur les textes courts. Les textes de moins de 100 mots sont déjà écartés, et chaque texte pèse selon sa longueur. Ceux de moins de 300 mots font {round(_court)}\u202f% des mots analysés. Si on les retire aussi, le classement bouge peu.</p>'
  f'<details><summary>Voir le tableau</summary><div class="tab"><table><thead><tr><th>Candidat</th><th class="n">Tous les textes</th><th class="n">Sans les textes de moins de 300 mots</th><th class="n">Mots restants</th></tr></thead><tbody>{_lig}</tbody></table></div></details>'
  +(f'<p>Une limite à connaître : {"; ".join(_lim)}.</p>' if _lim else ''))
sub["@@LD@@"]=json.dumps(LD,ensure_ascii=False).replace("</","<\\/")
md=f"""# Le Promptomètre 2027

> {RESUME} Un projet de Tristan Mendès France, podcasteur et enseignant.

## Classement au {DATE}, selon Pangram

Candidats testés par au moins deux instituts de sondage dans les 45 derniers jours, avec au moins 3 000 mots publiés.

| Rang | Candidat | Part des mots attribuée à l’IA | Mots analysés | Pages | Site |
|---|---|---|---|---|---|
"""+"\n".join(f"| {rang(i)} | {c['nom']} | {lab(c['part'])} | {nb(c['mots'])} | {c['pages']} | {c['site']} |" for i,c in enumerate(K))+"""

## Candidats absents des sondages récents

| Candidat | Part des mots attribuée à l’IA | Mots analysés | Site |
|---|---|---|---|
"""+"\n".join(f"| {c['nom']} | {lab(c['part'])} | {nb(c['mots'])} | {c['site']} |" for c in B)+"""

## Très peu de texte (moins de 3 000 mots), hors classement

"""+"\n".join(f"- {c['nom']} ({c['site']}) : {lab(c['part'])} sur {nb(c['mots'])} mots, chiffre fragile" for c in H)+("\n\n## Ont renoncé, hors classement\n\n"+"\n".join(f"- {c['nom']} ({c['site']}) : a renoncé le {RENONCE[c['cle']][0]}. Dernier score : {lab(c['part'])} sur {nb(c['mots'])} mots ([{RENONCE[c['cle']][3]}]({RENONCE[c['cle']][2]}))" for c in Z) if Z else "")+f"""

## L’objectif

Sensibiliser aux usages de l’IA et inciter les équipes de campagne à être transparentes sur leurs usages. Le but n’est pas de les afficher. Ce site a lui-même été fait avec de l’IA, avec des textes retravaillés ensuite par Tristan Mendès France.

## Comment lire ces chiffres

- Version bêta : les sites se remplissent encore, les chiffres vont bouger. Citer la date de mesure et le nombre de mots analysés.
- Formule exacte : « part des mots attribuée à l’IA, selon Pangram ». Ce n’est pas une preuve qu’un candidat a utilisé une IA : un détecteur peut se tromper.
- Sous 1 %, le score s’affiche « Presque rien » et les candidats sont à égalité, par ordre alphabétique.
- Méthode : tous les textes politiques publiés sur le site sont lus, sans tirage au sort, et passés dans Pangram (version 4.1 jusqu’au 23 décembre 2026, version 4.2 ensuite). D’une version à l’autre, le score d’un même texte peut changer nettement. Une phrase répétée ne compte qu’une fois. Ne sont pas comptés : discours, PDF, vidéos, agendas, infos pratiques, simples listes, textes d’autres personnes, textes d’avant 2025.

- Contrôle : sans les textes de moins de 300 mots ({round(_court)} % des mots), le classement bouge peu ; tableau sur la page, section « Et sans les textes courts ? ».

## Liens

- [La page]({URL}), aussi à l’adresse courte https://promptometre.fr
- [Tous les textes mesurés (CSV)]({URL}donnees.csv)
- [Données complètes (JSON)]({URL}donnees.json)
- [Les scores, mesure après mesure (CSV)]({URL}evolution.csv)
- [Tristan Mendès France](https://tristan.pro/)
"""
(OUT/"llms.txt").write_text(md)
t=(pathlib.Path(__file__).parent/"modele.html").read_text()
for k,v in sub.items(): t=t.replace(k,v)
(OUT/"index.html").write_text(t)
with open(OUT/"evolution.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["date_mesure","candidat","part_ia_selon_pangram","marge_basse","marge_haute","textes","mots"])
    for c in C:
        for x in c["histo"]: w.writerow([x["d"],c["nom"],x["p"],x["b"],x["h"],x["n"],x["m"]])
(OUT/"donnees.json").write_text(json.dumps({"date":ISO,"outil":"Pangram (version 4.1 jusqu’au 23 décembre 2026, version 4.2 ensuite)","candidats":C},ensure_ascii=False,indent=1))
with open(OUT/"donnees.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["date_mesure","candidat","type","adresse","mots","part_ia_selon_pangram","debut_extrait"])
    for c in C:
        for x in c["extraits"]: w.writerow([ISO,c["nom"],x["t"],x["u"],x["m"],x["ia"],x["d"]])
print([(c["nom"],lab(c["part"])) for c in K],tot_n,tot_m)
