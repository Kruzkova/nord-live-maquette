# Activer la synchro automatique (toutes les 15 min)

GitHub refuse qu'un outil sans l'autorisation « workflow » crée ce fichier.
Pour l'activer, une seule fois, depuis github.com :

1. Ouvrir https://github.com/Kruzkova/nord-live-maquette
2. « Add file » → « Create new file », nom : `.github/workflows/live-data.yml`
3. Coller le contenu de `workflow-a-activer/live-data.yml`, puis « Commit changes ».
4. Onglet « Actions » → « NORD LIVE – données ouvertes » → « Run workflow » pour un premier essai.

En attendant, `data/live.json` est mis à jour à la main (`python scripts/fetch_live.py`).
