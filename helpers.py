from pulp import *


def creerPL(motifs, refs):
    # Initialisation de problème
    prob = LpProblem("Cartes", LpMinimize)

    # Création des variables de décision
    var = prob.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=LpInteger)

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


def modeliser_lp(prob, filename):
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
        .replace("_M", "_")
    )

    # Ecriture sur le fichier (filename)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(modele_style)


def parse_composition(composition):
    return {
        ref: int(nb)
        for ref_non_parsee in composition.split(", ")
        for ref, nb in [ref_non_parsee.split(" x")]
    }


def heading(message: str):
    return f"{f' [ {message} ] ':-^60}\n"


def chute_totale(supports_par_motif, chutes_par_motif):
    return sum(
        motif * chute for motif, chute in zip(supports_par_motif, chutes_par_motif)
    )


def taille_utilise(supports_par_motif, taille_par_motif):
    return sum(
        motif * taille for motif, taille in zip(supports_par_motif, taille_par_motif)
    )


def taux_utilisation(taille, chute):
    return taille / (taille + chute)
