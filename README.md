# NORD LIVE

Veille en temps réel du Nord (59) et du Pas-de-Calais (62) à partir de **données publiques ouvertes**.

- Site : https://kruzkova.github.io/nord-live-maquette/ (intégré sur https://krzinformatique.odoo.com/nord-live)
- `index.html` : interface (Leaflet, aucune dépendance de build). Lit `data/live.json`, et rafraîchit la météo directement chez Open-Meteo.
- `scripts/fetch_live.py` : collecte et normalise les sources (`{id, cat, titre, detail, lat, lon, lieu, dep, niveau, heure, source, lien}`).
- `workflow-a-activer/live-data.yml` : workflow GitHub Actions (collecte toutes les 15 min, aucun secret) à placer dans `.github/workflows/` — voir `workflow-a-activer/LISEZMOI.md`.

## Sources et licences
| Source | Licence |
|---|---|
| Bison Futé / DIR Nord (DATEX II, tipi.bison-fute.gouv.fr) | Licence Ouverte 2.0 |
| Météo-France – Vigilance (data.gouv.fr) | Licence Ouverte 2.0 |
| Vigicrues | Licence Ouverte 2.0 |
| Open-Meteo | CC BY 4.0 |
| Atmo Hauts-de-France – indice ATMO | ODbL 1.0 |
| Ilévia perturbations, V'Lille temps réel (dataMEL) | Licence Ouverte 2.0 |
| SNCF GTFS-RT alertes (transport.data.gouv.fr) | ODbL 1.0 |
| OpenAgenda (jeu Opendatasoft « evenements-publics-openagenda ») | Licence Ouverte 1.0 |
| geo.api.gouv.fr (communes) | Licence Ouverte 2.0 |
| ICI Nord, France 3 Hauts-de-France (flux RSS) | titres + liens uniquement, contenus © éditeurs |
| Fond de carte | © OpenStreetMap contributors, © CARTO, Esri |

Mise à jour manuelle : `pip install gtfs-realtime-bindings && python scripts/fetch_live.py`.
