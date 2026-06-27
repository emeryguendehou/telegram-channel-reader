# Telegram Channel Reader

Client en ligne de commande pour lister ses canaux Telegram et lire leurs messages, y compris en temps reel, via un service intermediaire HTTP.

## Fonctionnalites

- Ouverture d'une session Telegram authentifiee a travers un service intermediaire (webhook).
- Listage des canaux auxquels le compte est abonne.
- Affichage de l'historique recent des messages d'un canal selectionne.
- Ecoute en continu des nouveaux messages diffuses sur ce canal.
- Configuration entierement externalisee (aucun secret dans le code) et gestion d'erreurs claire.

## Fonctionnement

Le script ne dialogue pas directement avec l'infrastructure Telegram : il envoie des actions a un service intermediaire (webhook) qui se charge des appels reels a l'API Telegram et renvoie les resultats au format JSON.

Le deroulement est le suivant :

1. `start` : ouverture d'une session a partir des identifiants d'API et du numero de telephone.
2. `get_dialogs` : recuperation de la liste des dialogues, filtree pour ne garder que les canaux.
3. `get_messages` : recuperation de l'historique du canal choisi par l'utilisateur.
4. `subscribe` puis lecture d'un flux HTTP : affichage des nouveaux messages au fil de l'eau.

## Perimetre

Ce depot contient uniquement le **client** (`app.py`). Le service intermediaire qui implemente reellement les appels a l'API Telegram (actions `start`, `get_dialogs`, `get_messages`, `subscribe`) n'est pas inclus : il constitue une dependance externe a fournir separement et a renseigner via la variable `WEBHOOK_URL`. Le contrat d'echange attendu est decrit dans la section Fonctionnement.

## Installation

Prerequis : Python 3.8 ou superieur.

```bash
git clone <url-du-depot>
cd telegram-channel-reader

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Configuration

La configuration se fait par variables d'environnement. Copiez le modele fourni puis renseignez vos valeurs :

```bash
cp .env.example .env
```

| Variable            | Description                                                        |
| ------------------- | ------------------------------------------------------------------ |
| `WEBHOOK_URL`       | URL du service intermediaire exposant l'API Telegram.              |
| `TELEGRAM_API_ID`   | Identifiant d'application Telegram (obtenu sur my.telegram.org).   |
| `TELEGRAM_API_HASH` | Cle d'application Telegram associee a l'`api_id`.                  |
| `TELEGRAM_PHONE`    | Numero de telephone du compte, au format international.            |

Le fichier `.env` est ignore par Git et ne doit jamais etre publie.

## Utilisation

```bash
python app.py
```

Le programme affiche la liste de vos canaux, vous invite a en choisir un, montre ses derniers messages, puis reste a l'ecoute des nouveaux. Utilisez `Ctrl+C` pour quitter.

Exemple de session (donnees fictives) :

```
Voici la liste des canaux auxquels vous etes abonne :
1. Actualites Tech
2. Veille Cyber
3. Annonces Communaute
Entrez le numero du canal dont vous voulez voir les messages : 2

Voici les messages du canal Veille Cyber :
2026-01-10 09:12: Nouvelle faille corrigee dans la version 4.2.
2026-01-10 10:45: Rappel : rotation des cles recommandee ce mois-ci.

En attente de nouveaux messages... (Ctrl+C pour quitter)
```

## Stack technique

- Python 3
- [requests](https://pypi.org/project/requests/) pour les echanges HTTP
- [python-dotenv](https://pypi.org/project/python-dotenv/) pour le chargement de la configuration locale

## Licence

Distribue sous licence MIT. Voir le fichier [LICENSE](LICENSE).
