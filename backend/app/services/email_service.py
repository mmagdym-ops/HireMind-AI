import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    def send_email(self, to_email: str, subject: str, body: str) -> None:
        if settings.is_testing:
            logger.info("Test email to %s: %s", to_email, subject)
            return

        if settings.is_development and settings.smtp_host == "localhost":
            logger.info(
                "Dev email to %s | Subject: %s | Body: %s",
                to_email,
                subject,
                body,
            )
            return

        message = EmailMessage()
        message["From"] = settings.smtp_from_email
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_user and settings.smtp_password:
                server.starttls()
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(message)

        logger.info("Email sent to %s", to_email)

    def send_verification_email(self, to_email: str, token: str) -> None:
        link = f"{settings.frontend_url}/verify-email?token={token}"
        self.send_email(
            to_email,
            "Verify your email",
            f"Click the link to verify your email: {link}",
        )

    def send_password_reset_email(self, to_email: str, token: str) -> None:
        link = f"{settings.frontend_url}/reset-password?token={token}"
        self.send_email(
            to_email,
            "Reset your password",
            f"Click the link to reset your password: {link}",
        )
