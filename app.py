"""Client en ligne de commande pour explorer ses canaux Telegram.

Le script s'appuie sur un service intermédiaire (webhook) qui expose l'API
Telegram via de simples requetes HTTP. Il permet de :

  1. ouvrir une session authentifiee ;
  2. lister les canaux auxquels le compte est abonne ;
  3. afficher l'historique des messages d'un canal choisi ;
  4. rester a l'ecoute des nouveaux messages diffuses en continu.

Toutes les valeurs sensibles (identifiants d'API, numero de telephone, URL du
service) sont lues depuis l'environnement et ne doivent jamais etre ecrites en
dur dans le code. Voir le fichier .env.example pour la liste des variables.
"""

import json
import os
import sys

import requests

try:
    # Chargement optionnel d'un fichier .env s'il est present.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv est facultatif : les variables peuvent aussi etre
    # definies directement dans l'environnement du systeme.
    pass


def get_config():
    """Lit la configuration depuis les variables d'environnement.

    Termine le programme avec un message clair si une variable obligatoire
    est manquante, plutot que d'echouer plus loin de maniere obscure.
    """
    config = {
        "webhook_url": os.getenv("WEBHOOK_URL"),
        "api_id": os.getenv("TELEGRAM_API_ID"),
        "api_hash": os.getenv("TELEGRAM_API_HASH"),
        "phone_number": os.getenv("TELEGRAM_PHONE"),
    }

    manquantes = [cle for cle, valeur in config.items() if not valeur]
    if manquantes:
        noms = ", ".join(sorted(manquantes))
        sys.exit(
            "Configuration incomplete. Variables d'environnement manquantes : "
            f"{noms}.\nCopiez .env.example en .env et renseignez vos valeurs."
        )

    return config


def ouvrir_session(config):
    """Ouvre une session HTTP et demarre la session Telegram cote service."""
    session = requests.Session()
    session.post(
        config["webhook_url"],
        json={
            "action": "start",
            "api_id": config["api_id"],
            "api_hash": config["api_hash"],
            "phone_number": config["phone_number"],
        },
        timeout=30,
    ).raise_for_status()
    return session


def lister_canaux(session, webhook_url, limite=100):
    """Recupere la liste des dialogues et ne conserve que les canaux."""
    response = session.post(
        webhook_url,
        json={"action": "get_dialogs", "limit": limite},
        timeout=30,
    )
    response.raise_for_status()
    dialogues = response.json()
    return [dialogue for dialogue in dialogues if dialogue.get("is_channel")]


def choisir_canal(canaux):
    """Affiche les canaux et demande a l'utilisateur d'en selectionner un."""
    print("Voici la liste des canaux auxquels vous etes abonne :")
    for index, canal in enumerate(canaux, start=1):
        print(f'{index}. {canal["name"]}')

    reponse = input(
        "Entrez le numero du canal dont vous voulez voir les messages : "
    )

    try:
        index = int(reponse) - 1
    except ValueError:
        sys.exit("Entree invalide : veuillez saisir un nombre.")

    if index < 0 or index >= len(canaux):
        sys.exit("Numero invalide.")

    return canaux[index]


def afficher_messages(session, webhook_url, canal, limite=100):
    """Affiche l'historique recent des messages d'un canal."""
    response = session.post(
        webhook_url,
        json={"action": "get_messages", "chat_id": canal["id"], "limit": limite},
        timeout=30,
    )
    response.raise_for_status()
    messages = response.json()
    messages.reverse()

    print(f'\nVoici les messages du canal {canal["name"]} :')
    for message in messages:
        print(f'{message["date"]}: {message["text"]}')


def ecouter_nouveaux_messages(session, webhook_url, canal):
    """Reste connecte au service et affiche les messages diffuses en continu."""
    session.post(
        webhook_url,
        json={"action": "subscribe", "chat_id": canal["id"]},
        timeout=30,
    ).raise_for_status()

    print("\nEn attente de nouveaux messages... (Ctrl+C pour quitter)")

    # Le service renvoie un flux de lignes JSON, une par nouveau message.
    with session.get(webhook_url, stream=True, timeout=None) as flux:
        flux.raise_for_status()
        for ligne in flux.iter_lines():
            if not ligne:
                continue
            try:
                message = json.loads(ligne)
            except json.JSONDecodeError:
                continue
            print(f'{message.get("date")}: {message.get("text")}')


def main():
    config = get_config()

    try:
        session = ouvrir_session(config)
        canaux = lister_canaux(session, config["webhook_url"])

        if not canaux:
            sys.exit("Aucun canal trouve pour ce compte.")

        canal = choisir_canal(canaux)
        afficher_messages(session, config["webhook_url"], canal)
        ecouter_nouveaux_messages(session, config["webhook_url"], canal)
    except requests.RequestException as erreur:
        sys.exit(f"Erreur de communication avec le service : {erreur}")
    except KeyboardInterrupt:
        print("\nArret demande par l'utilisateur.")


if __name__ == "__main__":
    main()
