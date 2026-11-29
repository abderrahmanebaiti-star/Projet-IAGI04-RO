from pulp import *
import pandas as pd

tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

refs = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]

def parse_composition(composition):
	comp = {
				ref: int(nb)
        for ref_non_parsee in composition.split(", ")
        	for ref, nb in [ref_non_parsee.split(" x")]
			}
	return {ref: comp.setdefault(ref, 0) for ref in refs["Réf."]}

motifs["Composition"] = motifs["Composition"].apply(parse_composition)


probleme = LpProblem("Cartes", LpMinimize)

m = probleme.add_variable_dicts("m", motifs["Motif"], lowBound=0, cat=LpInteger)

probleme += lpSum(m), "Nombre_Cartes"

for ref, demande in zip(refs["Réf."], refs["Demande (pces)"]):
	probleme += (sum(composition[ref] * m[motif]
					 for composition, motif in zip(motifs["Composition"], motifs["Motif"])
					 ) >= demande, ref)


probleme.writeLP("Modèle_Projet_IAGI04.lp")

with open("Modèle_Projet_IAGI04.lp", encoding="utf-8") as f:
	modele_brut = f.read()

modele_style = (modele_brut.replace("\n + " , " + " )
			   			   .replace("\n >= ", " >= ")
			   			   .replace("\n = " , " = " )
			   			   .replace("_M"    ,  "_"  )
			   )

with open("Modèle_Projet_IAGI04.lp", "w", encoding="utf-8") as f:
	f.write(modele_style)

stats = probleme.solve()

z_optimal = int(value(probleme.objective))
motifs_resolus = {motif: int(var.varValue) for motif, var in m.items()}
refs_resolus = {ref: int(- probleme.get_constraint_by_name(ref).slack) for ref in refs["Réf."]}

print(f"Nombre de cartes découpés: {z_optimal}")
for motif, resultat in motifs_resolus.items():
	print(f"m_{str(motif).replace("M", "")} = {resultat}")
for ref, resultat in refs_resolus.items():
	print(f"{ref} sera créé {resultat} fois plus que les demandes")