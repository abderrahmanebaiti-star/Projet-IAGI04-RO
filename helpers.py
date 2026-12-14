from pulp import *
import pandas as pd


def parse_composition(composition):
    return {
        ref: float(nb)
        for ref_non_parsee in composition.split(", ")
        for ref, nb in [ref_non_parsee.split(" x")]
    }


def heading(message: str):
    return f"{f' [ {message} ] ':=^60}\n"


def creerPL(motifs, refs, type_var_decis: str):
    # Initialisation de problème
    prob = LpProblem("Cartes", LpMinimize)

    # Détermination de type des variables de décision
    if type_var_decis.title() == "Entier":
        type_var_decis = LpInteger
    elif type_var_decis.title() == "Continu":
        type_var_decis = LpContinuous
    else:
        type_var_decis = LpBinary

    # Création des variables de décision
    var = prob.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=type_var_decis)

    # Fonction objectif
    prob += lpSum(var), "Nombre_Cartes"

    # Ajout des contraintes
    for ref, demande in refs[["Réf.", "Demande (pces)"]].itertuples(index=False):
        prob += (
            sum(
                composition.get(ref, 0) * var[motif]
                for composition, motif in motifs[["Composition", "Motif"]].itertuples(
                    index=False
                )
            )
            >= demande,
            ref,
        )
    return prob, var


def modeliser_lp(prob, filename, nom_var):
    # Sauvegarder le programme linéaire dans le fichier (filename)
    prob.writeLP(filename)

    # Lecture de contenu de fichier (filename)
    with open(filename, encoding="utf-8") as f:
        modele_brut = f.read()

    # Organisation
    modele_style = (
        modele_brut.replace("\n + ", " + ")
        .replace("\n >= ", " >= ")
        .replace("\n = ", " = ")
        .replace(f"_{nom_var}", "_")
    )

    # Ecriture sur le fichier (filename)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(modele_style)


def rapport_resultatsPL(motifs, refs, type_var_decis, filename, afficher_rapport):
    # Titres des rapports selon le type de variables
    titres_rapport = {
        "Entier": "[ Résolution de PL en nombres entiers ]",
        "Continu": "[ Résolution de la relaxation linéaire ]",
        "Binaire": "[ Résolution de PL en variables binaires ]",
    }

    # Création du programme linéaire
    probleme, m = creerPL(motifs, refs, type_var_decis)

    # Modélisation du programme linéaire
    modeliser_lp(probleme, filename, "M")

    # Résolution de problème
    probleme.solve(COIN_CMD(msg=False))

    # Solution optimale
    z_optimal = value(probleme.objective)

    # Valeurs optimales des variables de décision (motifs m_j)
    motifs_resolus = {motif: var.varValue for motif, var in m.items()}

    # Demandes satisfaites
    refs_resolus = {
        ref: -probleme.get_constraint_by_name(ref).slack for ref in refs["Réf."]
    }

    if type_var_decis == "Continu":
        # Prix duaux
        prix_duaux = {
            ref: probleme.get_constraint_by_name(ref).pi for ref in refs["Réf."]
        }
    else:
        prix_duaux = None

    if afficher_rapport:
        # Affichage de titre
        print(f"\n{f'{titres_rapport[type_var_decis].upper()}':=^60}\n")

        # Affichage de solution optimale
        print(heading("Solution optimale"))
        print(f"z* = {z_optimal}\n")

        # Affichage des valeurs optimales des variables de décision (motifs)
        print(heading("Valeurs optimales des variables de décision (m_j)"))
        for motif, resultat in motifs_resolus.items():
            print(f"{motif.replace("M", "m_")} = {resultat:>2}")
        print()

        # Affichage de demandes satisfaites
        print(heading("Demandes satisfaites"))
        for (ref, depasse), demande in zip(
            refs_resolus.items(), refs["Demande (pces)"]
        ):
            print(f"{ref} : {demande + depasse:>3} >= {demande:>3}")
        print()

        if prix_duaux:
            # Affichage des prix duaux
            print(heading("Prix duaux"))
            for dual, val in prix_duaux.items():
                print(f"{dual} : {val:>3}")
            print()

        # Afficher le nom de fichier .lp
        print(f"Voir le modèle maître dans le fichier: '{filename}'\n")

        # Fin rapport
        print(heading("FIN"))

    # Retour des résultats
    if prix_duaux:
        return z_optimal, motifs_resolus, refs_resolus, prix_duaux
    return z_optimal, motifs_resolus, refs_resolus


def afficher_nbre_supports_debites(n):
    # Affichage de nombre de supports débités (Solution optimale)
    print(heading("Nombre total de supports débités"))
    print(f"nbre_total_supports_debite = {n}\n")
    print(heading("FIN"))


def afficher_nbre_supports_util_par_motif(motifs_resolus):
    # Affichage de nombre de supports utilisés selon chaque motif ({Mj : m_j})
    print(heading("Nombre de supports utilisés pour chaque motif"))
    for motif, resultat in motifs_resolus.items():
        print(f"{motif} = {resultat:>2} supports")
    print()
    print(heading("FIN"))


def chute_totale(supports_par_motif, chutes_par_motif):
    return sum(
        motif * chute for motif, chute in zip(supports_par_motif, chutes_par_motif)
    )


