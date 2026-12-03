from MainPLProblem import *

refs.at[4, "Demande (pces)"] *= 2
print(refs.to_string())

probleme_s5, m_s5 = creerPL()

stats_s5 = probleme_s5.solve(solveur)

modeliser_lp(probleme_s5, "Modèle_Scénario_R05_doublé.lp")

motifs_resolus_s5 = {motif: int(var.varValue) for motif, var in m_s5.items()}

z_s5 = int(value(probleme_s5.objective))

print(f"Avec ce scénario (Demandes de R05: {(d5 := refs.at[4, "Demande (pces)"]//2)} -> {2 * d5}):")
print(f"    Nombre de supports débités: {z_s5}\n")

if any(resultat_s5 != resultat_avant for resultat_s5, resultat_avant in zip(motifs_resolus_s5.values(), motifs_resolus.values())):
    print("    Les nombres des supports par motif adaptés: ")
    for (motif, resultat_s5), resultat_avant in zip(motifs_resolus_s5.items(), motifs_resolus.values()):
        if resultat_s5 != resultat_avant:
            print(f"        {motif} : {resultat_s5} (était {resultat_avant})")
else:
    print("    Rien a changé.")