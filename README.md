# Site Nivaryx

Site vitrine statique de Nivaryx (partenaires de vente), servi par GitHub Pages sur https://nivaryx.com.

- `index.html` : toute la page (HTML + CSS + un petit script), sans dépendance à compiler.
- `images/` : logo (`logo.jpg`) et icône (`favicon.png`).
- `CNAME` : domaine personnalisé pour GitHub Pages.

## Mise en ligne (GitHub Pages)
1. Pousser ce dossier dans un dépôt GitHub, puis Settings → Pages → Branch `main` / `(root)`.
2. DNS de nivaryx.com (registraire détenu par Yan ; à faire par Yan, ou par Emerick avec son accès) : 4 enregistrements A pour `@` → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153, et un CNAME `www` → `<compte>.github.io`. Garder intacts les enregistrements MX, SPF (TXT) et DKIM de Google Workspace.
3. Dans Settings → Pages, cocher « Enforce HTTPS » une fois le certificat prêt.
## Scène 3D (Blender + three.js)
- `blender/scene_nivaryx.py` crée la scène (N doré, anneau, socle), exporte `modeles/nivaryx.glb` (~0,2 Mo) et rend l'image de secours `images/hero-3d.jpg`.
  Relancer : `blender.exe -b -P blender/scene_nivaryx.py`
- Sur ordinateur, la page affiche le modèle en 3D temps réel avec three.js 0.170 (chargé depuis jsDelivr). Sur cellulaire, en économie de données, avec « réduire les animations » ou sans WebGL, l'image fixe reste affichée.

## Logo de Sara
Déposer `images/logo-sara.png` (fond transparent, environ 200 x 200) : il remplace l'icône dans l'en-tête. Sans ce fichier, l'icône actuelle reste affichée.
