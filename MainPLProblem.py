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