"""
EmailManager - Module d'envoi de notifications par email via SMTP.

Ce module fournit une classe simple pour envoyer des emails de notification
en utilisant SMTP (par défaut configuré pour Gmail), avec support d'un mode
"dry_run" pour tester sans réellement envoyer d'email.

Cours 1 - Microsoft Python Developer Professional Certificate
"""

import smtplib
import os
import logging
import re
from email.message import EmailMessage

# Configuration du logging (remplace les print pour un rendu plus professionnel)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Regex simple pour une validation basique du format d'un email
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class EmailManager:
    """Gère l'envoi d'emails de notification via un serveur SMTP."""

    def __init__(self, smtp_server=None, smtp_port=None):
        """
        Initialise le gestionnaire d'emails.

        Les identifiants et le serveur SMTP sont lus depuis les variables
        d'environnement pour éviter de coder en dur des informations sensibles.

        Args:
            smtp_server (str, optional): Adresse du serveur SMTP.
                Par défaut, la valeur de la variable d'environnement SMTP_SERVER
                ou 'smtp.gmail.com'.
            smtp_port (int, optional): Port du serveur SMTP.
                Par défaut, la valeur de la variable d'environnement SMTP_PORT
                ou 465.
        """
        self.user = os.getenv("EMAIL_USER")
        self.password = os.getenv("EMAIL_PASS")
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(smtp_port or os.getenv("SMTP_PORT", 465))

    @staticmethod
    def _is_valid_email(address):
        """Vérifie que l'adresse email a un format valide."""
        return bool(EMAIL_REGEX.match(address or ""))

    def send_notification(self, recipient, subject, body, dry_run=False):
        """
        Envoie un email de notification.

        Args:
            recipient (str): Adresse email du destinataire.
            subject (str): Sujet de l'email.
            body (str): Corps du message.
            dry_run (bool): Si True, simule l'envoi sans réellement l'exécuter.

        Returns:
            bool: True si l'opération a réussi, False sinon.
        """
        if not self._is_valid_email(recipient):
            logger.error("Adresse email invalide : %s", recipient)
            return False

        if dry_run:
            logger.info("--- dry_run : email à envoyer ---")
            logger.info("From: %s", self.user)
            logger.info("To: %s", recipient)
            logger.info("Subject: %s", subject)
            logger.info("Body: %s", body)
            logger.info("--- fin dry_run ---")
            return True

        if not self.user or not self.password:
            logger.error("Configuration email manquante (EMAIL_USER / EMAIL_PASS).")
            return False

        msg = EmailMessage()
        msg.set_content(body)
        msg["Subject"] = subject
        msg["From"] = self.user
        msg["To"] = recipient

        try:
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as smtp:
                smtp.login(self.user, self.password)
                smtp.send_message(msg)
            logger.info("Email envoyé avec succès à %s", recipient)
            return True

        except smtplib.SMTPAuthenticationError:
            logger.error("Échec de l'authentification SMTP. Vérifiez EMAIL_USER / EMAIL_PASS.")
            return False
        except smtplib.SMTPException as e:
            logger.error("Erreur SMTP lors de l'envoi : %s", e)
            return False
        except OSError as e:
            logger.error("Erreur réseau/connexion lors de l'envoi : %s", e)
            return False


if __name__ == "__main__":
    # Exemple d'utilisation en mode simulation (aucun email réel envoyé)
    manager = EmailManager()
    manager.send_notification(
        recipient="mon_email@example.com",
        subject="Test d'envoi d'email",
        body="Ceci est un test depuis mon script python.",
        dry_run=True,
    )