def afficher_chute_totale(motifs, motifs_resolus):
    # Dictionnaire des chutes par motif
    chutes_par_motif = {
        motif: float(chute) for motif, chute in zip(motifs["Motif"], motifs["Chute"])
    }

    # Calcul de chute totale
    chute_tot = chute_totale(motifs_resolus.values(), chutes_par_motif.values())

    # Affichage de chute totale
    print(heading("Chute totale"))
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
    print(heading("Taux d'utilisation"))
    print(f"taux_utilisation = {taux_util * 100:.2f} %\n")

    print(heading("FIN"))

    return taille_util, taux_util


def afficher_motifs_plus_utilises(motifs, motifs_resolus):
    # Détermination des motifs les plus utilisés
    plus_utilise = sorted(
        motifs["Motif"], key=lambda motif: motifs_resolus[motif], reverse=True
    )[: len(motifs_resolus) // 3]

    # Affichage des motifs les plus utilisés
    print(heading("Le tiers des motifs les plus utilisés"))
    print(f"{", ".join(plus_utilise)}\n")

    print(heading("FIN"))


def afficher_refs_demande_depass(refs_resolus):
    # Détermination des références à demande dépassée
    ref_demande_depassee = [ref for ref, depasse in refs_resolus.items() if depasse]

    # Affichage des références à demande dépassée
    print(heading("Références à demande dépassée"))
    print(f"{", ".join(ref_demande_depassee)}\n")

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
        "Contrainte",
    )

    # Résolution de programme linéaire
    prob.solve(COIN_CMD(msg=False))

    # Modélisation de programme linéaire
    modeliser_lp(prob, "Nouveau_Motif.lp", "R")

    # Nouveau motif obtenu
    nouv_motif = {ref: v.varValue for ref, v in variables.items()}

    # Solution optimale
    z_optimal = value(prob.objective)

    # Taille de nouveau motif (en Mo)
    taille_nouv_motif = sum(tailles_refs[ref] * nouv_motif[ref] for ref in nouv_motif)

    # Cout réduit (s'il est négatif donc cette solution est bénéfique)
    cout_reduit = 1 - z_optimal

    return z_optimal, nouv_motif, taille_nouv_motif, cout_reduit


def verifier_nouveau_motif(nouv_motif, cout_reduit):
    # Afficher le nouveau motif
    combination_motif = ", ".join(
        f"{motif} x{round(coeff)}" for motif, coeff in nouv_motif.items() if coeff > 0
    )
    print(f"Nouveau motif: {combination_motif}")

    # 1e-6 = 1 * 10^(-6) = 0.000001
    if cout_reduit < -1e-6:
        print("Ce nouveau motif est améliorant !")
        return True
    elif cout_reduit > 1e-6:
        print("Ce nouveau motif n'est pas améliorant")
        return False
    else:
        print("Le coût réduit est nul : aucun changement de la valeur optimale")
        return False


def ajouter_motif(motifs, nouveau_motif: dict, taille_nouv_motif):
    # Trouver le numéro de dernier motif
    dernier_numero_motif = motifs["Motif"].str[1:].astype(int).max()
    nouveau_numero_motif = dernier_numero_motif + 1

    # Creation de nouveau motif en format convenable pour l'ajouter dans le DataFrame motifs
    nouveau_motif = {
        "Motif": f"M{nouveau_numero_motif:02d}",
        "Composition": nouveau_motif,
        "Taille utilisée": taille_nouv_motif,
        "Chute": 8000 - taille_nouv_motif,
    }

    # Ajout de nouveau motif dans le DataFrame motifs puis retour des résultats
    return pd.concat([motifs, pd.DataFrame([nouveau_motif])], ignore_index=True)


def comparaison_solutions_optimales(z_optimal_old, z_optimal_new, tol=1e-6):
    diff = z_optimal_old - z_optimal_new

    print(heading("Comparaison des solutions optimales"))
    print(heading("(Avant et après ajout de motif)"))

    # Si la nouvelle solution optimale est inférieure à l'ancienne
    if diff > tol:
        print("Amélioration de solution optimale !")
        print(
            f"Réduction des cartes : {z_optimal_old:.2f} - {z_optimal_new:.2f} = {diff:.2f} cartes"
        )
        print(f"Gain relatif : {diff / z_optimal_old * 100:.2f} %\n")

    # Si la nouvelle solution optimale est supérieure à l'ancienne
    elif diff < -tol:
        print("Non amélioration de solution optimale")
        print(
            f"Augmentation des cartes : {z_optimal_new:.2f} - {z_optimal_old:.2f} = {-diff:.2f} cartes\n"
        )

    # Si les deux solutions sont égaux
    else:
        print("Aucun changement de solution optimale\n")

    print(heading("FIN"))


def afficher_resultats_cas_R05_double(motifs, refs, z_optimal, motifs_resolus):
    # Affichage de titre
    print(heading("Scénario : demande de R05 doublée"))

    # Doublement de la demande du fragment R05
    refs_s5 = refs.copy()
    demande_initiale = refs_s5.at[4, "Demande (pces)"]
    refs_s5.at[4, "Demande (pces)"] *= 2
    print(f"{refs_s5.to_string()}\n")

    # Résolution de problème linéaire (cas R05 double) (sans afficher le rapport)
    z_s5, motifs_resolus_s5, refs_s5 = rapport_resultatsPL(
        motifs, refs_s5, "Entier", "Modèle_Scénario_R05_Double.lp", False
    )

    # Affichage de comparaison entre demande et nombre de supports débités initiale et double
    print(f"Demande de R05 : {demande_initiale} -> {2 * demande_initiale}")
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

    print(heading("FIN"))

    # Retour des résultats
    return z_s5, motifs_resolus_s5, refs_s5
