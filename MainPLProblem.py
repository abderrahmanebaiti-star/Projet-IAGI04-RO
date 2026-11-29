import pulp as pl, pandas as pd

tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

refs = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]

for pos, composition in enumerate(motifs["Composition"]):
	comp_parsee = composition.split(", ")
	for i_ref, ref_non_parsee in enumerate(comp_parsee):
		ref, nb = tuple(ref_non_parsee.split(" x"))
		nb = int(nb)
		comp_parsee[i_ref] = (ref, nb)
	motifs[pos] = comp_parsee

