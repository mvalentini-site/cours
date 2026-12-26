"""Génère une page sobre par chapitre : NIVEAU/chXX-titre/index.html.

Usage :  python generer_chapitres.py [--drive "G:/Mon Drive"] [1ere-spe 5eme 4eme]

Source : le fichier « Liens de partage.md » de chaque dossier de chapitre du Drive
(« 00 1ère », « 00 5ème », « 00 4ème »). Chaque page liste les documents du chapitre,
sans onglets ni étapes : Cours, Activités (énoncé et corrigé), Ateliers, Exercices, Autres.
Style : assets/css/parcours.css + assets/css/documents.css.

Exclus : plans de travail et fiches de suivi, évaluations, consignes de correction,
sources (.tex, .html, .md), vidéos brutes (.avi), fichiers de logiciels, dossiers techniques.
Pour 1ere-spe, le script met aussi à jour le champ « file » de data/sommaire-1ere-spe.json.
"""
import hashlib
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

SITE = Path(__file__).resolve().parent

NIVEAUX = {
    "1ere-spe": {"dossier": "00 1ère", "classe": "niveau-1spe", "nom": "1res Spé",
                 "kicker": "Physique-chimie · 1re Spécialité", "chapitres": None},
    "5eme": {"dossier": "00 5ème", "classe": "niveau-5e", "nom": "5ème",
             "kicker": "Physique-chimie · 5ème", "chapitres": None},
    # "chapitres" : None = tous, ou un ensemble de numéros à publier, par exemple {"02", "03"}
    "4eme": {"dossier": "00 4ème", "classe": "niveau-4e", "nom": "4ème",
             "kicker": "Physique-chimie · 4ème", "chapitres": None},
}

EXCLUS = re.compile(
    r"^(\.|audios|[a-g]\d\.jpg$|eval|éval|evaluation|évaluation|corrig[ée] [ée]val|consigne de correction|da - |valeurs |"
    r"r[ée]sul?tats|capture\b|\d[a-z]{1,2}\.pdf$|exercices?[ _]not[ée]|exo[ _]not[ée]|corrig[ée] exercices not[ée]s|rattrapage|bilan[ _](ch|exo|[ée]val)|exo\d+[ _]sujets|tp 📁$|chapitre \d+ - exercices not[ée]s|fiche mat[ée]riel|img|archives?\b|sources?\b|ancien\b|claude outputs|"
    r"plan de travail|plan_de_travail|plan ateliers|pdt|comp[ée]tences|tableaux?[ _]comp|fiche (de )?suivi)"
    r"|\(1\)\.\w+$|exercices? not[ée]s?|\(proposition\)|^\d[a-z]{1,2}( 📁)?$|\.(tex|html|md|avi|lab|h5p|sty|log|aux)$", re.I)

FORMATS = {
    ".pdf": "PDF", ".docx": "Word", ".odt": "ODT", ".mp4": "Vidéo", ".py": "Python", ".txt": "Texte",
    ".jpg": "Image", ".jpeg": "Image", ".png": "Image",
}

RUBRIQUES = {  # dans l'ordre d'affichage ; les activités se placent après « cours »
    "cours": "Cours",
    "atelier": "Ateliers",
    "exo": "Exercices et corrigés",
    "autre": "Autres documents",
}

# « Act 7A », « Act_1E », « Ac 15C », « Fiche_eval_groupe_Act1D », « Protocole Activité 4B »
# et les activités courtes « Activité 3.1 - Les réactions de l'airbag »
CLE_ACT = re.compile(r"(?<![a-z])(?:act|ac|activit[ée])[ _]?(\d{1,2}(?:[a-z]|\.\d))(?![a-z0-9])", re.I)
CLE_DIAPO = re.compile(r"^diapo\s+((?:\d{1,2}\.\d(?:\s*(?:et|,|-)\s*)?)+)", re.I)
PREFIXE_ACT = re.compile(r"^(?:act|ac|activit[ée])[ _]?\d{1,2}(?:[a-z]|\.\d)[ _-]*", re.I)


