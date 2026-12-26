from helpers import *


# ---------- [ Extraction et vérification des données ] ----------

# Lecture des tables Excel de fichier (DécoupeModelesGPU.xlsx)
tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

# Extraction des réferences et des motifs
refs = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]

# Dictionnaire de composition de chaque motif
motifs["Composition"] = motifs["Composition"].apply(parse_composition)

# Vérification de la cohérence des données
verifier_donnees(motifs, refs)


try:
    while True:
        clear_screen()
        liste_choix, choix = afficher_menu()

        if liste_choix[choix] == "Commencer":
            clear_screen()

            # --------------- [ Question 1 ] -----------------


        # Résolution de la relaxation linéaire
        z_optimal_lin, motifs_resolus_lin, refs_resolus_lin, prix_duaux = (
            rapport_resultatsPL(
                motifs, refs, LpContinuous, "Modèle_Relaxation_Linéaire.lp", True
            )
        )

        # Resolution de PL en nombres entiers
        z_optimal_entier, motifs_resolus_entier, refs_resolus_entier = rapport_resultatsPL(
            motifs, refs, LpInteger, "Modèle_Entier.lp", True
        )
        # --------------- [ Question 2 ] -----------------

        # Affichage de nombre de supports débités
        afficher_nbre_supports_debites(z_optimal_entier)

        # Affichage de nombre de supports utilisés selon chaque motif ({Mj : m_j})
        afficher_nbre_supports_util_par_motif(motifs_resolus_entier)

        # Affichage de chute totale
        chute_totale = afficher_chute_totale(motifs, motifs_resolus_entier)

        # Affichage de taux d'utilisation
        taille_util, taux_util = afficher_taux_utilisation(
            motifs, motifs_resolus_entier, chute_totale
        )
        # --------------- [ Question 3 ] -----------------

        # Affichage des motifs les plus utilisés
        afficher_motifs_plus_utilises(motifs, motifs_resolus_entier, len(motifs_resolus_entier) // 3)

        # Affichage des références à demande dépassé
        afficher_refs_demande_depass(refs_resolus_entier)

        # Affichage de Titre
        print(heading("Recherche de nouveau motif améliorant"))

        # Détermination d'un nouveau motif M37 qui va améliorer la solution
        z_optimal_nouv_motif, nouv_motif, taille_nouv_motif, cout_reduit = (
            chercher_nouveau_motif(refs, prix_duaux)
        )

        # Vérification de nouveau motif par le coût réduit
        nouv_motif_ameliorant = verifier_nouveau_motif(nouv_motif, cout_reduit)

        # Si le nouveau motif est améliorant
        if nouv_motif_ameliorant:
            # Création une copie de DataFrame motifs
            motifs_avec_nouv_motif = motifs.copy()

            # Ajout de motif améliorant aux motifs
            motifs_ameliorant = ajouter_motif(
                motifs_avec_nouv_motif, nouv_motif, taille_nouv_motif
            )

            # Resolution de PL en nombres entiers avec le motif améliorant
            (
                z_optimal_motif_ameliorant,
                motifs_resolus_motif_ameliorant,
                refs_resolus_motif_ameliorant,
            ) = rapport_resultatsPL(
                motifs_ameliorant, refs, LpInteger, "Modèle_Entier_Motif_Améliorant.lp", True
            )

            # Comparaison entre la solution optimale avant et après ajout de motif M37
            comparaison_solutions_optimales(z_optimal_entier, z_optimal_motif_ameliorant)
        # --------------- [ Question 4 ] -----------------

            # Résolution de PL dans le cas R05 double, puis affichage des résultats
            afficher_resultats_cas_R05_double(
                motifs, refs, z_optimal_entier, motifs_resolus_entier
            )

            continuer("Appuyez sur ENTRER pour revenir au menu...")

        elif liste_choix[choix] == "A propos":
            clear_screen()
            a_propos()
            continuer("Appuyez sur ENTRER pour revenir au menu...")

        elif liste_choix[choix] == "Quitter":
            clear_screen()
            print(heading("FIN PROGRAMME"))
            break
except KeyboardInterrupt:
    clear_screen()
    print(heading("FIN PROGRAMME"))
