"""Tuto machine learning. Lancer : .venv/bin/python app.py puis ouvrir http://127.0.0.1:5000"""
import logging
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request

import donnees
import labos
from liens import SUJETS, lier
from lecons import BIBLIOTHEQUES, COMPARATIF, LECONS, PAR_CLE

app = Flask(__name__)
EXEMPLES = Path(__file__).parent / "exemples"


@app.context_processor
def commun():
    return {"lecons": LECONS}


@app.after_request
def liens_wikipedia(reponse):
    if reponse.mimetype == "text/html" and reponse.status_code == 200:
        reponse.set_data(lier(reponse.get_data(as_text=True)))
    return reponse


@app.get("/")
def accueil():
    return render_template("accueil.html", page="accueil")


@app.get("/outils")
def outils():
    return render_template("outils.html", page="outils", bibliotheques=BIBLIOTHEQUES)


@app.get("/lecon/<cle>")
def lecon(cle):
    l = PAR_CLE.get(cle) or abort(404)
    i = LECONS.index(l)
    nom = "lineaire_ou_non" if cle == "lineaire" else cle
    return render_template(
        "lecon.html", page=cle, l=l, sujets=SUJETS[cle], numero=i + 1,
        suivante=LECONS[i + 1] if i + 1 < len(LECONS) else None,
        jeux=[jeu(c) for c in l["jeux"]],
        labos=[{**b, "reglages": labos.LABOS[b["nom"]][1]} for b in l["labos"]],
        fichier=f"exemples/{nom}.py",
        code=(EXEMPLES / f"{nom}.py").read_text("utf-8"),
        sortie=(EXEMPLES / f"{nom}.txt").read_text("utf-8"),
    )


def jeu(cle):
    return {**donnees.JEUX[cle], "cle": cle, "url": donnees.url(cle), "present": donnees.present(cle),
            "chemin": f"data/{donnees.chemin(cle).name}"}


@app.get("/donnees")
def page_donnees():
    return render_template("donnees.html", page="donnees", jeux=[jeu(c) for c in donnees.JEUX])


@app.get("/comparer")
def comparer():
    return render_template("comparer.html", page="comparer", comparatif=COMPARATIF,
                           sujets=[a for articles in SUJETS.values() for a in articles])


@app.post("/api/donnees/<cle>")
def telecharger(cle):
    if cle not in donnees.JEUX:
        abort(404)
    try:
        donnees.telecharger(cle)
    except Exception:
        logging.exception("Téléchargement de %s", cle)
        return jsonify(erreur="Téléchargement impossible. Récupère le fichier sur la page Kaggle et place-le "
                              f"dans {jeu(cle)['chemin']}."), 502
    labos.calculer.cache_clear()
    return jsonify(ok=True)


@app.get("/api/labo/<nom>")
def labo(nom):
    if nom not in labos.LABOS:
        abort(404)
    try:
        valeurs = labos.valider(nom, request.args)
    except ValueError:
        return jsonify(erreur="Réglage non valide."), 400
    try:
        return jsonify(labos.calculer(nom, valeurs))
    except donnees.JeuAbsent as e:
        return jsonify(erreur=f"Il manque le jeu « {donnees.JEUX[e.cle]['titre']} ».", absent=e.cle), 409


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
