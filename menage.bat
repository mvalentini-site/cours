@echo off
rem Menage du site (decembre 2026) : supprime les anciennes pages et les fichiers en double.
rem A lancer une seule fois, par double-clic, depuis le dossier du site. Rien n'est envoye en ligne :
rem il reste a verifier le site en local, puis a faire le commit et le push comme d'habitude.
cd /d "%~dp0"

rem --- 18 dossiers gabarits de 1re Spe (jamais relies au sommaire)
for %%D in (01-Dosage-par-etalonnage 01-La-mole 02-Oxydoreduction 03-Avancement 04-Titrages 05-De-la-structure-a-la-polarite 06-Cohesion-de-la-matiere 07-Structure-des-entites-organiques 08-Syntheses-chimiques 09-Combustions 10-Interactions-et-champs 11-Fluides-au-repos 12-Mouvement-dun-systeme 13-Energie-des-systemes-electriques 14-Energie-mecanique 15-Ondes-mecaniques 16-Lentilles-minces 17-Couleurs 18-Lumiere-onde-et-particules) do if exist "1ere-spe\%%D" rmdir /s /q "1ere-spe\%%D"

rem --- anciennes pages de chapitres (parcours avec plan de travail) et pages Documents a onglets
for %%D in (1ere-spe\ch01-mole 1ere-spe\ch01b-dosage 1ere-spe\ch11-fluides 1ere-spe\ch12-mouvement 1ere-spe\documents 5eme\ch01-matiere 5eme\documents 4eme\ch02-composition-air gabarit) do if exist "%%D" rmdir /s /q "%%D"

rem --- styles et scripts qui ne servaient qu'a ces pages
for %%F in (commun.css chapitre.css index.css archive.css) do if exist "assets\css\%%F" del /q "assets\css\%%F"
del /q "assets\css\chapitre (# Edit conflict*" 2>nul
for %%F in (archive.js chapitre.js admin-chapitre.js parcours.js) do if exist "assets\js\%%F" del /q "assets\js\%%F"

rem --- outils de l'ancien editeur de chapitres
for %%F in (editeur-chapitre.html make_chapter.py modele_chapitre.docx instructions.txt) do if exist "%%F" del /q "%%F"

rem --- Outils : videos .avi en double des .mp4, et deux anciennes versions
for %%F in (ChuteBalleVerticale.avi ChutePetanqueVerticale.avi LancerBoiteAllumettes1.avi LancerBoiteAllumettes2.avi LancerBoiteAllumettes3.avi LancerBoiteAllumettes4.avi PenduleSimple14cm.avi PenduleSimple25cm.avi PenduleSimple45cm.avi mariotte2.html plan_html.html) do if exist "Outils\%%F" del /q "Outils\%%F"

echo.
echo Menage termine. Ce fichier va se supprimer.
pause
(goto) 2>nul & del "%~f0"
