"""StatMessie Community — interface Streamlit 3.2."""
import inspect
import json
import math
import streamlit as st
import core, descriptive, probabilites, lois, va, est, graphiques, distributions
import tests_statistiques as tests
import pedagogie

st.set_page_config(page_title="StatMessie Community", page_icon="📊", layout="wide")
st.title("📊 StatMessie Community")
st.caption("Prototype 3.2 · Moteur statistique indépendant · Laboratoire de test")
modules = {"Calculs élémentaires": core, "Statistiques descriptives": descriptive,
           "Probabilités": probabilites, "Estimations": est,
           "Graphiques": graphiques, "Tests statistiques": tests,
           "Outils numériques": distributions}
menu = st.sidebar.selectbox("Navigation", ["Accueil", *modules, "Lois de probabilité", "Variables aléatoires", "Diagnostic"])


def parse(s):
    return json.loads(s)


def parse_liste(raw, nom, imbriquee=False):
    texte = raw.strip()
    if not (texte.startswith("[") and texte.endswith("]")):
        raise ValueError(f"{nom} : placez votre liste entre crochets [ ]. Exemple : [10, 12, 14].")
    valeur = json.loads(texte)
    if not isinstance(valeur, list):
        raise ValueError(f"{nom} : une liste entre crochets [ ] est attendue.")
    if imbriquee and any(not isinstance(ligne, list) for ligne in valeur):
        raise ValueError(f"{nom} : saisissez un tableau de listes, par exemple [[20, 30], [30, 20]].")
    return valeur


def show(fiche):
    st.subheader("Résultat")
    r = fiche["resultat"]
    if isinstance(r, (int, float)) and not isinstance(r, bool):
        st.metric("Valeur", f"{r:.8g}")
    else:
        st.write(r)
    if fiche.get("formule"):
        st.subheader("Formule")
        st.latex(fiche["formule"])
    st.write(fiche.get("explication", ""))
    with st.expander("Étapes de calcul", expanded=True):
        for i, e in enumerate(fiche["etapes"], 1):
            st.markdown(f"**{i}. {e['titre']}**")
            st.write({k: v for k, v in e.items() if k != 'titre'})
    with st.expander("Diagnostic — fiche complète"):
        st.write(fiche)


def afficher_graphique(nom, resultat, donnees=None):
    """Affiche les visualisations ; les calculs restent dans graphiques.py."""
    if nom == "tableau_frequences":
        st.subheader("Tableau statistique")
        st.dataframe(resultat, use_container_width=True, hide_index=True)
    elif nom == "histogramme_automatique":
        import matplotlib.pyplot as plt
        bornes, effectifs = resultat["bornes"], resultat["effectifs"]
        fig, ax = plt.subplots()
        ax.bar(range(len(effectifs)), effectifs, width=0.9, align="center")
        ax.set_xticks(range(len(effectifs)))
        ax.set_xticklabels([f"[{bornes[i]:g} ; {bornes[i+1]:g}{']' if i == len(effectifs)-1 else '['}" for i in range(len(effectifs))], rotation=25)
        ax.set_xlabel("Classes")
        ax.set_ylabel("Effectifs")
        ax.set_title("Histogramme de la série")
        ax.grid(axis="y", alpha=0.25)
        st.pyplot(fig, clear_figure=True)
        st.caption("Les classes sont construites automatiquement. Le nombre de classes peut être ajusté.")
    elif nom == "histogramme":
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        ax.bar(range(len(resultat)), resultat)
        ax.set_xlabel("Classe")
        ax.set_ylabel("Effectif")
        ax.set_title("Histogramme de la série")
        st.pyplot(fig, clear_figure=True)
    elif nom == "boite_moustaches":
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        stats = [{"label": "Série", "whislo": resultat["moustache_basse"],
                  "q1": resultat["Q1"], "med": resultat["mediane"],
                  "q3": resultat["Q3"], "whishi": resultat["moustache_haute"],
                  "fliers": resultat["valeurs_aberrantes"]}]
        ax.bxp(stats, vert=False, showfliers=True, patch_artist=True)
        ax.set_xlabel("Valeurs")
        ax.set_title("Boîte à moustaches — méthode de Tukey")
        ax.grid(axis="x", alpha=0.25)
        st.pyplot(fig, clear_figure=True)
        st.write({k: resultat[k] for k in ("minimum", "Q1", "mediane", "Q3", "maximum", "valeurs_aberrantes")})


