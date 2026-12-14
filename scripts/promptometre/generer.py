#!/usr/bin/env python3
"""Fabrique promptometre/index.html et les données publiées à partir des résultats.
Usage : python3 scripts/promptometre/generer.py resultats.json [AAAA-MM-JJ]   (fichier rangé dans le Drive)"""
import json,sys,csv,html,pathlib,random
R=json.load(open(sys.argv[1])); RACINE=pathlib.Path(__file__).resolve().parents[2]; OUT=RACINE/"promptometre"; e=html.escape
ISO=sys.argv[2] if len(sys.argv)>2 else "2026-12-14"; MIN=10
MOIS="janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(); A,M,J=map(int,ISO.split("-")); DATE=f"{'1er' if J==1 else J} {MOIS[M-1]} {A}"
NOM={"Retailleau":("Bruno Retailleau","avecretailleau.fr"),"Polony":("Natacha Polony","npolony.fr"),"Attal":("Gabriel Attal","attalpresident.fr"),"Philippe":("Édouard Philippe",""),"Glucksmann":("Raphaël Glucksmann","glucks2027.fr"),"Mélenchon":("Jean-Luc Mélenchon","melenchon2027.fr"),"Dupont-Aignan":("Nicolas Dupont-Aignan","dupontaignan.fr"),"Arthaud":("Nathalie Arthaud","nathalie-arthaud.info"),"Le Pen":("Marine Le Pen","marinelepen.com"),"Villepin":("Dominique de Villepin","villepin.fr"),"Roussel":("Fabien Roussel","fabienroussel2027.fr"),"Riner":("Teddy Riner","riner2027.fr"),"Lisnard":("David Lisnard","lisnard2027.fr"),"Zemmour":("Éric Zemmour","ericzemmour.fr")}
NOTE={"Mélenchon":"Mesure partielle : le site a bloqué la lecture automatique avant la fin. Trois extraits seulement viennent de la présentation et du programme.","Polony":"Site court. Tous les textes exploitables de présentation, de programme et d’actualités ont été mesurés, sauf la page « État de la France », faite surtout de chiffres. L’accueil, les vidéos, la presse, les soutiens et le cahier participatif ne sont pas comptés.","Glucksmann":"Site court. Tous les textes exploitables ont été mesurés.","Retailleau":"Six extraits d’actualités seulement étaient disponibles. Le programme complète.","Dupont-Aignan":"Son site de campagne renvoie au projet de Debout la France. Seules les pages marquées « Projet 2027 » sont comptées.","Arthaud":"Site court. Les vidéos et les tracts ne sont pas comptés.","Le Pen":"Site court. Les discours et les tracts en PDF ne sont pas comptés. Pas de programme détaillé en ligne sur ce site le jour de la mesure.","Villepin":"Son site de campagne renvoie au programme publié par La France humaniste : les extraits viennent des deux sites.","Roussel":"Sept extraits utilisables."}
# Hors classement : phrase propre quand un pourcentage seul tromperait.
HORS={"Riner":"Deux textes assez longs seulement. Selon Pangram, sa lettre aux Français est attribuée à l’IA en entier, le reste de la page d’accueil pas du tout. Son entourage conteste pour la lettre. Trop peu pour classer."}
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
C.sort(key=lambda c:-c["part"]); K=[c for c in C if c["n"]>=MIN]; H=[c for c in C if c["n"]<MIN]
def lab(p): return "Rien détecté" if p==0 else "moins de 1 %" if p<1 else f"{round(p)} %"
nb=lambda n:f"{n:,}".replace(","," ")
def ligne(c,i): return f'''<li><button class="rang" type="button" data-c="{e(c['cle'])}" aria-pressed="false">
<span class="num">{i+1}</span><span class="qui"><b>{e(c['nom'])}</b><small>{c['signales']} extrait{'s' if c['signales']>1 else ''} signalé{'s' if c['signales']>1 else ''} sur {c['n']} · {nb(c['mots'])} mots mesurés{' · mesure partielle' if c['cle']=='Mélenchon' else ' · site court' if c['n']<20 else ''}</small></span>
<span class="val{' txt' if c['part']<1 else ''}" id="v{i}">{lab(c['part'])}</span><span class="piste"><i data-v="{c['part']}" data-n="v{i}" style="--k:{c['part']}"></i></span></button></li>'''
tot_m=sum(c["mots"] for c in C); tot_n=sum(c["n"] for c in C)
sub={"@@LIGNES@@":"\n".join(ligne(c,i) for i,c in enumerate(K)),"@@HORS@@":"\n".join(f'<li><b>{e(c["nom"])}</b><span>{e(c["site"])}</span><p>{HORS[c["cle"]] if c["cle"] in HORS and c["n"]==2 else lab(c["part"])+" attribués à l’IA, selon Pangram, mais sur "+str(c["n"])+" extraits seulement : trop peu pour classer."}</p></li>' for c in H),
"@@DATE@@":DATE,"@@MOTS@@":nb(tot_m),"@@N@@":str(tot_n),"@@SITES@@":str(len(C)),"@@JSON@@":json.dumps(C,ensure_ascii=False).replace("</","<\\/")}
t=(pathlib.Path(__file__).parent/"modele.html").read_text()
for k,v in sub.items(): t=t.replace(k,v)
(OUT/"index.html").write_text(t); (OUT/"donnees.json").write_text(json.dumps({"date":ISO,"outil":"Pangram 4.1","candidats":C},ensure_ascii=False,indent=1))
with open(OUT/"donnees.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f,delimiter=";"); w.writerow(["date_mesure","candidat","type","adresse","mots","part_ia_selon_pangram","debut_extrait"])
    for c in C:
        for x in c["extraits"]: w.writerow([ISO,c["nom"],x["t"],x["u"],x["m"],x["ia"],x["d"]])
print([(c["nom"],lab(c["part"])) for c in K],tot_n,tot_m)
