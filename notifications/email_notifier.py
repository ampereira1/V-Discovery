from __future__ import annotations

import os
import smtplib
import ssl
from email.message import EmailMessage
from html import escape
from typing import Iterable

from dotenv import load_dotenv

from models.base_listing import BaseListing

load_dotenv(override=True)


class EmailNotifier:
    """Send V-Discovery new-listing notifications by SMTP."""

    def __init__(self) -> None:
        self.host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.port = int(os.getenv("SMTP_PORT", "587"))
        self.username = os.getenv("SMTP_USERNAME", os.getenv("EMAIL_REMETENTE", ""))
        self.password = os.getenv("SMTP_PASSWORD", os.getenv("EMAIL_SENHA", ""))
        self.sender = os.getenv("EMAIL_FROM", os.getenv("EMAIL_REMETENTE", self.username))
        self.recipient = os.getenv(
            "EMAIL_TO",
            os.getenv("EMAIL_DESTINATARIO", ""),
        )
        self.use_ssl = os.getenv("SMTP_SSL", "false").lower() == "true"
        self.starttls = os.getenv("SMTP_STARTTLS", "true").lower() == "true"

    def validate_configuration(self) -> None:
        missing = []
        if not self.host:
            missing.append("SMTP_HOST")
        if not self.username:
            missing.append("SMTP_USERNAME")
        if not self.password:
            missing.append("SMTP_PASSWORD")
        if not self.sender:
            missing.append("EMAIL_FROM")
        if not self.recipient:
            missing.append("EMAIL_TO")
        if missing:
            raise RuntimeError(
                "Configuração de email incompleta. Defina no .env: "
                + ", ".join(missing)
            )

    @staticmethod
    def _format_listing(listing: BaseListing) -> str:
        price = (
            f"{listing.price:,.0f} {listing.currency}"
            if listing.price is not None
            else "Preço não indicado"
        )
        location = listing.location or "Localização não indicada"
        return (
            f"{listing.title}\n"
            f"Preço: {price}\n"
            f"Localização: {location}\n"
            f"Fonte: {listing.source}\n"
            f"URL: {listing.url}\n"
        )

    @staticmethod
    def _html_listing(listing: BaseListing) -> str:
        price = (
            f"{listing.price:,.0f} {listing.currency}"
            if listing.price is not None
            else "Preço não indicado"
        )
        location = listing.location or "Localização não indicada"
        url = escape(str(listing.url), quote=True)
        return f"""
        <article style=\"margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #ddd;\">
          <h3>{escape(listing.title)}</h3>
          <p><strong>Preço:</strong> {escape(price)}</p>
          <p><strong>Localização:</strong> {escape(location)}</p>
          <p><strong>Fonte:</strong> {escape(listing.source)}</p>
          <p><a href=\"{url}\">Ver anúncio</a></p>
        </article>
        """

    def send_new_listings(self, listings: Iterable[BaseListing]) -> None:
        listings = list(listings)
        if not listings:
            return

        self.validate_configuration()

        subject = f"V-Discovery — {len(listings)} novo(s) anúncio(s)"
        text = (
            "V-Discovery\n\n"
            f"Foram encontrados {len(listings)} novo(s) anúncio(s).\n\n"
            + "\n".join(self._format_listing(listing) for listing in listings)
        )
        html = (
            "<html><body>"
            f"<h2>V-Discovery — {len(listings)} novo(s) anúncio(s)</h2>"
            + "".join(self._html_listing(listing) for listing in listings)
            + "</body></html>"
        )

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.sender
        message["To"] = self.recipient
        message.set_content(text)
        message.add_alternative(html, subtype="html")

        context = ssl.create_default_context()
        if self.use_ssl:
            with smtplib.SMTP_SSL(self.host, self.port, context=context, timeout=30) as server:
                server.login(self.username, self.password)
                server.send_message(message)
            return

        with smtplib.SMTP(self.host, self.port, timeout=30) as server:
            if self.starttls:
                server.starttls(context=context)
            server.login(self.username, self.password)
            server.send_message(message)