def run_form(fn, key, obj=None):
    defaults = {"donnees": [10, 12, 14, 16, 18], "x": [10, 12, 14, 16, 18],
                "y": [11, 13, 15, 17, 19], "observe": [20, 30, 50],
                "attendu": [25, 25, 50], "tableau": [[20, 30], [30, 20]],
                "bornes": [0, 10, 20], "alpha": 0.05, "confiance": 0.95,
                "moyenne_H0": 0, "variance_H0": 1, "loi": "normale",
                "r": 2, "n": 10, "k": 3, "N": 20, "K": 8, "p": 0.5,
                "p_a": 0.4, "p_b": 0.5, "p_intersection": 0.2,
                "p_condition": 0.5, "p_b_sachant_a": 0.5, "favorables": 3,
                "possibles": 10, "corrigee": False, "t": 1, "ddl": 5,
                "d1": 5, "d2": 10, "a": 0, "b": 1, "mu": 0,
                "sigma": 1, "lambda_": 2, "f": 2, "W": 0.95}
    sig = inspect.signature(fn)
    kwargs = {}
    for name, param in sig.parameters.items():
        if name == "repartition":
            st.info("Loi de référence : fournissez ses paramètres. La loi doit être continue et entièrement spécifiée avant l'observation de la série.")
            mu = st.number_input("Moyenne μ de la loi normale", value=0.0, key=key+"mu")
            sigma = st.number_input("Écart-type σ de la loi normale", min_value=0.000001, value=1.0, key=key+"sigma")
            law = lois.Normale(mu, sigma)
            kwargs[name] = law.repartition
            continue
        default = param.default if param.default is not inspect.Parameter.empty else defaults.get(name, 0)
        if fn is est.maximum_vraisemblance and name == "donnees":
            default = [0, 1, 0, 1, 1]
        if isinstance(default, bool):
            kwargs[name] = st.checkbox(name, value=default, key=key+name)
        else:
            raw = st.text_input(name, value=json.dumps(default, ensure_ascii=False), key=key+name,
                                help="Pour une liste, utilisez les crochets [ ]. Exemple : [10, 12, 14].")
            try:
                kwargs[name] = parse_liste(raw, name) if isinstance(default, list) else json.loads(raw)
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
                return
    if st.button("Calculer et expliquer", key=key+"go", type="primary"):
        try:
            fiche = pedagogie.expliquer(fn, **kwargs)
            show(fiche)
            if fn.__module__ == "graphiques":
                afficher_graphique(fn.__name__, fiche["resultat"])
        except Exception as exc:
            st.error(f"{type(exc).__name__} : {exc}")


