import pulp as pl, pandas as pd

tables = pd.read_excel("DécoupeModelesGPU.xslx", sheet_name=None)

refs = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]

