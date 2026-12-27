from helpers import *


# --------------- [ Question 1 ] -----------------


def q1(motifs, refs):
    # Résolution de la relaxation linéaire
    z_optimal_lin, motifs_resolus_lin, refs_resolus_lin, prix_duaux = (
        rapport_resultatsPL(
            motifs, refs, LpContinuous, "Modèle_Relaxation_Linéaire.lp", True
        )
    )

    # Page suivante
    if confirmation("Passer à la page suivante? (Résolution de PL en nombres entiers)"):
        clear_screen()
    else:
        return False, None

    # Resolution de PL en nombres entiers
    z_optimal_entier, motifs_resolus_entier, refs_resolus_entier = rapport_resultatsPL(
        motifs, refs, LpInteger, "Modèle_Entier.lp", True
    )

    # Page suivante
    if confirmation("Passer à la page suivante? (Nombre total de supports débités)"):
        clear_screen()
    else:
        return False, None

    return True, (
        z_optimal_lin,
        motifs_resolus_lin,
        refs_resolus_lin,
        prix_duaux,
        z_optimal_entier,
        motifs_resolus_entier,
        refs_resolus_entier,
    )


# --------------- [ Question 2 ] -----------------


def q2(motifs, z_optimal_entier, motifs_resolus_entier):
    # Affichage de nombre de supports débités
    afficher_nbre_supports_debites(z_optimal_entier)

    # Page suivante
    if confirmation(
        "Passer à la page suivante? (Nombre de supports utilisés pour chaque motif)"
    ):
        clear_screen()
    else:
        return False, None

    # Affichage de nombre de supports utilisés selon chaque motif ({Mj : m_j})
    afficher_nbre_supports_util_par_motif(motifs_resolus_entier)

    # Page suivante
    if confirmation("Passer à la page suivante? (Chute totale)"):
        clear_screen()
    else:
        return False, None

    # Affichage de chute totale
    chute_totale = afficher_chute_totale(motifs, motifs_resolus_entier)

    # Page suivante
    if confirmation("Passer à la page suivante? (Taux d'utilisation)"):
        clear_screen()
    else:
        return False, None

    # Affichage de taux d'utilisation
    taille_util, taux_util = afficher_taux_utilisation(
        motifs, motifs_resolus_entier, chute_totale
    )

    # Page suivante
    if confirmation(
        "Passer à la page suivante? (Le tiers des motifs les plus utilisés)"
    ):
        clear_screen()
    else:
        return False, None

    return True, (chute_totale, taille_util, taux_util)


# --------------- [ Question 3 ] -----------------


def q3(
    motifs,
    refs,
    z_optimal_entier,
    motifs_resolus_entier,
    refs_resolus_entier,
    prix_duaux,
):
    # Affichage des motifs les plus utilisés
    afficher_motifs_plus_utilises(
        motifs, motifs_resolus_entier, len(motifs_resolus_entier) // 3
    )

    # Page suivante
    if confirmation("Passer à la page suivante? (Références à demande dépassée)"):
        clear_screen()
    else:
        return False, None

    # Affichage des références à demande dépassé
    afficher_refs_demande_depass(refs_resolus_entier)

    # Page suivante
    if confirmation(
        "Passer à la page suivante? (Recherche de nouveau motif améliorant)"
    ):
        clear_screen()
    else:
        return False, None

    # Détermination d'un nouveau motif M37 qui va améliorer la solution
    sol_optimal_nouv_motif, nouv_motif, taille_nouv_motif, nouv_motif_ameliorant = (
        chercher_nouveau_motif(refs, prix_duaux)
    )

    # Page suivante
    if confirmation(
        "Passer à la page suivante? (Résolution de PL avec nouveau motif améliorant)"
    ):
        clear_screen()
    else:
        return False, None

    # Si le nouveau motif est améliorant
    if nouv_motif_ameliorant:
        # Création une copie de DataFrame motifs
        motifs_avec_nouv_motif = motifs.copy()

        # Ajout de motif améliorant aux motifs
        motifs_ameliorant = ajouter_motif(
            motifs_avec_nouv_motif, nouv_motif, taille_nouv_motif
        )

        # Resolution de PL en nombres entiers avec le motif améliorant
        (
            z_optimal_motif_ameliorant,
            motifs_resolus_motif_ameliorant,
            refs_resolus_motif_ameliorant,
        ) = rapport_resultatsPL(
            motifs_ameliorant,
            refs,
            LpInteger,
            "Modèle_Entier_Motif_Améliorant.lp",
            True,
        )

        # Page suivante
        if confirmation(
            "Passer à la page suivante? (Comparaison entre la solution optimale avant et après ajout de motif)"
        ):
            clear_screen()
        else:
            return False, None

        # Comparaison entre la solution optimale avant et après ajout de motif M37
        comparaison_solutions_optimales(z_optimal_entier, z_optimal_motif_ameliorant)

    # Page suivante
    if confirmation("Passer à la page suivante? (Cas R05 double)"):
        clear_screen()
    else:
        return False, None

    return True, (
        sol_optimal_nouv_motif,
        nouv_motif,
        taille_nouv_motif,
        1 - sol_optimal_nouv_motif,
        nouv_motif_ameliorant,
    )


# --------------- [ Question 4 ] -----------------


def q4(motifs, refs, z_optimal_entier, motifs_resolus_entier):
    # Résolution de PL dans le cas R05 double, puis affichage des résultats
    afficher_resultats_cas_R05_double(
        motifs, refs, z_optimal_entier, motifs_resolus_entier
    )
