from helpers import *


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
