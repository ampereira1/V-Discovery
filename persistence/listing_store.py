from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable

from models.base_listing import BaseListing


class ListingStore:
    """
    Persistent registry of listings already seen by V-Discovery.

    Identity is based on (source, external_id), which is stable across
    repeated searches and independent of a listing's current price/title.
    """

    def __init__(self, path: str | Path = "data/v_discovery.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS listings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    external_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    price REAL,
                    currency TEXT NOT NULL DEFAULT 'EUR',
                    location TEXT,
                    description TEXT,
                    image_url TEXT,
                    created_at TEXT,
                    scraped_at TEXT NOT NULL,
                    first_seen_at TEXT NOT NULL,
                    last_seen_at TEXT NOT NULL,
                    notified_at TEXT,
                    UNIQUE(source, external_id)
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_listings_notified_at "
                "ON listings(notified_at)"
            )

    @staticmethod
    def _iso(value: datetime | None) -> str | None:
        return value.isoformat() if value else None

    @staticmethod
    def _from_row(row: sqlite3.Row) -> BaseListing:
        def parse_datetime(value: str | None) -> datetime | None:
            return datetime.fromisoformat(value) if value else None

        return BaseListing(
            source=row["source"],
            external_id=row["external_id"],
            title=row["title"],
            url=row["url"],
            price=row["price"],
            currency=row["currency"],
            location=row["location"],
            description=row["description"],
            image_url=row["image_url"],
            created_at=parse_datetime(row["created_at"]),
            scraped_at=parse_datetime(row["scraped_at"]) or datetime.now(),
        )

    def register(self, listings: Iterable[BaseListing]) -> list[BaseListing]:
        """
        Register listings and return only those that were not previously seen.

        Existing listings have their current data and last_seen_at refreshed,
        but are never returned as new.
        """
        listings = list(listings)
        if not listings:
            return []

        now = datetime.now().isoformat()
        new_listings: list[BaseListing] = []

        with self._connect() as connection:
            for listing in listings:
                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO listings (
                        source, external_id, title, url, price, currency,
                        location, description, image_url, created_at,
                        scraped_at, first_seen_at, last_seen_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        listing.source,
                        listing.external_id,
                        listing.title,
                        str(listing.url),
                        listing.price,
                        listing.currency,
                        listing.location,
                        listing.description,
                        str(listing.image_url) if listing.image_url else None,
                        self._iso(listing.created_at),
                        self._iso(listing.scraped_at) or now,
                        now,
                        now,
                    ),
                )

                if cursor.rowcount == 1:
                    new_listings.append(listing)
                    continue

                connection.execute(
                    """
                    UPDATE listings
                    SET title = ?, url = ?, price = ?, currency = ?,
                        location = ?, description = ?, image_url = ?,
                        created_at = ?, scraped_at = ?, last_seen_at = ?
                    WHERE source = ? AND external_id = ?
                    """,
                    (
                        listing.title,
                        str(listing.url),
                        listing.price,
                        listing.currency,
                        listing.location,
                        listing.description,
                        str(listing.image_url) if listing.image_url else None,
                        self._iso(listing.created_at),
                        self._iso(listing.scraped_at) or now,
                        now,
                        listing.source,
                        listing.external_id,
                    ),
                )

        return new_listings

    def pending_notifications(self) -> list[BaseListing]:
        """Return listings inserted but not yet acknowledged as handled."""
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT source, external_id, title, url, price, currency,
                       location, description, image_url, created_at, scraped_at
                FROM listings
                WHERE notified_at IS NULL
                ORDER BY first_seen_at ASC
                """
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def mark_notified(self, listings: Iterable[BaseListing]) -> None:
        now = datetime.now().isoformat()
        with self._connect() as connection:
            for listing in listings:
                connection.execute(
                    """
                    UPDATE listings
                    SET notified_at = ?
                    WHERE source = ? AND external_id = ?
                    """,
                    (now, listing.source, listing.external_id),
                )

    def count(self) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM listings"
            ).fetchone()
            return int(row["count"])
