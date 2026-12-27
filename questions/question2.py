from helpers import *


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
