import os
from pulp import *
import pandas as pd

DOSSIER_SORTIE = "programmes_lineaires"

os.makedirs(DOSSIER_SORTIE, exist_ok=True)

solveur = COIN_CMD(msg=False)

a_propos_texte = """Ce programme Python a été développé dans le cadre du
Projet 4, sous le nom :

« Découpe de modèles en fragments placés sur cartes GPU »

Ce projet s'inscrit dans le cadre des mini-projets de
Recherche Opérationnelle.

* Objectifs :
Modéliser le problème étudié à l'aide de la programmation
linéaire, déterminer une solution optimale et analyser
les résultats obtenus.

* Réalisé par: Baiti Abderrahmane & Grandi Abdellah
* Version: v1.1
* Filière: IAGI
* Année Universitaire: 2026/2027
            """


def clear_screen():
    # 'nt' pour Windows;  sinon, Linux ou macOS
    os.system("cls" if os.name == "nt" else "clear")


def afficher_menu():
    # Choix possibles
    liste_choix = {0: "Quitter", 1: "Commencer", 2: "A propos"}

    # Afficher les options
    print(heading("Projet 4 - R.O"))
    print("1) Commencer\n")
    print("2) A propos\n")
    print("0) Quitter\n")
    print(heading("v1.1"))

    # Demande de choix de l'utilisateur
    while True:
        try:
            choix = int(input("--> Veuillez saisir le numéro de l'option souhaitée : "))
        except ValueError:
            print("Choix invalide!\n")
        else:
            if choix not in liste_choix:
                print("Choix invalide!\n")
            else:
                break

    return liste_choix, choix


def continuer(message):
    input(f"--> {message}")


def confirmation(message):
    # Demande de confirmation de l'utilisateur
    while True:
        choix = input(f"--> {message} [y/n]: ").strip().lower()

        if choix in ["y", "o", "yes", "oui"]:
            return 1
        elif choix in ["n", "no", "non"]:
            return 0
        else:
            print("Choix invalide!\n")


def a_propos():
    # Afficher des informations sur le projet
    print(heading("A PROPOS"))

    print(a_propos_texte)

    print(heading("FIN"))



def parse_composition(composition):
    return {
        ref: int(nb)
        for ref_non_parsee in composition.split(", ")
        for ref, nb in [ref_non_parsee.split(" x")]
    }


def verifier_donnees(motifs, refs):
    capacite = 8000

    # Vérification des tailles
    assert all(
        sum(
            nb * refs.loc[refs["Réf."] == ref, "Taille"].iloc[0]
            for ref, nb in comp.items()
        )
        == t_i
        for comp, t_i in zip(motifs["Composition"], motifs["Taille utilisée"])
    ), "Il y a des tailles incohérentes"
    print("Tous les tailles sont vérifiées.")

    # Vérification de la cohérence des chutes
    assert all(
       t_i + chute == capacite
       for t_i, chute in zip(motifs["Taille utilisée"], motifs["Chute"])
   ), "Quelques chutes ne sont pas cohérentes"
    print("Tous les chutes sont cohérentes.")

    # Vérification de la validité des chutes
    assert all(
        chute < capacite for chute in motifs["Chute"]
    ), "Il y a des tailles qui dépassent celle de la carte."
    print("Tous les chutes sont positives et inférieures à la taille exigée.")


def heading(message: str):
    return f"{f' [ {message} ] ':=^60}\n"


def creerPL(motifs, refs, mode):
    # Initialisation de problème
    prob = LpProblem("Cartes", LpMinimize)

    # Création des variables de décision
    var = prob.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=mode)

    # Fonction objectif
    prob += lpSum(var), "Nombre_Cartes"

    # Ajout des contraintes
    for ref, demande in zip(refs["Réf."], refs["Demande (pces)"]):
        prob += (
            sum(
                composition.get(ref, 0) * var[motif]
                for composition, motif in zip(motifs["Composition"], motifs["Motif"])
            )
            >= demande,
            ref,
        )
    return prob, var


def modeliser_lp(prob, filename, varname):
    # Sauvegarder le programme linéaire dans le fichier (filename)
    prob.writeLP(filename)

    # Lecture de contenu de fichier (filename)
    with open(filename, encoding="utf-8") as f:
        modele_brut = f.read()

    # Organisation
    modele_style = (
        modele_brut.replace("\n + ", " + ")
        .replace("\n >= ", " >= ")
        .replace("\n <=", " <= ")
        .replace("\n = ", " = ")
        .replace(f"_{varname}", "_")
    )

    # Écriture sur le fichier (filename)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(modele_style)


