import unittest
from core import effectifs, frequences, effectifs_cumules, frequences_cumulees


class TestCalculsElementaires32(unittest.TestCase):
    def setUp(self):
        self.x = [2, 3, 2, 4, 3, 2, 5]

    def test_effectifs_et_frequences(self):
        self.assertEqual(effectifs(self.x), {2: 3, 3: 2, 4: 1, 5: 1})
        f = frequences(self.x)
        self.assertAlmostEqual(f[2], 3 / 7)
        self.assertAlmostEqual(sum(f.values()), 1)

    def test_cumuls(self):
        self.assertEqual(effectifs_cumules(self.x), {2: 3, 3: 5, 4: 6, 5: 7})
        f = frequences_cumulees(self.x)
        self.assertAlmostEqual(f[5], 1)

    def test_liste_invalide(self):
        with self.assertRaises(ValueError): effectifs([])
        with self.assertRaises(TypeError): frequences((1, 2, 3))


if __name__ == "__main__":
    unittest.main()
