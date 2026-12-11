from pulp import *
import pandas as pd

from helpers import (
    creerPL,
    modeliser_lp,
    parse_composition,
    heading,
    chute_totale,
    taille_utilise,
    taux_utilisation,
)


def main():
    # Lecture des tables Excel de fichier (DécoupeModelesGPU.xlsx)
    tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

    # Extraction de les réferences et les motifs
    refs = tables["TaillesDemandesRéférences"]
    motifs = tables["CompostionsMotifs"]

    # Dictionnaire de composition de chaque motif
    motifs["Composition"] = motifs["Composition"].apply(parse_composition)

    # Création du programme linéaire
    probleme, m = creerPL(motifs, refs)

    # ---------- [ Question 1 ] ----------

    # Modélisation du programme linéaire
    modeliser_lp(probleme, "Modèle_Projet_IAGI04.lp")

    # Affichage de titre
    print(f"\n{f' [ Modèle maître: (Voir le fichier .lp créé) ] ':-^60}\n")

    # Résolution de problème
    stats = probleme.solve(COIN_CMD(msg=False))

    # Solution optimale
    z_optimal = int(value(probleme.objective))

    # Valeurs optimales des variables de décision (motifs m_j)
    motifs_resolus = {motif: int(var.varValue) for motif, var in m.items()}

    # Demandes satisfaites
    refs_resolus = {
        ref: int(-probleme.get_constraint_by_name(ref).slack) for ref in refs["Réf."]
    }

    # Affichage des résultats
    print(heading("Résolution de programme linéaire"))

    # Affichage de solution optimale
    print(heading("Solution optimale"))
    print(f"z* = {z_optimal}\n")

    # Affichage des valeurs optimales des variables de décision (motifs)
    print(heading("Valeurs optimales des variables de décision (m_j)"))
    for motif, resultat in motifs_resolus.items():
        print(f"{motif.replace("M", "m_")} = {resultat:>2}")
    print()

    # Affichage de demandes satisfaites
    print(heading("Demandes satisfaites"))
    for (ref, depasse), demande in zip(refs_resolus.items(), refs["Demande (pces)"]):
        print(f"{ref} : {demande + depasse:>3} >= {demande:>3}")
    print()

    # ---------- [ Question 2 ] ----------

    # Affichage de nombre de supports débités (Solution optimale)
    print(heading("Nombre total de supports débités"))
    print(f"nb_total_supports_debite = z* = {z_optimal}\n")

    # Affichage de nombre de supports utilisés selon chaque motif ({Mj : m_j})
    print(heading("Nombre de supports utilisés pour chaque motif"))
    for motif, resultat in motifs_resolus.items():
        print(f"{motif} = {resultat:>2} supports")
    print()

    # Dictionnaire des chutes par motif
    chutes_par_motif = {
        motif: int(chute) for motif, chute in zip(motifs["Motif"], motifs["Chute"])
    }

    # Calcul de chute totale
    chute_tot = chute_totale(motifs_resolus.values(), chutes_par_motif.values())

    # Affichage de chute totale
    print(heading("Chute totale"))
    print(f"chute_totale = {chute_tot}\n")

    # Dictionnaire des tailles par motif
    tailles_par_motif = {
        motif: int(taille)
        for motif, taille in zip(motifs["Motif"], motifs["Taille utilisée"])
    }

    # Calcul de taux d'utilisation de la matière
    taille_util = taille_utilise(motifs_resolus.values(), tailles_par_motif.values())
    taux_util = taux_utilisation(taille_util, chute_tot)

    # Affichage de taux d'utilisation de la matière
    print(heading("Taux d'utilisation"))
    print(f"taux_utilisation = {taux_util * 100:.2f}%\n")

    # ---------- [ Question 3 ]----------

    # Détermination des motifs les plus utilisés
    plus_utilise = sorted(
        motifs["Motif"], key=lambda motif: motifs_resolus[motif], reverse=True
    )[: len(motifs_resolus) // 3]

    # Affichage des motifs les plus utilisés
    print(heading("Le tiers des motifs les plus utilisés"))
    print(f"{", ".join(plus_utilise)}\n")

    # Détermination des références à demande dépassée
    ref_demande_depassee = [ref for ref, depasse in refs_resolus.items() if depasse]

    # Affichage des références à demande dépassée
    print(heading("Références à demande dépassée"))
    print(f"{", ".join(ref_demande_depassee)}\n")

    # ---------- [ Question 4 ] ----------

    # Affichage de titre
    print(heading("Scénario : demande de R05 doublée"))

    # Doublement de la demande du fragment R05
    refs_s5 = refs.copy()
    demande_initiale = refs_s5.at[4, "Demande (pces)"]
    refs_s5.at[4, "Demande (pces)"] *= 2
    print(f"{refs_s5.to_string()}\n")

    # Création de programme linéaire (cas R05 double)
    probleme_s5, m_s5 = creerPL(motifs, refs_s5)

    # Résolution de problème linéaire (cas R05 double)
    stats_s5 = probleme_s5.solve(COIN_CMD(msg=False))

    # Modélisation de problème linéaire (cas R05 double)
    modeliser_lp(probleme_s5, "Modèle_Scénario_R05_doublé.lp")

    # Dictionnaire des motifs résolus (cas R05 double)
    motifs_resolus_s5 = {motif: int(var.varValue) for motif, var in m_s5.items()}

    # Solution optimale (cas R05 double)
    z_s5 = int(value(probleme_s5.objective))

    # Affichage de comparaison entre demande initiale et double
    print(f"Demande de R05 : {demande_initiale} -> {2 * demande_initiale}")
    print(f"Nombre de supports débités : {z_s5} (avant : {z_optimal})\n")

    # Dictionnaire de changements des motifs résolus après doublement de R05
    changements = {
        motif: (motifs_resolus[motif], resultat)
        for motif, resultat in motifs_resolus_s5.items()
        if resultat != motifs_resolus[motif]
    }

    # S'il y a une différence entre les deux cas
    if changements:
        print("Supports par motif modifiés :")
        for motif, (avant, apres) in changements.items():
            print(f"    {motif} : {apres} (était {avant})")

    # S'il n'y a pas de changements des motifs résolus
    else:
        print("Rien n'a changé")


if __name__ == "__main__":
    main()