def rapport_resultatsPL(motifs, refs, mode, filename, afficher_rapport=True):
    # Titres des rapports selon le type de variables
    titres_rapport = {
        LpInteger: "[ Résolution de PL en nombres entiers ]",
        LpContinuous: "[ Résolution de la relaxation linéaire ]",
        LpBinary: "[ Résolution de PL en variables binaires ]",
    }

    # Création du programme linéaire
    probleme, m = creerPL(motifs, refs, mode)

    # Chemin de fichier .lp
    path_lp = os.path.join(DOSSIER_SORTIE, filename)

    # Modélisation du programme linéaire
    modeliser_lp(probleme, path_lp, "M")

    # Résolution de problème
    probleme.solve(solveur)

    # Solution optimale
    z_optimal = value(probleme.objective)

    # Valeurs optimales des variables de décision (motifs m_j)
    motifs_resolus = {motif: var.varValue for motif, var in m.items()}

    # Demandes satisfaites
    refs_resolus = {
        ref: -probleme.get_constraint_by_name(ref).slack for ref in refs["Réf."]
    }

    if afficher_rapport:
        # Affichage de titre
        print(f"\n{f'{titres_rapport[mode].upper()}':=^60}\n")

        # Affichage de solution optimale
        print(heading("Solution optimale"))
        print(f"z* = {z_optimal:.5g}\n")

        # Affichage des valeurs optimales des variables de décision (motifs)
        print(heading("Valeurs optimales des variables de décision (m_j)"))
        for motif, resultat in motifs_resolus.items():
            print(f"{motif.replace("M", "m_")} = {resultat:<2.4g}")
        print()

        # Affichage de demandes satisfaites
        print(heading("Demandes satisfaites"))
        fix_format: int = 6 if mode == LpContinuous else 3
        for (ref, depasse), demande in zip(
            refs_resolus.items(), refs["Demande (pces)"]
        ):
            print(f"{ref} : {demande + depasse:<{fix_format}.5g} >= {demande:>3}")
        print()

        if mode == LpContinuous:
            # Prix duaux
            prix_duaux = {
                ref: probleme.get_constraint_by_name(ref).pi for ref in refs["Réf."]
            }

            # Affichage des prix duaux
            print(heading("Prix duaux"))
            for dual, val in prix_duaux.items():
                print(f"{dual} : {val:.4g}")
            print()

        # Afficher le nom de fichier .lp
        print(f"Voir le modèle maître dans le fichier: '{path_lp}'\n")

        # Fin rapport
        print(heading("FIN"))

    # Retour des résultats
    if mode == LpContinuous:
        return z_optimal, motifs_resolus, refs_resolus, prix_duaux
    return int(z_optimal), motifs_resolus, refs_resolus


def afficher_nbre_supports_debites(n):
    # Affichage de nombre de supports débités (Solution optimale)
    print(heading("NOMBRE TOTAL DE SUPPORTS DÉBITÉS"))
    print(f"Entier z* = {n}\n")
    print(heading("FIN"))


def afficher_nbre_supports_util_par_motif(motifs_resolus):
    # Affichage de nombre de supports utilisés selon chaque motif ({Mj : m_j})
    print(heading("NOMBRE DE SUPPORTS UTILISÉS POUR CHAQUE MOTIF"))
    for motif, resultat in motifs_resolus.items():
        print(f"{motif} : {int(resultat):>4} supports")
    print()
    print(heading("FIN"))


def chute_totale(supports_par_motif, chutes_par_motif):
    return sum(
        motif * chute for motif, chute in zip(supports_par_motif, chutes_par_motif)
    )


def afficher_chute_totale(motifs, motifs_resolus):
    # Dictionnaire des chutes par motif
    chutes_par_m = {
        motif: int(chute) for motif, chute in zip(motifs["Motif"], motifs["Chute"])
    }

    supports_par_m, chutes_par_m = motifs_resolus.values(), chutes_par_m.values()
    # Calcul de chute totale
    chute_tot = sum(motif * chute for motif, chute in zip(supports_par_m, chutes_par_m))

    # Affichage de chute totale
    print(heading("CHUTE TOTALE"))
    print(f"chute_totale = {chute_tot}\n")

    print(heading("FIN"))

    return chute_tot


def taille_utilise(supports_par_motif, taille_par_motif):
    return sum(
        motif * taille for motif, taille in zip(supports_par_motif, taille_par_motif)
    )


def taux_utilisation(taille, chute):
    return taille / (taille + chute)


