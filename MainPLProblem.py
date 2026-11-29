from pulp import *
import pandas as pd

from q2 import chute_totale, taille_utilise, taux_utilisation

tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

refs   = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]


def parse_composition(composition):
    return {
                    ref: int(nb)
            for ref_non_parsee in composition.split(", ")
                for ref, nb in [ref_non_parsee.split(" x")]
            }


motifs["Composition"] = motifs["Composition"].apply(parse_composition)

# Dictionnaire des chutes par motif
chutes_par_motif = {
                        motif: int(chute)
                    for motif, chute in zip(motifs["Motif"], motifs["Chute"])
                    }

# Dictionnaire des tailles par motif
tailles_par_motif = {
                         motif: int(taille)
                     for motif, taille in zip(motifs["Motif"], motifs["Taille utilisée"])
                     }

probleme = LpProblem("Cartes", LpMinimize)

m = probleme.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=LpInteger)

probleme += lpSum(m), "Nombre_Cartes"

for ref, demande in zip(refs["Réf."], refs["Demande (pces)"]):
    probleme += (
        sum(
                composition.get(ref, 0) * m[motif]
            for composition, motif in zip(motifs["Composition"], motifs["Motif"])
        )
        >= demande,
        ref
    )


probleme.writeLP("Modèle_Projet_IAGI04.lp")

with open("Modèle_Projet_IAGI04.lp", encoding="utf-8") as f:
    modele_brut = f.read()

modele_style = (
                modele_brut.replace("\n + " , " + ")
                           .replace("\n >= ", " >= ")
                           .replace("\n = " , " = ")
                           .replace("_M"    , "_")
                )

with open("Modèle_Projet_IAGI04.lp", "w", encoding="utf-8") as f:
    f.write(modele_style)

stats = probleme.solve()

z_optimal = int(value(probleme.objective))

motifs_resolus = {motif: int(var.varValue) for motif, var in m.items()}
print(motifs_resolus)
print(chutes_par_motif)

refs_resolus = {
                ref: int(-probleme.get_constraint_by_name(ref).slack) for ref in refs["Réf."]
                }

print(f"Nombre de cartes découpés: {z_optimal}")
for motif, resultat in motifs_resolus.items():
    print(f"{str(motif.replace("M", "m_"))} = {resultat}")
for ref, resultat in refs_resolus.items():
    print(f"{ref} sera créé {resultat} fois plus que les demandes")

# Calcul de chute totale
chute_tot = chute_totale(motifs_resolus.values(), chutes_par_motif.values())
print(f"Chute totale: {chute_tot}")

# Calcul de taux d'utilisation de la matière
taille_util = taille_utilise(motifs_resolus.values(), tailles_par_motif.values())

taux_util = taux_utilisation(taille_util, chute_tot)
print(f"Taux d'utilisation: % {taux_util * 100:.2f}")
