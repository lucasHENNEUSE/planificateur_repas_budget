"""
monitoring.py : la surveillance de l'application.
Ce fichier écrit ce qui se passe dans un journal, et enregistre
les réussites et les échecs de Gemini dans MLflow.
"""
import hashlib
import logging
import os
import mlflow

# ---------- Le journal ----------

# Le journal est écrit dans logs/api_eco_frigo.log
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/api_eco_frigo.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


def enregistrer_alerte_securite(email, motif):
    """Écrit un événement dans le journal, sans jamais montrer l'e-mail."""
    # L'e-mail est remplacé par un code de 8 caractères, toujours le même pour une personne
    utilisateur = hashlib.sha256(email.encode()).hexdigest()[:8]
    message = f"ALERTE SÉCURITÉ | Utilisateur : {utilisateur} | Motif : {motif}"
    logging.warning(message)
    print(message)


# ---------- Le suivi de Gemini avec MLflow ----------

# Les mesures sont gardées dans le fichier mlflow.db
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Eco-Frigo-RAG")

# Le nombre d'échecs qui se suivent
echecs_de_suite = 0


def monitorer_ia_mlflow(store_name, budget, temps_execution, succes, personnes, modele, erreur="", essais=0):
    """Enregistre une génération de menu : ce qui a été demandé, le temps et le résultat."""
    global echecs_de_suite

    # Une réussite remet le compteur à zéro, un échec ajoute 1
    echecs_de_suite = 0 if succes else echecs_de_suite + 1

    # Après 3 échecs de suite, on écrit une alerte dans le journal
    if echecs_de_suite >= 3:
        logging.warning(f"ALERTE IA | {echecs_de_suite} échecs de génération de suite")

    # Chaque génération est une ligne dans MLflow, avec un titre facile à lire
    with mlflow.start_run(run_name=f"{store_name} - {budget} € - {personnes} pers."):
        # Ce qui a été demandé
        mlflow.log_param("magasin", store_name)
        mlflow.log_param("budget", budget)
        mlflow.log_param("personnes", personnes)
        mlflow.log_param("modele", modele)

        # Ce qui a été mesuré (statut : 1 = réussite, 0 = échec)
        mlflow.log_metric("temps_reponse_secondes", temps_execution)
        mlflow.log_metric("statut_reussite", 1 if succes else 0)
        if succes:
            mlflow.log_metric("nombre_essais", essais)
        else:
            # La raison de l'échec
            mlflow.set_tag("erreur", erreur)
