#!/usr/bin/env python3
"""Récupère un flux de podcast et ne garde que les épisodes dont le titre
contient l'un des mots-clés. Écrit le résultat dans feed.xml.

Réglages : variables d'environnement (voir .github/workflows/filtrer.yml)
  SOURCE_URL  URL du flux d'origine
  MOTS_CLES   mots-clés séparés par des virgules : le titre doit commencer
              par l'un d'eux (majuscules/accents ignorés). Facultatif.
  DUREE_MIN   durée minimale en minutes (ex. 15). Facultatif.
              Il faut au moins MOTS_CLES ou DUREE_MIN.
  TITRE       titre du nouveau podcast (facultatif)
  SORTIE      fichier à écrire (défaut : feed.xml)
"""
import io
import os
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET


def normaliser(texte):
    """'Ctrl+Technique' -> 'ctrl technique' ; 'Contrôle' -> 'controle'."""
    texte = unicodedata.normalize("NFKD", texte or "")
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", texte.lower()).strip()


def enregistrer_namespaces(donnees):
    """Garde les préfixes d'origine (itunes:, podcast:...) dans le fichier écrit."""
    for _, (prefixe, uri) in ET.iterparse(io.BytesIO(donnees), events=["start-ns"]):
        try:
            ET.register_namespace(prefixe, uri)
        except ValueError:
            pass


def duree_en_secondes(item):
    """Lit <itunes:duration> : '1:02:03', '45:10' ou '3600'. None si absent."""
    for enfant in item:
        if enfant.tag.split("}")[-1] == "duration" and enfant.text:
            try:
                parties = [float(x) for x in enfant.text.strip().split(":")]
            except ValueError:
                return None
            total = 0
            for x in parties:
                total = total * 60 + x
            return total
    return None


def main():
    source = os.environ.get("SOURCE_URL", "").strip()
    mots = [normaliser(m) for m in os.environ.get("MOTS_CLES", "").split(",") if m.strip()]
    titre = os.environ.get("TITRE", "").strip()
    sortie = os.environ.get("SORTIE", "feed.xml")
    duree_min = float(os.environ.get("DUREE_MIN", "0").strip() or 0) * 60

    if not source or not (mots or duree_min):
        sys.exit("SOURCE_URL et au moins MOTS_CLES ou DUREE_MIN doivent être renseignés.")

    if source.startswith("http"):
        req = urllib.request.Request(source, headers={"User-Agent": "flux-filtre/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            donnees = r.read()
    else:  # fichier local, pratique pour tester
        with open(source, "rb") as f:
            donnees = f.read()

    enregistrer_namespaces(donnees)
    arbre = ET.ElementTree(ET.fromstring(donnees))
    canal = arbre.getroot().find("channel")
    if canal is None:
        sys.exit("Pas de <channel> : ce n'est pas un flux RSS de podcast.")

    # Balises qui renverraient les applis vers le flux d'origine : on les retire.
    for enfant in list(canal):
        tag = enfant.tag.split("}")[-1]
        if tag in ("new-feed-url", "locked") or (tag == "link" and "}" in enfant.tag):
            canal.remove(enfant)

    if titre:
        el = canal.find("title")
        if el is not None:
            el.text = titre

    gardes = 0
    for item in canal.findall("item"):
        t = normaliser(item.findtext("title"))
        ok_titre = not mots or any(t.startswith(m) for m in mots)
        d = duree_en_secondes(item)
        # Durée inconnue : on garde l'épisode plutôt que de le perdre.
        ok_duree = not duree_min or d is None or d >= duree_min
        if ok_titre and ok_duree:
            gardes += 1
        else:
            canal.remove(item)

    if gardes == 0:
        # On n'écrase pas un bon flux par un flux vide (mot-clé changé, panne...).
        sys.exit("Aucun épisode ne correspond : {sortie} n'est pas modifié.")

    arbre.write(sortie, encoding="utf-8", xml_declaration=True)
    print(f"{gardes} épisode(s) gardé(s) -> {sortie}")


if __name__ == "__main__":
    main()
