"""Prépare les tableaux et données graphiques de StatMessie.

Les calculs statistiques sont réalisés par StatMessie ; Matplotlib/Streamlit
sont utilisés uniquement par l'interface pour la représentation visuelle.
"""
from core import valider_donnees, effectifs, frequences, effectifs_cumules, frequences_cumulees
from descriptive import quartiles, bornes_aberrantes


def tableau_frequences(donnees):
    """Construit les colonnes du tableau statistique par valeur distincte."""
    valider_donnees(donnees)
    n_i = effectifs(donnees)
    f_i = frequences(donnees)
    N_i = effectifs_cumules(donnees)
    F_i = frequences_cumulees(donnees)
    return [
        {'Valeur': x, 'Effectif': n_i[x], 'Fréquence': f_i[x],
         'Effectif cumulé': N_i[x], 'Fréquence cumulée': F_i[x]}
        for x in n_i
    ]


def histogramme(donnees, bornes):
    """Classes [a,b[ sauf la dernière [a,b]. Renvoie les effectifs."""
    valider_donnees(donnees)
    valider_donnees(bornes)
    if len(bornes) < 2 or any(a >= b for a, b in zip(bornes, bornes[1:])):
        raise ValueError('Bornes non croissantes.')
    if min(donnees) < bornes[0] or max(donnees) > bornes[-1]:
        raise ValueError('Données hors classes.')
    return [sum(a <= x < b or (i == len(bornes)-2 and x == b)
                for x in donnees)
            for i, (a, b) in enumerate(zip(bornes, bornes[1:]))]


def histogramme_automatique(donnees, nombre_classes=None):
    """Construit des classes régulières et leurs effectifs automatiquement."""
    valider_donnees(donnees)
    minimum, maximum = min(donnees), max(donnees)
    if nombre_classes is None:
        nombre_classes = max(1, min(10, round(len(donnees) ** 0.5)))
    if isinstance(nombre_classes, bool) or not isinstance(nombre_classes, int) or nombre_classes < 1:
        raise ValueError('Le nombre de classes doit être un entier positif.')
    if minimum == maximum:
        return {'bornes': [minimum, maximum + 1], 'effectifs': [len(donnees)]}
    largeur = (maximum - minimum) / nombre_classes
    bornes = [minimum + i * largeur for i in range(nombre_classes + 1)]
    bornes[-1] = maximum
    return {'bornes': bornes, 'effectifs': histogramme(donnees, bornes)}


def boite_moustaches(donnees):
    """Résumé de Tukey, moustaches aux observations non aberrantes."""
    valider_donnees(donnees)
    q1, q2, q3 = quartiles(donnees)
    bas, haut = bornes_aberrantes(donnees)
    dedans = [x for x in donnees if bas <= x <= haut]
    return dict(minimum=min(donnees), Q1=q1, mediane=q2, Q3=q3,
                maximum=max(donnees), moustache_basse=min(dedans),
                moustache_haute=max(dedans),
                valeurs_aberrantes=[x for x in donnees if x < bas or x > haut],
                borne_inferieure=bas, borne_superieure=haut)
