# Flux filtré : Podacts

Toutes les heures, GitHub récupère le flux des podacsts, ne garde que les épisodes voulus et publie le résultat dans `feed.xml`.

## Mise en place (environ 10 minutes, faisable depuis le téléphone)

1. **Crée un dépôt public** sur github.com (bouton « New repository »), par exemple `cpc-ctrl-technique`. Coche « Add a README file ».
2. **Ajoute les fichiers** avec *Add file → Create new file* :
   - `filtrer.py` : colle le contenu du script.
   - `.github/workflows/filtrer.yml` : tape ce chemin exact dans le nom du fichier (les `/` créent les dossiers), puis colle le contenu.
3. **Mets l'URL du flux** : dans `filtrer.yml`, remplace `https://REMPLACER-PAR-L-URL-DU-FLUX` par l'URL du flux RSS Canard PC. Dans Downcast, elle se trouve dans les infos ou les réglages du podcast.
4. **Lance une première fois** : onglet *Actions* → « Mettre à jour le flux filtré » → *Run workflow*. Au bout d'une minute, un fichier `feed.xml` apparaît dans le dépôt.
   - Si l'étape échoue avec une erreur de droits (`permission denied` / `403`), va dans *Settings → Actions → General → Workflow permissions*, choisis « Read and write permissions », puis relance.
5. **Active GitHub Pages** : *Settings → Pages*, Source « Deploy from a branch », branche `main`, dossier `/ (root)`, puis *Save*.
6. **Abonne-toi** à `https://TON-PSEUDO.github.io/cpc-ctrl-technique/feed.xml`.
   - Downcast : « + » → ajouter un podcast par URL.
   - Podcasts d'Apple : Bibliothèque → « … » → « Suivre un podcast par URL ».

## Réglages

Tout se règle dans `.github/workflows/filtrer.yml` :
- `MOTS_CLES` : les mots-clés, séparés par des virgules. Les majuscules, les accents et la ponctuation sont ignorés, donc « Ctrl+Technique » correspond aussi à `ctrl technique`.
- `TITRE` : le nom affiché dans ton appli.
- `cron` : la fréquence de mise à jour.

## Bon à savoir

- Si aucun épisode ne correspond (titre de l'émission changé, panne du flux), le script ne touche pas à `feed.xml` et la tâche apparaît en échec dans l'onglet Actions.
- GitHub met en pause les tâches planifiées d'un dépôt resté 60 jours sans activité. Si le flux ne se met plus à jour, va dans *Actions* et réactive le workflow.
- Les fichiers audio restent hébergés chez Canard PC : le flux filtré ne fait que pointer vers eux.
