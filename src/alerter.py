import smtplib
from email.message import EmailMessage
from logger import loger

class Alerter:
    def __init__(self, sender_email, sender_password, smtp_server="smtp.gmail.com", smtp_port=587):
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.database = None  # On l'assigne ensuite depuis l'interface

    def send_email_alert(self, subject, body, to_email):
        try:
            msg = EmailMessage()
            msg.set_content(body)
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = to_email

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            loger.info(f"Email envoyé à {to_email} : {subject}")
        except Exception as e:
            loger.error(f"Erreur d'envoi email : {e}")


class AlertManager:
    def __init__(self, alerter, default_email: str):
        """
        alerter : instance de Alerter
        default_email : email de l'utilisateur pour recevoir les notifications
        """
        self.alerter = alerter
        self.default_email = default_email

    def alert_info(self, message: str, source: str, to_email: str = None):
        """
        Envoie une alerte INFO par email et l'enregistre en base si configurée.
        """
        email = to_email or self.default_email
        loger.info(f"[{source}] {message}")

        # Envoi email
        if email:
            self.alerter.send_email_alert("INFO", message, email)

        # Stockage en base
        if hasattr(self.alerter, "database") and self.alerter.database:
            self.alerter.database.insert_alert("INFO", source, message, email)

    def alert_warning(self, message: str, source: str, to_email: str = None):
        """
        Envoie une alerte WARNING par email et l'enregistre en base si configurée.
        """
        email = to_email or self.default_email
        loger.warning(f"[{source}] {message}")

        if email:
            self.alerter.send_email_alert("WARNING", message, email)

        if hasattr(self.alerter, "database") and self.alerter.database:
            self.alerter.database.insert_alert("WARNING", source, message, email)

    def alert_error(self, message: str, source: str, to_email: str = None):
        """
        Envoie une alerte CRITICAL par email et l'enregistre en base si configurée.
        """
        email = to_email or self.default_email
        loger.error(f"[{source}] {message}")

        if email:
            self.alerter.send_email_alert("CRITICAL", message, email)

        if hasattr(self.alerter, "database") and self.alerter.database:
            self.alerter.database.insert_alert("CRITICAL", source, message, email)
    def alert_user(self, message: str, source: str, to_email: str = None):
        """
        Envoie une notification utilisateur (scan, info système).
        """
        email = to_email or self.default_email
        loger.info(f"[{source}] {message}")

        if email:
            self.alerter.send_email_alert(
                subject="SYSTEM",
                body=message,
                to_email=email
            )

        if hasattr(self.alerter, "database") and self.alerter.database:
            self.alerter.database.insert_alert("SYSTEM", source, message, email)
