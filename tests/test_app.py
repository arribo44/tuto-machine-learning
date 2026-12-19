"""Lancer : .venv/bin/python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
import donnees  # noqa: E402
import labos  # noqa: E402
from app import app  # noqa: E402
from liens import lier  # noqa: E402
from lecons import LECONS  # noqa: E402

client = app.test_client()
COMPLET = all(donnees.present(c) for c in donnees.JEUX)


class Pages(unittest.TestCase):
    def test_toutes_les_pages(self):
        for u in ["/", "/outils", "/donnees", "/comparer", *(f"/lecon/{l['cle']}" for l in LECONS)]:
            with self.subTest(u):
                self.assertEqual(client.get(u).status_code, 200)

    def test_adresses_inconnues(self):
        self.assertEqual(client.get("/lecon/rien").status_code, 404)
        self.assertEqual(client.get("/api/labo/rien").status_code, 404)
        self.assertEqual(client.post("/api/donnees/rien").status_code, 404)

    def test_quiz_coherents(self):
        for l in LECONS:
            for _, reponses, bonne, _ in l["quiz"]:
                self.assertIn(bonne, range(len(reponses)))


class Liens(unittest.TestCase):
    def test_une_seule_fois_et_hors_du_code(self):
        html = lier("<main><h1>Lasso</h1><code>Lasso</code><p>Lasso et Lasso</p></main>")
        self.assertEqual(html.count("<a "), 1)
        self.assertIn("<h1>Lasso</h1><code>Lasso</code><p><a ", html)

    def test_expression_longue_prioritaire(self):
        self.assertIn("non_supervis", lier("<main>non supervisé</main>"))


class Labos(unittest.TestCase):
    def test_reglages_refuses(self):
        for u in ("kmoyennes?k=99", "kmoyennes?k=abc", "svm?noyau=rien", "colonnes?aides=imc_tabac,rien"):
            with self.subTest(u):
                self.assertEqual(client.get(f"/api/labo/{u}").status_code, 400)

    def test_jeu_absent(self):
        labos.calculer.cache_clear()
        with patch.object(donnees, "present", return_value=False):
            r = client.get("/api/labo/kmoyennes")
        self.assertEqual((r.status_code, r.json["absent"]), (409, "clients"))


@unittest.skipUnless(COMPLET, "jeux de données non téléchargés")
class Reglages(unittest.TestCase):
    """Un test par laboratoire : toutes les options et les bornes des curseurs, une à la fois."""


def _test_reglages(nom):
    def test(self):
        for r in labos.LABOS[nom][1]:
            for v in ([r["min"], r["max"]] if r["type"] == "curseur" else [*r["options"], *([""] if r["type"] == "cases" else [])]):
                with self.subTest(reglage=r["cle"], valeur=v):
                    rep = client.get(f"/api/labo/{nom}", query_string={r["cle"]: v})
                    self.assertEqual(rep.status_code, 200)
                    json.loads(rep.text, parse_constant=self.fail)  # refuse NaN et Infinity comme valeurs
    return test


for _nom in labos.LABOS:
    setattr(Reglages, f"test_{_nom}", _test_reglages(_nom))


@unittest.skipUnless(COMPLET, "jeux de données non téléchargés")
class Formule(unittest.TestCase):
    def test_la_formule_redonne_la_prediction(self):
        g = labos.calculer("regression", ("IMC", "fumeurs", 1))["graphiques"]
        f = next(x for x in g if x["type"] == "formule")["texte"]
        pente, constante = f.removeprefix("frais = ").replace("\u202f", "").replace(",", ".").split(" × IMC − ")
        droite = next(s for s in g[0]["series"] if s["mode"] == "ligne")["pts"]
        for x, y in (droite[0], droite[-1]):
            self.assertAlmostEqual(float(pente) * x - float(constante), y, delta=5)


if __name__ == "__main__":
    unittest.main()