def afficher_taux_utilisation(motifs, motifs_resolus, chute_tot):
    # Dictionnaire des tailles par motif
    tailles_par_motif = {
        motif: float(taille)
        for motif, taille in zip(motifs["Motif"], motifs["Taille utilisée"])
    }

    # Calcul de la taille utilisé
    taille_util = taille_utilise(motifs_resolus.values(), tailles_par_motif.values())

    # Calcul de taux d'utilisation de la matière
    taux_util = taux_utilisation(taille_util, chute_tot)

    # Affichage de taux d'utilisation de la matière
    print(heading("TAUX D'UTILISATION"))
    print(f"taux_utilisation = {taux_util * 100:.2f} %\n")

    print(heading("FIN"))

    return taille_util, taux_util


def afficher_motifs_plus_utilises(motifs, motifs_resolus, top):
    # Détermination des motifs les plus utilisés
    plus_utilise = sorted(
        motifs["Motif"], key=lambda motif: motifs_resolus[motif], reverse=True
    )[:top]

    # Affichage des motifs les plus utilisés
    print(heading(f"Les motifs les plus utilisés (Top {top})"))
    print(f"{", ".join(plus_utilise)}\n")

    print(heading("FIN"))


def afficher_refs_demande_depass(refs_resolus):
    # Triage des références résolues par dépassement en ordre décroissant
    refs_resolus_triee = sorted(
        refs_resolus, key=lambda r: refs_resolus[r], reverse=True
    )

    # Détermination des références avec dépassement en ordre décroissant
    refs_avec_depasse = {
        ref: refs_resolus[ref] for ref in refs_resolus_triee if refs_resolus[ref] > 0
    }

    # Affichage des références à demande dépassée
    print(heading("RÉFÉRENCES À DEMANDE DÉPASSÉE"))

    for ref, depasse in refs_avec_depasse.items():
        print(f"{ref}: {depasse} pièces")
    print()

    print(heading("FIN"))


def chercher_nouveau_motif(refs, prix_duaux: dict, capacite=8000):
    # Détermination des tailles des références utiles
    tailles_refs = {
        ref: taille
        for ref, taille in zip(refs["Réf."], refs["Taille"])
        if ref in prix_duaux
    }

    # Création de programme linéaire : Maximisation de valeur de motif
    prob = LpProblem("Nouveau_Motif", LpMaximize)

    # Détermination des variables de décision
    variables = prob.add_variable_dicts(
        "r", prix_duaux.keys(), lowBound=0, cat=LpInteger
    )

    # Fonction objectif
    prob += (
        lpSum(dual * variables[ref] for ref, dual in prix_duaux.items()),
        "Nouveau_Motif",
    )

    # Contrainte
    prob += (
        lpSum(tailles_refs[ref] * variables[ref] for ref in prix_duaux) <= capacite,
        "Contrainte de taille",
    )

    # Résolution de programme linéaire
    prob.solve(solveur)

    # Chemin de fichier .lp
    path_lp = os.path.join(DOSSIER_SORTIE, "Nouveau_Motif.lp")

    # Modélisation de programme linéaire
    modeliser_lp(prob, path_lp, "R")

    # Nouveau motif obtenu
    nouv_motif = {ref: v.varValue for ref, v in variables.items()}

    # Solution optimale
    sol_optimal = value(prob.objective)

    # Taille de nouveau motif (en Mo)
    taille_nouv_motif = sum(tailles_refs[ref] * nouv_motif[ref] for ref in nouv_motif)

    # Afficher résolution de PL qui détermine le nouveau motif
    nouv_motif_ameliorant = rapport_nouveau_motifPL(
        sol_optimal, nouv_motif, "Nouveau_Motif.lp"
    )

    return sol_optimal, nouv_motif, taille_nouv_motif, nouv_motif_ameliorant


def rapport_nouveau_motifPL(sol_optimal, nouv_motif, filename):
    # Affichage de titre
    print(heading("RÉSOLUTION DE PL - RECHERCHE DE NOUVEAU MOTIF"))

    # Affichage de solution optimale
    print(heading("Solution optimale"))
    print(f"solution_optimale = {sol_optimal:.2f}\n")

    # Affichage des valeurs optimales des variables de décision (motifs)
    print(heading("Valeurs optimales des références (r_j)"))
    for ref, resultat in nouv_motif.items():
        print(f"{ref.replace("R", "r_")} = {resultat:.4g}")
    print()

    # Chemin de fichier .lp
    path_lp = os.path.join(DOSSIER_SORTIE, filename)

    # Afficher le nom de fichier .lp
    print(f"Voir le modèle maître dans le fichier: '{path_lp}'\n")

    # Vérification de nouveau motif par le coût réduit
    nouv_motif_ameliorant = verifier_nouveau_motif(nouv_motif, sol_optimal)

    # Fin rapport
    print(heading("FIN"))

    return nouv_motif_ameliorant