def rubrique(nom, url):
    n = nom.lower()
    if (re.search(r"exercices|\bexos?\b|corrig[ée] des|corrig[ée] td|corrige_|flash test|devoir maison|qcm", n)
            or re.match(r"^(td |exo|sujet |ece_|pc-gene|1gen_|pcm_|\d{4}_\d\d_dr)", n)):
        return "exo"
    if (re.match(r"^(fs |fr |cours|fiche de cours|ft ?\d?|fte |fm |fiche m[ée]thode|outil math|vid[ée]os?|seance_|diapo|chapitre \d|le[cç]on)", n)
            or "_vid_" in n or n.endswith(".mp4") or "/presentation/" in url):
        return "cours"
    if re.match(r"^ateliers?\b", n):
        return "atelier"
    return "autre"


def format_de(nom, url):
    ext = Path(nom).suffix.lower()
    if ext in FORMATS:
        return FORMATS[ext]
    if "/folders/" in url:
        return "Dossier"
    if "/presentation/" in url:
        return "Slides"
    if "/document/" in url:
        return "Google Doc"
    return "Lien"


def titre_affiche(nom):
    t = Path(nom).stem if Path(nom).suffix.lower() in FORMATS else nom
    return re.sub(r"\s+", " ", t.replace("_", " ").replace("📁", "")).strip()


def est_corrige(nom):
    return bool(re.search(r"corrig", nom, re.I))


def lire_chapitre(dossier):
    docs = []
    for ligne in (dossier / "Liens de partage.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(.+?)\s*\|\s*(https://\S+?)\s*\|$", ligne)
        if m and not EXCLUS.search(m.group(1)):
            docs.append(m.groups())
    return docs


def date_releve(dossier):
    m = re.search(r"relevé du (\d\d/\d\d/\d{4})", (dossier / "Liens de partage.md").read_text(encoding="utf-8"))
    return m.group(1) if m else ""


def piece(nom, url):
    corr = est_corrige(nom)
    titre = titre_affiche(nom)
    if corr:  # le badge « Corrigé » remplace la mention entre parenthèses
        titre = re.sub(r"\s*\(corrig[ée]\)", "", titre, flags=re.I)
    return (f'        <a class="piece{" corrige" if corr else ""}" href="{html.escape(url)}" '
            f'target="_blank" rel="noopener"><span class="nom">{html.escape(titre)}</span>'
            f'<span class="fmt">{format_de(nom, url)}</span></a>')


def pieces(docs):
    docs = sorted(docs, key=lambda d: (est_corrige(d[0]), titre_affiche(d[0]).lower()))
    return '      <div class="pieces">\n' + "\n".join(piece(*d) for d in docs) + "\n      </div>"


def titre_activite(cle, docs):
    """« Activité 7A Représenter une molécule », d'après l'énoncé (fichier « Act … » non corrigé)."""
    noms = [titre_affiche(nom) for nom, _ in docs]
    candidats = [(nom, PREFIXE_ACT.sub("", titre_affiche(nom))) for nom, _ in docs
                 if PREFIXE_ACT.match(nom) and not est_corrige(nom)]
    candidats = [(nom, reste) for nom, reste in candidats if reste]
    reste = min(candidats, key=lambda c: (
        not any(n.startswith(titre_affiche(c[0])) and est_corrige(n) for n in noms),
        not c[0].lower().endswith(".docx"), len(c[1])))[1] if candidats else ""
    reste = re.sub(r"\s*-\s*20\d\d.*$", "", reste)
    return f"Activité {cle} · {reste[:1].upper()}{reste[1:]}".strip(" ·")


def outils_par_chapitre():
    """Outils interactifs à proposer dans chaque chapitre : champ « chapitres » de PAGES.outils dans index.html."""
    par = {}
    for ligne in (SITE / "index.html").read_text(encoding="utf-8").splitlines():
        m = re.search(r"file:'(Outils/[^']+)', title:'((?:[^'\\]|\\.)*)', sub:'((?:[^'\\]|\\.)*)'.*chapitres:\[([^\]]*)\]", ligne)
        if m and not ligne.lstrip().startswith("//"):
            fichier, titre, sous = (x.replace("\\'", "'") for x in m.groups()[:3])
            rub = "cours" if "rubrique:'cours'" in ligne else "outils"  # flashcards : rangées dans « Cours »
            for ch in re.findall(r"'([^']+)'", m.group(4)):
                par.setdefault(ch, []).append((fichier, titre, sous, rub))
    return par


