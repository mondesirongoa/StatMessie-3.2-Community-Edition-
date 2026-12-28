import unittest
from graphiques import tableau_frequences, histogramme_automatique, boite_moustaches


class TestGraphiques32(unittest.TestCase):
    def setUp(self):
        self.x = [2, 3, 2, 4, 3, 2, 5]

    def test_tableau_frequences(self):
        lignes = tableau_frequences(self.x)
        self.assertEqual(len(lignes), 4)
        self.assertEqual(lignes[0]["Effectif"], 3)
        self.assertEqual(lignes[-1]["Effectif cumulé"], 7)
        self.assertAlmostEqual(lignes[-1]["Fréquence cumulée"], 1)

    def test_histogramme_automatique(self):
        resultat = histogramme_automatique(self.x, 3)
        self.assertEqual(sum(resultat["effectifs"]), len(self.x))
        self.assertEqual(len(resultat["effectifs"]), 3)

    def test_boite_moustaches(self):
        resultat = boite_moustaches([1, 2, 3, 4, 5, 6, 30])
        self.assertIn("Q1", resultat)
        self.assertIn("valeurs_aberrantes", resultat)
        self.assertEqual(resultat["maximum"], 30)


if __name__ == "__main__":
    unittest.main()
