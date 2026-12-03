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
                    for motif, chute in motifs[["Motif", "Chute"]].itertuples(index=False)
                    }

# Dictionnaire des tailles par motif
tailles_par_motif = {
                         motif: int(taille)
                     for motif, taille in motifs[["Motif", "Taille utilisée"]].itertuples(index=False)
                     }

solveur = COIN_CMD(msg=False)

def creerPL():
    prob = LpProblem("Cartes", LpMinimize)

    var = prob.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=LpInteger)

    prob += lpSum(var), "Nombre_Cartes"

    for ref, demande in refs[["Réf.", "Demande (pces)"]].itertuples(index=False):
        prob += (
            sum(
                    composition.get(ref, 0) * var[motif]
                for composition, motif in motifs[["Composition", "Motif"]].itertuples(index=False)
            )
            >= demande,
            ref
        )
    return prob, var

probleme, m = creerPL()


def modeliser_lp(prob, filename):
    prob.writeLP(filename)

    with open(filename, encoding="utf-8") as f:
        modele_brut = f.read()

    modele_style = (
                    modele_brut.replace("\n + " , " + ")
                               .replace("\n >= ", " >= ")
                               .replace("\n = " , " = ")
                               .replace("_M"    , "_")
                    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(modele_style)

# 1.
modeliser_lp(probleme, "Modèle_Projet_IAGI04.lp")
print("Modèle (Voir le fichier .lp créé)")

stats = probleme.solve(solveur)

z_optimal = int(value(probleme.objective))

motifs_resolus = {motif: int(var.varValue) for motif, var in m.items()}

refs_resolus = {
                ref: int(-probleme.get_constraint_by_name(ref).slack) for ref in refs["Réf."]
                }


print("Résolution : \n")
print(f"z optimal : {z_optimal}\n")
for motif, resultat in motifs_resolus.items():
    print(f"{motif.replace("M", "m_")} = {resultat:>2}")
print()
for (ref, depasse), demande in zip(refs_resolus.items(), refs["Demande (pces)"]):
    print(f"{ref} : {demande + depasse:>3} >= {demande:>3}")
print()

# 2.
# Nombre de supports débités (== z optimal)
print(f"Nombre total de supports débités: {z_optimal}\n")

# Nombre de supports utilisés selon chaque motif (== {Mj : m_j})
print(f"Nombre de supports utilisés pour chaque motif:")
for motif, resultat in motifs_resolus.items():
    print(f"    {motif} : {resultat:>2} supports")
print()

# Calcul de chute totale
chute_tot = chute_totale(motifs_resolus.values(), chutes_par_motif.values())
print(f"Chute totale: {chute_tot}")

# Calcul de taux d'utilisation de la matière
taille_util = taille_utilise(motifs_resolus.values(), tailles_par_motif.values())

taux_util = taux_utilisation(taille_util, chute_tot)
print(f"Taux d'utilisation: {taux_util * 100:.2f}%")
print()

# 3.
plus_utilise = sorted(
                      motifs["Motif"],
                      key=lambda motif: motifs_resolus[motif],
                      reverse=True
                      )
print( "Le tiers des motifs les plus utilisés: \n"
      f"{", ".join(plus_utilise)[: len(motifs_resolus) // 3]}")

ref_demande_depassee = [ref for ref, depasse in refs_resolus.items() if depasse]

print( "Références à demande dépassée: \n"
      f"{", ".join(ref_demande_depassee)}\n")