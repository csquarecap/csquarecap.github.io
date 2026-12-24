# Nouveau site C Square Capital

## Contenu du dossier

- `site/` : le site fabriqué par `build.py`. Il n'est pas enregistré sur GitHub, qui le refabrique à chaque publication.
- `source/` : de quoi régénérer le site après une modification (`build.py`, styles, photos, polices, logos d'origine dans `logos-src/`).
- `logo/` : les fichiers du logo à utiliser ailleurs (LinkedIn, signatures, présentations). Ils ne font pas partie du site. Pour les régénérer, ainsi que le favicon et les images d'aperçu de partage : `python3 make_assets.py` dans `source/` (nécessite Google Chrome).

## Hébergement

Le site est hébergé gratuitement par GitHub Pages, depuis ce dépôt. **Le dépôt est public** : n'y mettez que ce qui peut être lu par tous le jour même (pas de participation non annoncée, pas de brouillon confidentiel). L'historique reste visible même après une correction.

Le domaine est chez Squarespace Domains (DNS, puis DNS Settings) :
- quatre enregistrements **A** pour l'hôte `@` : `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` ;
- un enregistrement **CNAME** pour l'hôte `www` : `csquarecap.github.io`.

**Ne touchez pas** à l'enregistrement MX `smtp.google.com` ni aux enregistrements TXT : ce sont eux qui font fonctionner contact@csquarecap.com.

## Après la mise en ligne

- **Google Search Console** (search.google.com/search-console) :
  1. Ajoutez la propriété `csquarecap.com`.
  2. Soumettez `https://csquarecap.com/sitemap.xml`.
  3. Demandez l'indexation de la page d'accueil.
- **Test des aperçus de partage** : collez le lien dans le LinkedIn Post Inspector (linkedin.com/post-inspector) pour forcer LinkedIn à rafraîchir l'aperçu.
- **Mesure d'audience** : Cloudflare Web Analytics, sans cookies (donc sans bandeau). Les visites se consultent dans le compte Cloudflare de C Square, rubrique Web analytics. Le token public est dans `ANALYTICS_TOKEN` (`source/build.py`) ; le vider coupe la mesure et adapte les mentions légales.

## Modifier le site

Le portefeuille, l'équipe, les mentions légales (`LEGAL`), la FAQ et les titres Google sont en haut du fichier `source/build.py`, dans la section CONTENT. Le nombre de sociétés affiché partout se met à jour tout seul. Après une modification :

1. Lancez `python3 build.py` dans `source/` : le dossier `site/` est régénéré.
2. Pour vérifier avant de publier, lancez `python3 serve.py` et ouvrez http://localhost:8765.
3. Quand le résultat convient, enregistrez la version sur GitHub (`csquarecap/csquarecap.github.io`, branche `main`) : `git add -A`, `git commit -m "..."`, `git push`.

La mise en ligne est alors automatique, en quelques minutes. Le résultat s'affiche dans l'onglet Actions du dépôt.

### Version française

Le site existe en anglais (à la racine) et en français (sous `/fr/`), avec un lien EN/FR en haut à droite. L'anglais est la langue principale : seuls les visiteurs dont le navigateur est en français arrivent en français, et le lien EN/FR garde leur choix. Tous les textes français sont dans `source/fr.py`, en face du texte anglais. Si vous modifiez un texte anglais dans `build.py`, ajoutez sa traduction dans `fr.py` : sinon `build.py` s'arrête avec une erreur, pour qu'aucun texte ne reste en anglais par accident.

### Ajouter une société au portefeuille

1. Ajoutez une ligne dans `PORTFOLIO` : nom, secteur, description, site web, et la traduction du secteur et de la description dans `fr.py`.
2. Déposez son logo en couleur dans `source/logos-src/`, nommé comme la société en minuscules avec des tirets (par exemple `nebula-security.png`).
3. Lancez `python3 make_logos.py` (nécessite Pillow : `pip install pillow`), puis `python3 build.py`.

Sans logo, la carte affiche l'initiale de la société.
