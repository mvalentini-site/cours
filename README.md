# Cahier de physique-chimie

Site GitHub Pages : https://mvalentini.fr (dépôt `mvalentini-site/cours`, branche `main`, chaque push publie).

```
./
├── index.html                    ← accueil à onglets (Accueil, 1res Spé, Ens. Sci., 5ème, 4ème, Outils | Post Bac., À propos)
├── generer_chapitres.py          ← génère les pages de chapitres à partir des « Liens de partage.md » du Drive
├── assets/css/parcours.css       ← style commun (accueil, outils, suivi)
├── assets/css/documents.css      ← style des pages de chapitres
├── data/sommaire-1ere-spe.json   ← sommaire 1res Spé (mode admin de l'accueil ; champ « file » écrit par le générateur)
├── 1ere-spe/chXX-titre/index.html  ┐
├── 5eme/chXX-titre/index.html      ├ une page par chapitre, générée : ne pas modifier à la main
├── 4eme/chXX-titre/index.html      ┘
├── 5eme/jeux/                    ← jeux de défis par chapitre
├── Outils/                       ← outils interactifs (pointage vidéo, Mariotte, Melde…) et leurs vidéos
├── actualites/ , a-propos/       ← actualité scientifique, « Comment je corrige »
└── suivi/                        ← suivi individuel des élèves (chiffré)
```

## Suivi des élèves (`suivi/`)
Page personnelle de chaque élève : `https://mvalentini.fr/suivi/#<code>` (non référencée, `noindex`).
`suivi/d/*.bin` est chiffré (AES-GCM, clé tirée du code du lien) et généré par
`G:\Mon Drive\Évaluations et corrections\outils\suivi.py` : ne pas modifier à la main. Aucune donnée en clair dans le dépôt.

## Pages de chapitres
Une page sobre par chapitre : la liste des documents Drive, rangés en Cours, Activités (énoncé et corrigé),
Ateliers, Exercices et corrigés, Autres documents. Pas d'onglets, pas d'étapes à cocher, pas de plan de travail.

Mettre à jour après un changement dans le Drive :
1. Refaire le relevé des liens du chapitre (le script du Drive réécrit son « Liens de partage.md »).
2. `python generer_chapitres.py` (tous les niveaux) ou `python generer_chapitres.py 1ere-spe`.
3. Vérifier en local (`python -m http.server 8765`), puis commit et push.

- Dossiers : `chXX-titre-du-chapitre` (numéro du dossier Drive, « b » pour une partie 2).
- Exclus des pages : plans de travail, fiches de suivi, évaluations, consignes de correction, sources `.tex`/`.html`.
- **4ème** : seuls les chapitres listés dans `NIVEAUX["4eme"]["chapitres"]` du script sont générés.
- **1res Spé** : le script pointe chaque chapitre du sommaire vers sa page et le rend visible. Pour masquer un chapitre, mode admin.
- **5ème / 4ème** : le sommaire est la liste `SOMMAIRES` en haut du script de `index.html`.
- **Outils** : ajouter une ligne dans `PAGES.outils` de `index.html`.
- Les dossiers Drive doivent être partagés avec les élèves (lien).

## Mode admin (accueil, onglet 1res Spé)
Clic sur ⚙ Admin puis mot de passe ; publication directe de
`data/sommaire-1ere-spe.json` via l'API GitHub avec un token personnel (droit Contents → Read & write).
Un chapitre masqué apparaît en « À venir » ; en mode admin sa carte reste cliquable pour vérifier la page.
