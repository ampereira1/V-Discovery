from pathlib import Path

from models.vehicle_listing import VehicleListing
from persistence.listing_store import ListingStore


def listing(external_id: str) -> VehicleListing:
    return VehicleListing(
        source="OLX",
        external_id=external_id,
        title=f"Vehicle {external_id}",
        url=f"https://example.com/{external_id}",
        price=10000,
    )


def test_register_returns_only_first_seen(tmp_path: Path) -> None:
    store = ListingStore(tmp_path / "history.db")

    assert [x.external_id for x in store.register([listing("A"), listing("B")])] == ["A", "B"]
    assert store.register([listing("A"), listing("B")]) == []
    assert [x.external_id for x in store.register([listing("A"), listing("C")])] == ["C"]


def test_pending_notifications_are_retryable(tmp_path: Path) -> None:
    store = ListingStore(tmp_path / "history.db")
    a = listing("A")
    b = listing("B")

    store.register([a, b])
    assert [x.external_id for x in store.pending_notifications()] == ["A", "B"]

    store.mark_notified([a])
    assert [x.external_id for x in store.pending_notifications()] == ["B"]

    # A failed email for B leaves it pending so the next cycle can retry it.
    assert [x.external_id for x in store.pending_notifications()] == ["B"]