def carte_outil(f, t, s, fmt="Outil"):
    return (f'        <a class="piece outil" href="../../{html.escape(f)}"><span class="nom"><b>{html.escape(t)}</b>'
            f'<small>{html.escape(s)}</small></span><span class="fmt">{fmt}</span></a>')


def bloc_outils(outils):
    cartes = "\n".join(carte_outil(f, t, s) for f, t, s in outils)
    return ('    <section class="rubrique outils">\n      <h2>Outils interactifs</h2>\n'
            f'      <div class="pieces">\n{cartes}\n      </div>\n    </section>')


def corps(docs, outils=()):
    revisions = [o[:3] for o in outils if o[3] == "cours"]
    outils = [o[:3] for o in outils if o[3] != "cours"]
    groupes = {c: [] for c in RUBRIQUES}
    activites = {}
    for nom, url in docs:
        m = CLE_ACT.search(nom)
        if m and not re.search(r"corrig[ée] des", nom, re.I):
            activites.setdefault(m.group(1).upper(), []).append((nom, url))
        else:
            groupes[rubrique(nom, url)].append((nom, url))

    def section(cle, titre, contenu):
        return f'    <section class="rubrique {cle}">\n      <h2>{html.escape(titre)}</h2>\n{contenu}\n    </section>'

    blocs = []
    if activites:
        ordre = sorted(activites, key=lambda k: (int(re.match(r"\d+", k).group()), k))
        # « Diapo 3.1 et 3.2 - … » : placé à côté des activités qu'il accompagne, sur deux colonnes
        diapos = {}
        for d in list(groupes["cours"]):
            m = CLE_DIAPO.match(d[0])
            cles = [c for c in re.findall(r"\d{1,2}\.\d", m.group(1)) if c in activites] if m else []
            if cles:
                diapos.setdefault(cles[0], []).append((d, len(cles)))
                groupes["cours"].remove(d)
        lignes = []
        for n, cle in enumerate(ordre, 1):
            bloc = (f'<h3>{html.escape(titre_activite(cle, activites[cle]))}</h3>\n'
                    + pieces(activites[cle]))
            if not diapos:
                lignes.append("      " + bloc)
                continue
            lignes.append(f'      <div class="duo-act" style="grid-row:{n}">\n      {bloc}\n      </div>')
            if cle in diapos:
                portee = max(p for _, p in diapos[cle])
                lignes.append(f'      <div class="duo-diapo" style="grid-row:{n} / span {portee}">\n'
                              f'      <h3>Diaporama</h3>\n' + pieces([d for d, _ in diapos[cle]]) + '\n      </div>')
        contenu = "\n".join(lignes)
        if diapos:
            contenu = f'      <div class="duo">\n{contenu}\n      </div>'
        blocs.append(section("act", "Activités", contenu))
    if groupes["cours"] or revisions:
        contenu = pieces(groupes["cours"]) if groupes["cours"] else ""
        if revisions:
            cartes = "\n".join(carte_outil(f, t, s, "Révision") for f, t, s in revisions)
            contenu = (contenu + "\n" if contenu else "") + f'      <div class="pieces">\n{cartes}\n      </div>'
        blocs.insert(0, section("cours", RUBRIQUES["cours"], contenu))
    if outils:
        blocs.append(bloc_outils(outils))
    for c in ("atelier", "exo", "autre"):
        if groupes[c]:
            blocs.append(section(c, RUBRIQUES[c], pieces(groupes[c])))
    return "\n\n".join(blocs)


# Le menu de l'accueil (TABS_LEFT et TABS_RIGHT de index.html) : même barre, même place sur toutes les pages
MENU = [("accueil", "Accueil"), ("1ere-spe", "1res Spé"), ("1ere-ens", "Ens. Sci."), ("5eme", "5ème"),
        ("4eme", "4ème"), ("outils", "Outils"), ("actus", "Actus"), None,
        ("postbac", "Post Bac."), ("profs", "Profs"), ("apropos", "À propos")]


def menu(niveau):
    return "\n".join(
        '    <span class="sep" aria-hidden="true"></span>' if e is None else
        f'    <a href="../../index.html#{e[0]}"' + (' aria-current="page"' if e[0] == niveau else "") + f'>{e[1]}</a>'
        for e in MENU)


