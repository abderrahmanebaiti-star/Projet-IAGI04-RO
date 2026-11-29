import pandas as pd
from pulp import *


def chute_totale(nbre_supports_par_motif, chutes_par_motif):
    chute_totale = 0
    for motif, chute in zip(nbre_supports_par_motif, chutes_par_motif):
        chute_totale += motif * chute
    return chute_totale


def taille_utilise(nbre_supports_par_motif, taille_par_motif):
    taille_utilise = 0
    for motif, taille in zip(nbre_supports_par_motif, taille_par_motif):
        taille_utilise += motif * taille
    return taille_utilise


def taux_utilisation(taille_utilise, chute_totale):
    return taille_utilise / (taille_utilise + chute_totale)
