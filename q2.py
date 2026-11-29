def chute_totale(supports_par_motif, chutes_par_motif):
    return sum(motif * chute
               for motif, chute in zip(supports_par_motif, chutes_par_motif)
               )


def taille_utilise(supports_par_motif, taille_par_motif):
    return sum(motif * taille
               for motif, taille in zip(supports_par_motif, taille_par_motif)
               )


def taux_utilisation(taille, chute):
    return taille / (taille + chute)
