from pulp import *
import pandas as pd, numpy as np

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