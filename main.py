"""EpicLow v0.1 - Proof of Concept: Epic Games Store free games checker."""

from __future__ import annotations

from datetime import datetime, timezone
import sys
from typing import Any

import requests

EPIC_FREE_GAMES_URL = (
    "https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions"
)
DEFAULT_LOCALE = "it"
DEFAULT_COUNTRY = "IT"
REQUEST_TIMEOUT_SECONDS = 15


def parse_iso_datetime(value: str) -> datetime:
    """Parse an ISO-8601 UTC timestamp returned by Epic Games API."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def build_store_url(game: dict[str, Any], locale: str = DEFAULT_LOCALE) -> str:
    """Build the public Epic Games Store URL for a catalog element."""
    slug: str | None = None

    offer_mappings = game.get("offerMappings") or []
    for mapping in offer_mappings:
        if mapping.get("pageSlug"):
            slug = mapping["pageSlug"]
            break

    if not slug:
        catalog_mappings = (game.get("catalogNs") or {}).get("mappings") or []
        for mapping in catalog_mappings:
            if mapping.get("pageType") == "productHome" and mapping.get("pageSlug"):
                slug = mapping["pageSlug"]
                break
        if not slug and catalog_mappings and catalog_mappings[0].get("pageSlug"):
            slug = catalog_mappings[0]["pageSlug"]

    if not slug and game.get("productSlug"):
        slug = str(game["productSlug"]).removesuffix("/home")

    if not slug and game.get("urlSlug"):
        slug = str(game["urlSlug"])

    if not slug:
        return f"https://store.epicgames.com/{locale}/free-games"

    categories = game.get("categories") or []
    is_bundle = game.get("offerType") == "BUNDLE" or any(
        cat.get("path") == "bundles" for cat in categories
    )
    section = "bundles" if is_bundle else "p"
    return f"https://store.epicgames.com/{locale}/{section}/{slug}"


def extract_active_free_offer(
    game: dict[str, Any], now: datetime
) -> dict[str, datetime] | None:
    """Return active free promotion dates if the game is currently 100% off."""
    total_price = (game.get("price") or {}).get("totalPrice") or {}
    if total_price.get("discountPrice") != 0:
        return None

    promotions = game.get("promotions") or {}
    promo_groups = promotions.get("promotionalOffers") or []

    for group in promo_groups:
        for offer in group.get("promotionalOffers") or []:
            discount = offer.get("discountSetting") or {}
            if discount.get("discountPercentage") != 0:
                continue

            start_raw = offer.get("startDate")
            end_raw = offer.get("endDate")
            if not start_raw or not end_raw:
                continue

            start_dt = parse_iso_datetime(start_raw)
            end_dt = parse_iso_datetime(end_raw)
            if start_dt <= now < end_dt:
                return {"start_date": start_dt, "end_date": end_dt}

    return None


def get_epic_free_games(
    country: str = DEFAULT_COUNTRY, locale: str = DEFAULT_LOCALE
) -> list[dict[str, Any]]:
    """Query Epic Games Store backend and return currently free games."""
    params = {
        "locale": locale,
        "country": country,
        "allowCountries": country,
    }
    response = requests.get(
        EPIC_FREE_GAMES_URL,
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    payload = response.json()

    elements = (
        payload.get("data", {})
        .get("Catalog", {})
        .get("searchStore", {})
        .get("elements", [])
    )

    now = datetime.now(timezone.utc)
    free_games: list[dict[str, Any]] = []

    for game in elements:
        active_offer = extract_active_free_offer(game, now)
        if not active_offer:
            continue

        total_price = (game.get("price") or {}).get("totalPrice") or {}
        fmt_price = total_price.get("fmtPrice") or {}
        raw_original_price = total_price.get("originalPrice") or 0
        original_price = (
            fmt_price.get("originalPrice") if raw_original_price > 0 else None
        )
        free_games.append(
            {
                "title": game.get("title", "Titolo sconosciuto"),
                "original_price": original_price,
                "start_date": active_offer["start_date"],
                "end_date": active_offer["end_date"],
                "url": build_store_url(game, locale=locale),
            }
        )

    return free_games


def format_local_datetime(dt: datetime) -> str:
    """Format a UTC datetime in the system's local timezone."""
    return dt.astimezone().strftime("%d/%m/%Y %H:%M")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("Controllo giochi gratuiti su Epic Games Store...\n")

    try:
        free_games = get_epic_free_games()
    except requests.RequestException as exc:
        print(f"Errore durante la richiesta a Epic Games Store: {exc}", file=sys.stderr)
        return 1

    if not free_games:
        print("Nessun gioco gratuito attivo trovato al momento.")
        return 0

    count = len(free_games)
    header = (
        "Trovato 1 gioco gratuito attivo:"
        if count == 1
        else f"Trovati {count} giochi gratuiti attivi:"
    )
    print(f"{header}\n")

    for idx, game in enumerate(free_games, start=1):
        end_str = format_local_datetime(game["end_date"])
        print(f"{idx}. {game['title']}")
        if game["original_price"]:
            print(f"   Prezzo originale : {game['original_price']}")
        print(f"   Gratis fino al   : {end_str}")
        print(f"   Link             : {game['url']}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
