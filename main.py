from __future__ import annotations

import argparse
import time
from datetime import datetime

from models.base_listing import BaseListing
from models.search_request import SearchRequest
from notifications.email_notifier import EmailNotifier
from persistence.listing_store import ListingStore


def print_discovery(discovery) -> None:
    print(f"Total connectors: {len(discovery.results)}")
    print(f"Total found: {discovery.total_results}")
    print()

    for sr in discovery.results:
        print("=" * 60)
        print(f"Connector : {sr.connector}")
        print(f"Encontrados : {len(sr.listings)}")
        print()

        for listing in sr.listings:
            print("-" * 60)
            print(listing.title)

            if listing.price is not None:
                print(f"{listing.price:.0f} €")

            print(listing.url)

    print()
    print("=" * 60)
    print()


def all_listings(discovery) -> list[BaseListing]:
    listings: list[BaseListing] = []
    for result in discovery.results:
        listings.extend(result.listings)
    return listings


def run_search(
    engine,
    query: str,
    store: ListingStore | None = None,
    notifier: EmailNotifier | None = None,
    seed_without_notification: bool = False,
) -> tuple[object, list[BaseListing]]:
    request = SearchRequest(query=query)
    discovery = engine.search(request)
    listings = all_listings(discovery)

    if store is None:
        return discovery, listings

    before = store.count()
    new_listings = store.register(listings)

    print(f"Encontrados: {len(listings)}")
    print(f"Novos: {len(new_listings)}")
    print(f"Já conhecidos: {len(listings) - len(new_listings)}")

    # The first watch cycle seeds the database. This prevents a new deployment
    # from immediately sending hundreds of historical listings.
    is_initial_seed = before == 0 and bool(listings)
    if is_initial_seed and seed_without_notification:
        # Seed the history without creating a first-run email.
        store.mark_notified(new_listings)
        print("Primeira execução: anúncios registados sem enviar email.")
        return discovery, new_listings

    if notifier is None:
        # Watch mode can also be used as a pure history collector. In that
        # case there is no notification to deliver later for these listings.
        store.mark_notified(new_listings)
        return discovery, new_listings

    pending = store.pending_notifications()
    if pending:
        notifier.send_new_listings(pending)
        store.mark_notified(pending)
        print(f"Email enviado: {len(pending)} novo(s) anúncio(s).")
    else:
        print("Nenhum anúncio novo. Email não enviado.")

    return discovery, new_listings


def run_watch(
    query: str,
    interval: int,
    duration: int | None,
    send_email: bool,
    database: str,
    notify_initial: bool,
) -> None:
    if interval <= 0:
        raise ValueError("--interval deve ser maior que zero.")
    if duration is not None and duration <= 0:
        raise ValueError("--duration deve ser maior que zero.")

    from core.discovery_engine import DiscoveryEngine

    engine = DiscoveryEngine()
    store = ListingStore(database)
    notifier = EmailNotifier() if send_email else None

    if notifier is not None:
        notifier.validate_configuration()

    print(f"Modo watch ativo — intervalo: {interval}s")
    if duration is not None:
        print(f"Duração máxima: {duration}s")
    print(f"Base de dados: {database}")
    print(f"Pesquisa: {query}")
    print()

    started = time.monotonic()
    cycle = 0

    while True:
        cycle += 1
        cycle_started = datetime.now()
        print("=" * 60)
        print(f"Ciclo {cycle} — {cycle_started:%Y-%m-%d %H:%M:%S}")
        print("A pesquisar...")
        print()

        try:
            discovery, _ = run_search(
                engine=engine,
                query=query,
                store=store,
                notifier=notifier,
                seed_without_notification=not notify_initial,
            )
            print_discovery(discovery)
        except Exception as exc:
            print(f"Erro no ciclo: {exc}")
            print()

        if duration is not None:
            elapsed = time.monotonic() - started
            if elapsed >= duration:
                print("Duração atingida. Watch terminado.")
                break

        print(f"A aguardar {interval}s até ao próximo ciclo...\n")
        time.sleep(interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="V-Discovery")
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Executa a pesquisa repetidamente.",
    )
    parser.add_argument(
        "--query",
        help="Pesquisa a executar no modo watch.",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=3600,
        help="Intervalo entre pesquisas, em segundos (default: 3600).",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Duração total do watch, em segundos. Sem limite se omitido.",
    )
    parser.add_argument(
        "--email",
        action="store_true",
        help="Envia email apenas quando são encontrados anúncios novos.",
    )
    parser.add_argument(
        "--notify-initial",
        action="store_true",
        help="No primeiro ciclo, envia também os anúncios encontrados pela primeira vez.",
    )
    parser.add_argument(
        "--database",
        default="data/v_discovery.db",
        help="Caminho da base SQLite do histórico.",
    )
    return parser.parse_args()


def interactive_main(engine) -> None:
    while True:
        query = input("Pesquisa (ENTER para sair): ").strip()

        if not query:
            break

        print()
        print("A pesquisar...")
        print()

        try:
            discovery = engine.search(SearchRequest(query=query))
        except Exception as exc:
            print(f"Erro: {exc}")
            print()
            continue

        print_discovery(discovery)


def main() -> None:
    print("=" * 60)
    print("V-Discovery")
    print("Virtual Discovery Engine")
    print("=" * 60)
    print()

    args = parse_args()

    if args.watch:
        query = args.query
        if not query:
            query = input("Pesquisa para monitorizar: ").strip()
        if not query:
            return

        run_watch(
            query=query,
            interval=args.interval,
            duration=args.duration,
            send_email=args.email,
            database=args.database,
            notify_initial=args.notify_initial,
        )
        return

    from core.discovery_engine import DiscoveryEngine

    interactive_main(DiscoveryEngine())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nV-Discovery terminado pelo utilizador.")
