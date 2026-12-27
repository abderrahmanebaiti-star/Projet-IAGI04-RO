from helpers import *
from questions.question1 import q1
from questions.question2 import q2
from questions.question3 import q3
from questions.question4 import q4

# ---------- [ Extraction et vérification des données ] ----------

# Lecture des tables Excel de fichier (DécoupeModelesGPU.xlsx)
tables = pd.read_excel("DécoupeModelesGPU.xlsx", sheet_name=None)

# Extraction des réferences et des motifs
refs = tables["TaillesDemandesRéférences"]
motifs = tables["CompostionsMotifs"]

# Dictionnaire de composition de chaque motif
motifs["Composition"] = motifs["Composition"].apply(parse_composition)


try:
    # Vérification de la cohérence des données
    verifier_donnees(motifs, refs)

    while True:
        clear_screen()
        liste_choix, choix = afficher_menu()

        # Si l'utilisateur choisit "1) Commencer"
        if liste_choix[choix] == "Commencer":
            clear_screen()

            # --------------- [ Question 1 ] -----------------

            passer_question_suiv, resultats_q1 = q1(motifs, refs)

            if not passer_question_suiv:
                continue

            (
                z_optimal_lin,
                motifs_resolus_lin,
                refs_resolus_lin,
                prix_duaux,
                z_optimal_entier,
                motifs_resolus_entier,
                refs_resolus_entier,
            ) = resultats_q1

            # --------------- [ Question 2 ] -----------------

            passer_question_suiv, resultats_q2 = q2(
                motifs, z_optimal_entier, motifs_resolus_entier
            )

            if not passer_question_suiv:
                continue

            chute_totale_result, taille_util, taux_util = resultats_q2

            # --------------- [ Question 3 ] -----------------

            passer_question_suiv, resultats_q3 = q3(
                motifs,
                refs,
                z_optimal_entier,
                motifs_resolus_entier,
                refs_resolus_entier,
                prix_duaux,
            )

            if not passer_question_suiv:
                continue

            # --------------- [ Question 4 ] -----------------

            q4(motifs, refs, z_optimal_entier, motifs_resolus_entier)

            continuer("Appuyez sur ENTRER pour revenir au menu...")

        # Si l'utilisateur choisit "2) A propos"
        elif liste_choix[choix] == "A propos":
            clear_screen()
            a_propos()
            continuer("Appuyez sur ENTRER pour revenir au menu...")

        # Si l'utilisateur choisit "0) Quitter"
        elif liste_choix[choix] == "Quitter":
            clear_screen()
            print(heading("FIN PROGRAMME"))
            break

# Si l'utilisateur entre CTRL+C
except KeyboardInterrupt:
    clear_screen()
    print(heading("FIN PROGRAMME"))

# Si les données sont invalides
except AssertionError as e:
    clear_screen()
    print(f"{e}\n")
    print(heading("FIN PROGRAMME"))