TESTS_GUIDE = {
    "student_une_moyenne": ("Comparer la moyenne d'un échantillon à une moyenne de référence.", [
        ("x", "liste", "Série observée : à fournir."),
        ("moyenne_H0", "nombre", "Moyenne théorique μ₀ sous H₀ : à fournir."),
        ("alpha", "alpha", "Seuil de signification : choix de l'utilisateur, 0,05 proposé.")]),
    "student_apparie": ("Comparer deux mesures appariées (avant/après, mêmes sujets).", [
        ("x", "liste", "Première série : à fournir."), ("y", "liste", "Seconde série appariée : à fournir."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "student_welch": ("Comparer les moyennes de deux échantillons indépendants sans supposer les variances égales.", [
        ("x", "liste", "Première série : à fournir."), ("y", "liste", "Seconde série : à fournir."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "khi_deux_ajustement": ("Comparer des effectifs observés à des effectifs théoriques.", [
        ("observe", "liste", "Effectifs observés : à fournir."), ("attendu", "liste", "Effectifs théoriques : à fournir."),
        ("ddl", "optionnel", "Degrés de liberté : calculés automatiquement si laissés vides (nombre de catégories − 1)."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "khi_deux_independance": ("Étudier l'indépendance de deux variables qualitatives à partir d'un tableau de contingence.", [
        ("tableau", "matrice", "Tableau des effectifs observés : à fournir sous forme [[...], [...]]."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "khi_deux_variance": ("Comparer la variance d'une population normale à une variance de référence.", [
        ("x", "liste", "Série observée : à fournir."), ("variance_H0", "nombre", "Variance théorique σ₀² sous H₀ : à fournir."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "fisher_variances": ("Comparer les variances de deux populations normales.", [
        ("x", "liste", "Première série : à fournir."), ("y", "liste", "Seconde série : à fournir."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "kolmogorov_smirnov": ("Comparer la distribution empirique à une loi continue de référence entièrement spécifiée.", [
        ("x", "liste", "Série observée : à fournir."), ("repartition", "loi", "Loi normale de référence : fournir μ et σ dans les champs dédiés."),
        ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
    "shapiro_wilk_tableau": ("Vérifier la normalité par comparaison de W à une valeur critique tabulée.", [
        ("donnees", "liste", "Série observée : à fournir."), ("alpha", "alpha_table", "Seuil tabulé : 0,05 ou 0,01.")]),
    "shapiro_wilk_p_value": ("Vérifier la normalité avec une p-value approchée.", [
        ("donnees", "liste", "Série observée : à fournir."), ("alpha", "alpha", "Seuil de signification : 0,05 proposé.")]),
}


def run_test_form(fn, key):
    description, fields = TESTS_GUIDE[fn.__name__]
    st.info(description)
    st.markdown("**Comment lire les paramètres ?** Les champs indiqués « à fournir » viennent de votre exercice ou de vos observations. Les paramètres déductibles de la série (effectifs, moyennes, variances, statistiques et degrés de liberté) sont calculés par StatMessie.")
    kwargs = {}
    valide = True
    for name, kind, help_text in fields:
        st.caption(help_text)
        if kind == "liste":
            raw = st.text_input(name, value="", placeholder="[10, 12, 14, 16]", key=key+name,
                                help="Les crochets [ ] sont obligatoires.")
            if raw.strip():
                try: kwargs[name] = parse_liste(raw, name)
                except (ValueError, TypeError) as exc: st.error(str(exc)); valide = False
            else:
                st.warning(f"Le paramètre {name} est obligatoire."); valide = False
        elif kind == "matrice":
            raw = st.text_input(name, value="", placeholder="[[20, 30], [30, 20]]", key=key+name,
                                help="Utilisez des crochets pour chaque ligne et pour le tableau complet.")
            if raw.strip():
                try: kwargs[name] = parse_liste(raw, name, imbriquee=True)
                except (ValueError, TypeError) as exc: st.error(str(exc)); valide = False
            else:
                st.warning("Le tableau d'effectifs observés est obligatoire."); valide = False
        elif kind == "nombre":
            raw = st.text_input(name, value="", placeholder="Saisir une valeur numérique", key=key+name)
            if not raw.strip():
                st.warning(f"Le paramètre {name} doit être fourni."); valide = False
            else:
                try: kwargs[name] = float(raw)
                except ValueError: st.error(f"{name} doit être un nombre."); valide = False
        elif kind == "optionnel":
            raw = st.text_input(name, value="", placeholder="Laisser vide pour le calcul automatique", key=key+name)
            if raw.strip():
                try: kwargs[name] = int(raw)
                except ValueError: st.error(f"{name} doit être un entier."); valide = False
            else: kwargs[name] = None
        elif kind == "alpha_table":
            kwargs[name] = st.selectbox("alpha", [0.05, 0.01], format_func=lambda v: f"{v:g}", key=key+name)
        elif kind == "alpha":
            kwargs[name] = st.selectbox("alpha", [0.01, 0.05, 0.10], index=1, format_func=lambda v: f"{v:g}", key=key+name)
        elif kind == "loi":
            st.caption("Ces deux paramètres doivent provenir de la loi théorique de référence ; ils ne sont pas estimés automatiquement à partir de l'échantillon pour ce test classique.")
            mu_raw = st.text_input("μ — moyenne de la loi normale de référence", value="", placeholder="Ex. : 0", key=key+"mu")
            sigma_raw = st.text_input("σ — écart-type de la loi normale de référence", value="", placeholder="Ex. : 1", key=key+"sigma")
            if not mu_raw.strip() or not sigma_raw.strip():
                st.warning("Renseignez μ et σ à partir de la loi de référence.")
                valide = False
            else:
                try:
                    mu, sigma = float(mu_raw), float(sigma_raw)
                    if sigma <= 0: raise ValueError
                    kwargs[name] = lois.Normale(mu, sigma).repartition
                except ValueError:
                    st.error("μ doit être numérique et σ doit être un nombre strictement positif.")
                    valide = False
    if st.button("Exécuter le test", key=key+"go", type="primary"):
        if not valide:
            st.error("Complétez les paramètres obligatoires avant de lancer le test.")
        else:
            try:
                fiche = pedagogie.expliquer(fn, **kwargs)
                show(fiche)
            except Exception as exc:
                st.error(f"{type(exc).__name__} : {exc}")


if menu == "Accueil":
    st.header("Bienvenue dans le laboratoire")
    st.write("Choisis un module dans le menu latéral. Les calculs statistiques sont exécutés par le moteur StatMessie, sans bibliothèque statistique externe.")
    st.info("Prototype 3.2 : les graphiques utilisent des outils de visualisation ; les calculs statistiques restent dans StatMessie.")
    st.write("Saisie des séries : `[10, 12, 14, 16, 18]`. Les crochets sont obligatoires.")
elif menu in modules:
    mod = modules[menu]
    if menu == "Tests statistiques":
        name = st.selectbox("Test statistique", list(tests.__all__))
        run_test_form(getattr(mod, name), menu+name)
    elif menu == "Graphiques":
        names = ["tableau_frequences", "histogramme_automatique", "boite_moustaches"]
        name = st.selectbox("Représentation", names, format_func=lambda v: {
            "tableau_frequences": "Tableau statistique", "histogramme_automatique": "Histogramme",
            "boite_moustaches": "Boîte à moustaches"}[v])
        donnees_raw = st.text_input("Série statistique", value="", placeholder="[10, 12, 14, 16, 18]",
                                    help="Placez obligatoirement la liste entre crochets [ ].")
        if name == "histogramme_automatique":
            st.slider("Nombre de classes", min_value=1, max_value=10, value=3, key="nombre_classes_graphique")
        if st.button("Générer la représentation", type="primary"):
            try:
                donnees = parse_liste(donnees_raw, "Série statistique")
                if name == "histogramme_automatique":
                    nclasses = st.session_state["nombre_classes_graphique"]
                    resultat = graphiques.histogramme_automatique(donnees, nclasses)
                    fiche = pedagogie.expliquer(graphiques.histogramme_automatique, donnees, nombre_classes=nclasses)
                else:
                    resultat = getattr(graphiques, name)(donnees)
                    fiche = pedagogie.expliquer(getattr(graphiques, name), donnees)
                show(fiche)
                afficher_graphique(name, resultat, donnees)
            except Exception as exc:
                st.error(f"{type(exc).__name__} : {exc}")
    else:
        names = [n for n, f in inspect.getmembers(mod, inspect.isfunction)
                 if not n.startswith("_") and f.__module__ == mod.__name__ and n != "valider_donnees"]
        if menu == "Estimations": names.append("MOY")
        name = st.selectbox("Opération", names)
        run_form(getattr(mod, name), menu+name)
elif menu == "Lois de probabilité":
    names = ["Bernoulli", "Binomiale", "Poisson", "Geometrique", "Hypergeometrique", "UniformeDiscrete", "Uniforme", "Exponentielle", "Normale", "KhiDeux", "Student", "Fisher"]
    name = st.selectbox("Loi", names)
    cls = getattr(lois, name)
    params = {}
    for k in inspect.signature(cls).parameters:
        val = {"mu": 0}.get(k, 1)
        params[k] = st.text_input(k, json.dumps(val), key=name+k)
    try:
        obj = cls(**{k: json.loads(v) for k, v in params.items()})
        method = st.selectbox("Méthode", [m for m in ["probabilite", "densite", "repartition", "esperance", "variance", "ecart_type"] if hasattr(obj, m)])
        run_form(getattr(obj, method), name+method, obj)
    except (ValueError, TypeError, OverflowError) as exc:
        st.error(str(exc))
elif menu == "Variables aléatoires":
    kind = st.selectbox("Type", ["VA discrète", "Loi conjointe"])
    raw = st.text_input("Distribution (JSON)", '[[0,0.3],[1,0.7]]' if kind == "VA discrète" else '[[0,0,0.5],[1,1,0.5]]')
    try:
        rows = json.loads(raw)
        obj = va.VA(dict(rows)) if kind == "VA discrète" else va.LC({(a, b): p for a, b, p in rows})
        names = [m for m in ["proba", "rep", "esp", "var", "ecart_type", "moment", "moment_centre", "fonction_generatrice", "marginales", "covariance", "correlation", "combinaison"] if hasattr(obj, m)]
        m = st.selectbox("Méthode", names)
        run_form(getattr(obj, m), kind+m, obj)
    except (ValueError, TypeError, OverflowError) as exc:
        st.error(str(exc))
else:
    st.write("Modules chargés", list(modules))
    st.write("Version du moteur : 3.0 ; interface : 3.2")
    st.write("Notices pédagogiques enregistrées :", len(pedagogie.NOTICES))
    st.info("Les tests automatisés sont disponibles dans le dossier tests/ de l'archive.")