def verifier_nouveau_motif(nouv_motif, sol_optimal):
    # Déterminer le coût réduit
    cout_reduit = 1 - sol_optimal

    # Afficher le nouveau motif et le coût réduit
    combination_motif = ", ".join(
        f"{motif} x{round(coeff)}" for motif, coeff in nouv_motif.items() if coeff > 0
    )
    print(f"Nouveau motif: {combination_motif}\n")
    print(f"Coût réduit = 1 - {sol_optimal:.2f} = {cout_reduit:.2f}\n")

    # Erreur de calcul Python pour les float : 0 ≃ 1e-6 = 1 * 10^(-6) = 0.000001
    if cout_reduit < 1e-6:
        print("Ce nouveau motif est améliorant ! (coût réduit < 0)\n")
        return True
    elif cout_reduit > -1e-6:
        print("Ce nouveau motif n'est pas améliorant (coût réduit > 0)\n")
        return False
    else:
        print("Le coût réduit est nul : aucun changement de la valeur optimale\n")
        return False


def ajouter_motif(motifs, nouveau_motif: dict, taille_nouv_motif):
    capacite = 8000
    # Trouver le numéro de dernier motif
    nouveau_numero_motif = len(motifs["Motif"]) + 1

    # Creation de nouveau motif en format convenable pour l'ajouter dans le DataFrame motifs
    nouveau_motif = {
        "Motif": f"M{nouveau_numero_motif:02d}",
        "Composition": nouveau_motif,
        "Taille utilisée": taille_nouv_motif,
        "Chute": capacite - taille_nouv_motif,
    }

    # Vérification
    assert nouveau_motif["Chute"] > 0, "Taille supérieure à la taille exigée"

    # Ajout de nouveau motif dans le DataFrame motifs puis retour des résultats
    return pd.concat([motifs, pd.DataFrame([nouveau_motif])], ignore_index=True)


def comparaison_solutions_optimales(z_optimal_old, z_optimal_new):
    diff = z_optimal_old - z_optimal_new

    print(heading("COMPARAISON DES SOLUTIONS OPTIMALES"))

    # Si la nouvelle solution optimale est inférieure à l'ancienne
    if diff > 0:
        print("Amélioration de solution optimale !\n")
        print(
            f"Réduction des cartes : {z_optimal_old} - {z_optimal_new} = {diff} cartes\n"
        )
        print(f"Gain relatif : {diff / z_optimal_old * 100:.2f} %\n")

    # Si la nouvelle solution optimale est supérieure à l'ancienne
    elif diff < 0:
        print("Non amélioration de solution optimale")
        print(
            f"Augmentation des cartes : {z_optimal_new} - {z_optimal_old} = {diff} cartes\n"
        )

    # Si les deux solutions sont égaux
    else:
        print("Aucun changement de solution optimale\n")

    print(heading("FIN"))


def afficher_resultats_cas_R05_double(motifs, refs, z_optimal, motifs_resolus):
    # Affichage de titre
    print(heading("SCÉNARIO : DEMANDE DE R05 DOUBLÉE"))

    # Doublement de la demande du fragment R05
    refs_s5 = refs.copy()
    demande_initiale = refs_s5.at[4, "Demande (pces)"]
    refs_s5.at[4, "Demande (pces)"] *= 2
    print(refs_s5.head(6).to_string(index=False), end="\n...\n\n")

    # Résolution de problème linéaire (cas R05 double) (sans afficher le rapport)
    z_s5, motifs_resolus_s5, refs_s5 = rapport_resultatsPL(
        motifs, refs_s5, LpInteger, "Modèle_Scénario_R05_Double.lp", False
    )

    # Chemin de fichier .lp
    path_lp = os.path.join(DOSSIER_SORTIE, "Modèle_Scénario_R05_Double.lp")

    print(f"Voir le modèle maître dans le fichier: '{path_lp}'\n")
    # Affichage de comparaison entre demande et nombre de supports débités initiale et double
    print(f"Demande de R05 : {demande_initiale} -> {2 * demande_initiale}\n")
    print(f"Nombre de supports débités : {z_s5} (avant : {z_optimal})\n")

    # Dictionnaire de changements des motifs résolus après doublement de R05
    changements = {
        motif: (motifs_resolus[motif], resultat)
        for motif, resultat in motifs_resolus_s5.items()
        if resultat != motifs_resolus[motif]
    }

    # S'il y a une différence entre les deux cas
    if changements:
        print("Supports par motif modifiés :")
        for motif, (avant, apres) in changements.items():
            print(f"    {motif} : {apres} (était {avant})")
        print()

    # S'il n'y a pas de changements des motifs résolus
    else:
        print("Rien n'a changé\n")

    print("\n" + heading("FIN"))
