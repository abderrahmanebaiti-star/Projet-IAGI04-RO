from helpers import *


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
