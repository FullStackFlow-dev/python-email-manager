"""
Tests unitaires pour EmailManager.

Le serveur SMTP est mocké (unittest.mock) afin de ne jamais envoyer
de vrais emails pendant les tests.
"""

import os
import sys
from unittest.mock import patch, MagicMock

import pytest

# Permet d'importer emailmanager.py depuis la racine du projet
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from emailmanager import EmailManager  # noqa: E402


@pytest.fixture
def manager():
    """Retourne une instance d'EmailManager avec des identifiants factices."""
    os.environ["EMAIL_USER"] = "test@example.com"
    os.environ["EMAIL_PASS"] = "fake_password"
    return EmailManager()


class TestDryRun:
    """Tests du mode simulation (dry_run)."""

    def test_dry_run_returns_true(self, manager):
        result = manager.send_notification(
            recipient="destinataire@example.com",
            subject="Sujet test",
            body="Corps du message",
            dry_run=True,
        )
        assert result is True

    def test_dry_run_does_not_call_smtp(self, manager):
        with patch("smtplib.SMTP_SSL") as mock_smtp:
            manager.send_notification(
                recipient="destinataire@example.com",
                subject="Sujet",
                body="Corps",
                dry_run=True,
            )
            mock_smtp.assert_not_called()


class TestValidationEmail:
    """Tests de la validation du format de l'adresse email."""

    @pytest.mark.parametrize(
        "adresse_invalide",
        ["", "pas-un-email", "manque-arobase.com", "espace @exemple.com"],
    )
    def test_email_invalide_rejete(self, manager, adresse_invalide):
        result = manager.send_notification(
            recipient=adresse_invalide,
            subject="Sujet",
            body="Corps",
            dry_run=True,
        )
        assert result is False

    def test_email_valide_accepte(self, manager):
        result = manager.send_notification(
            recipient="valide@example.com",
            subject="Sujet",
            body="Corps",
            dry_run=True,
        )
        assert result is True


class TestEnvoiReel:
    """Tests de l'envoi réel, avec SMTP mocké."""

    def test_envoi_reussi(self, manager):
        with patch("smtplib.SMTP_SSL") as mock_smtp:
            instance = mock_smtp.return_value.__enter__.return_value
            result = manager.send_notification(
                recipient="destinataire@example.com",
                subject="Sujet",
                body="Corps",
                dry_run=False,
            )
            assert result is True
            instance.login.assert_called_once_with("test@example.com", "fake_password")
            instance.send_message.assert_called_once()

    def test_identifiants_manquants(self, monkeypatch):
        monkeypatch.delenv("EMAIL_USER", raising=False)
        monkeypatch.delenv("EMAIL_PASS", raising=False)
        manager_sans_credentials = EmailManager()

        result = manager_sans_credentials.send_notification(
            recipient="destinataire@example.com",
            subject="Sujet",
            body="Corps",
            dry_run=False,
        )
        assert result is False

    def test_erreur_authentification(self, manager):
        import smtplib

        with patch("smtplib.SMTP_SSL") as mock_smtp:
            instance = mock_smtp.return_value.__enter__.return_value
            instance.login.side_effect = smtplib.SMTPAuthenticationError(535, b"Auth failed")

            result = manager.send_notification(
                recipient="destinataire@example.com",
                subject="Sujet",
                body="Corps",
                dry_run=False,
            )
            assert result is False

    def test_erreur_connexion(self, manager):
        with patch("smtplib.SMTP_SSL", side_effect=OSError("Connexion impossible")):
            result = manager.send_notification(
                recipient="destinataire@example.com",
                subject="Sujet",
                body="Corps",
                dry_run=False,
            )
            assert result is False