def version(css):
    """Empreinte de la feuille de style, ajoutée au lien : le navigateur recharge le style dès qu'il change."""
    f = SITE / "assets" / "css" / css
    return hashlib.md5(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8] if f.exists() else "1"


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("’", "'").replace("\u202f", " "))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def chapitres_de(racine):
    for d in sorted(racine.iterdir(), key=lambda p: p.name):
        m = re.match(r"^(\d\d)\s(?:\(Partie (\d)\) )?(.+)$", d.name)
        if d.is_dir() and m and (d / "Liens de partage.md").exists():
            num, partie, titre = m.groups()
            yield d, num, partie, titre


def generer(niveau, drive):
    cfg = NIVEAUX[niveau]
    produits = {}
    outils = outils_par_chapitre()
    for d, num, partie, titre in chapitres_de(drive / cfg["dossier"]):
        if cfg["chapitres"] is not None and num not in cfg["chapitres"]:
            continue
        docs = lire_chapitre(d)
        if not docs:
            continue
        ident = f"ch{num}" + ("b" if partie == "2" else "")
        chemin = f"{niveau}/{ident}-{slug(titre)}/index.html"
        numero = f"Chapitre {int(num)}" + (f" · partie {partie}" if partie else "")
        page = (GABARIT.replace("{{TITRE}}", html.escape(titre)).replace("{{NUMERO}}", numero)
                .replace("{{CLASSE}}", cfg["classe"]).replace("{{NIVEAU}}", niveau)
                .replace("{{NOM_NIVEAU}}", cfg["nom"]).replace("{{KICKER}}", cfg["kicker"])
                .replace("{{V_PARCOURS}}", version("parcours.css")).replace("{{V_DOCUMENTS}}", version("documents.css"))
                .replace("{{MENU}}", menu(niveau)).replace("{{RELEVE}}", date_releve(d)).replace("{{CORPS}}", corps(docs, outils.get(f"{niveau}/{ident[2:]}", ()))))
        sortie = SITE / chemin
        sortie.parent.mkdir(parents=True, exist_ok=True)
        sortie.write_text(page, encoding="utf-8", newline="\n")
        produits[(num, partie)] = chemin
        print(f"{chemin} : {len(docs)} documents")
    if niveau == "1ere-spe":
        maj_sommaire(produits)
    return produits


def maj_sommaire(produits):
    """Pointe chaque chapitre du sommaire 1res Spé vers sa page et le rend visible."""
    f = SITE / "data" / "sommaire-1ere-spe.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    for e in data["sommaire"]:
        if "num" not in e:
            continue
        m = re.search(r"(\d)", e.get("partie", ""))
        cle = (e["num"], m.group(1) if m else None)
        if cle in produits:
            e["file"] = produits[cle]
            e["hidden"] = False
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


GABARIT = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{NUMERO}} – {{TITRE}}</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,300;12..96,400;12..96,500;12..96,600;12..96,800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../assets/css/parcours.css?v={{V_PARCOURS}}">
<link rel="stylesheet" href="../../assets/css/documents.css?v={{V_DOCUMENTS}}">
<!-- Page générée par generer_chapitres.py — ne pas modifier à la main -->
</head>
<body class="{{CLASSE}}">

<header class="topbar">
  <a class="brand" href="../../index.html#accueil">Cahier de physique-chimie</a>
  <nav aria-label="Sections">
{{MENU}}
  </nav>
</header>

<main class="page">
  <div class="kicker"><a href="../../index.html#{{NIVEAU}}">← {{NOM_NIVEAU}}</a> · {{NUMERO}}</div>
  <h1>{{TITRE}}</h1>
  <p class="lead">Chaque lien ouvre le document dans Google Drive, dans un nouvel onglet.</p>

{{CORPS}}

  <p class="releve">Liens relevés le {{RELEVE}}.</p>
</main>

</body>
</html>
"""

if __name__ == "__main__":
    args = sys.argv[1:]
    drive = Path("G:/Mon Drive")
    if "--drive" in args:
        i = args.index("--drive")
        drive = Path(args[i + 1])
        del args[i:i + 2]
    for niveau in (args or list(NIVEAUX)):
        generer(niveau, drive)
