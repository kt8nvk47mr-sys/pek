"""
Отправка HTML-дайджеста по SMTP.
"""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

log = logging.getLogger(__name__)


def send_email(
    html_body: str,
    recipients: list[str],
    subject: str,
    smtp_cfg: dict,
) -> bool:
    """
    Отправляет HTML-письмо через SMTP.
    Возвращает True при успехе.
    """
    if not recipients:
        log.warning("Нет получателей — письмо не отправлено")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = smtp_cfg["from_addr"]
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    host = smtp_cfg["host"]
    port = smtp_cfg.get("port", 587)
    user = smtp_cfg.get("user", "")
    password = smtp_cfg.get("password", "")
    use_tls = smtp_cfg.get("use_tls", True)

    try:
        with smtplib.SMTP(host, port, timeout=30) as server:
            if use_tls:
                server.starttls()
            if user and password:
                server.login(user, password)
            server.sendmail(smtp_cfg["from_addr"], recipients, msg.as_string())
        log.info("Письмо отправлено: %s", ", ".join(recipients))
        return True
    except Exception as e:
        log.error("Ошибка отправки: %s", e)
        return False
