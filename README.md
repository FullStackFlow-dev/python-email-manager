# Email Manager

Petit module Python pour l'envoi de notifications par email via SMTP.
Projet réalisé dans le cadre du **Cours 1 - Microsoft Python Developer Professional Certificate**.

## Fonctionnalités

- Envoi d'emails via SMTP (SSL), configuré par défaut pour Gmail
- Mode `dry_run` : simule l'envoi sans rien envoyer réellement (utile pour tester)
- Validation basique du format de l'adresse destinataire
- Configuration via variables d'environnement (aucun identifiant en dur dans le code)
- Gestion d'erreurs précise (authentification, SMTP, réseau)
- Logging structuré (via le module `logging`)

## Installation

```bash
git clone <url-du-repo>
cd email-manager
python3 -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sous Windows
pip install -r requirements.txt
```

## Configuration

Copier le fichier `.env.example` en `.env` et renseigner tes identifiants :

```bash
cp .env.example .env
```

```
EMAIL_USER=ton_email@gmail.com
EMAIL_PASS=ton_mot_de_passe_application
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
```

> ⚠️ Pour Gmail, utilise un **mot de passe d'application** (App Password), pas ton mot de passe principal.

Charge ensuite les variables avant de lancer le script (ex: avec `python-dotenv`, ou en les exportant manuellement dans ton terminal).

## Utilisation

```python
from emailmanager import EmailManager

manager = EmailManager()

# Mode simulation (aucun email envoyé, juste affiché dans les logs)
manager.send_notification(
    recipient="destinataire@example.com",
    subject="Test",
    body="Ceci est un test.",
    dry_run=True
)

# Envoi réel
manager.send_notification(
    recipient="destinataire@example.com",
    subject="Notification",
    body="Voici le contenu du message."
)
```

Ou directement en ligne de commande :

```bash
python emailmanager.py
```

## Tests

```bash
pip install pytest
pytest tests/
```

## Structure du projet

```
email-manager/
├── emailmanager.py       # Module principal
├── tests/
│   └── test_emailmanager.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Auteur

Merphy Mademba - FullStacFlow-dev alias(merph-dev)
