#!/usr/bin/env python3
"""Busca perfumes en tiendas, supermercados e hipermercados."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from typing import Callable
from urllib.parse import quote_plus, urljoin

import requests

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except Exception:  # pragma: no cover
    BeautifulSoup = None
    HAS_BS4 = False

try:
    from rich.console import Console
    from rich.table import Table

    console = Console()
    HAS_RICH = True
except Exception:  # pragma: no cover
    console = None
    HAS_RICH = False


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT, "Accept-Language": "es-ES,es;q=0.9,en;q=0.8"}
TIMEOUT = 15


@dataclass
class Product:
    store: str
    category: str
    name: str
    price: str
    url: str
    query: str


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def price_text(text: str) -> str:
    text = clean(text)
    m = re.search(r"(\d+[.,]\d{2}\s*€|\€\s*\d+[.,]\d{2}|\d+[.,]\d{2})", text)
    return m.group(1) if m else text


def fetch(url: str) -> str | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        log(f"[warn] No se pudo obtener {url}: {e}")
        return None


def log(msg: str) -> None:
    if HAS_RICH:
        console.print(msg)
    else:
        print(msg)


def parse_generic(store: str, category: str, query: str, html: str, base: str, selectors: dict) -> list[Product]:
    if not HAS_BS4:
        return parse_generic_regex(store, category, query, html, base)
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for node in soup.select(selectors["item"])[: selectors.get("limit", 12)]:
        name_node = node.select_one(selectors["name"]) if selectors.get("name") else node
        price_node = node.select_one(selectors["price"]) if selectors.get("price") else None
        link_node = node.select_one(selectors["link"]) if selectors.get("link") else node.find("a")
        name = clean(name_node.get_text(" ", strip=True) if name_node else "")
        price = price_text(price_node.get_text(" ", strip=True) if price_node else "")
        href = ""
        if link_node and link_node.get("href"):
            href = urljoin(base, link_node["href"])
        if not name or len(name) < 3:
            continue
        if query.lower() not in name.lower() and "perf" not in name.lower():
            pass
        items.append(Product(store=store, category=category, name=name, price=price, url=href, query=query))
    return dedupe(items)


def parse_generic_regex(store: str, category: str, query: str, html: str, base: str) -> list[Product]:
    chunks = re.split(r"(?=<article|<li|<div[^>]+class=\"[^\"]*product[^\"]*\"|<div[^>]+data-component-type=\"s-search-result\")", html, flags=re.I)
    items = []
    for chunk in chunks[:60]:
        if len(chunk) < 40:
            continue
        name = clean(re.sub("<.*?>", " ", _first_match(chunk, [
            r"<h2[^>]*>\s*<span[^>]*>(.*?)</span>",
            r"<h2[^>]*>(.*?)</h2>",
            r"<h3[^>]*>(.*?)</h3>",
            r"<h4[^>]*>(.*?)</h4>",
            r"class=\"[^\"]*(?:title|name|description)[^\"]*\"[^>]*>(.*?)<",
        ])))
        price = clean(re.sub("<.*?>", " ", _first_match(chunk, [
            r"class=\"a-offscreen\"[^>]*>([^<]*€[^<]*)<",
            r"(\d+[.,]\d{2}\s*€)",
            r"(€\s*\d+[.,]\d{2})",
        ])))
        href = _first_attr(chunk, "href")
        url = urljoin(base, href) if href else ""
        if len(name) < 3:
            continue
        if "perf" not in name.lower() and query.lower() not in name.lower():
            continue
        items.append(Product(store, category, name, price, url, query))
        if len(items) >= 12:
            break
    return dedupe(items)


def _first_match(text: str, patterns: list[str]) -> str:
    for p in patterns:
        m = re.search(p, text, re.I | re.S)
        if m:
            return m.group(1)
    return ""


def _first_attr(text: str, attr: str) -> str:
    m = re.search(rf"{re.escape(attr)}\s*=\s*\"([^\"]+)\"", text, re.I)
    return m.group(1) if m else ""


def dedupe(items: list[Product]) -> list[Product]:
    seen = set()
    out = []
    for it in items:
        key = (it.store.lower(), it.name.lower(), it.url.lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def search_carrefour(query: str) -> list[Product]:
    url = f"https://www.carrefour.es/?q={quote_plus(query + ' perfume')}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("Carrefour", "hipermercado", query, html, "https://www.carrefour.es", {
        "item": "article, .product-card, .ebx-result",
        "name": "h2, h3, .ebx-result-title, .product-card__title",
        "price": ".ebx-result-price, .product-card__price, [class*=price]",
        "link": "a",
    })


def search_elcorteingles(query: str) -> list[Product]:
    url = f"https://www.elcorteingles.es/search/?s={quote_plus(query + ' perfume')}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("El Corte Inglés", "tienda", query, html, "https://www.elcorteingles.es", {
        "item": "[data-test='product-list-item'], li.product, article",
        "name": "h3, h2, [data-test='product-name'], .product_preview-title",
        "price": "[data-test='product-price'], .product_preview-price, [class*=price]",
        "link": "a",
    })


def search_douglas(query: str) -> list[Product]:
    url = f"https://www.douglas.es/es/search?q={quote_plus(query)}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("Douglas", "perfumería", query, html, "https://www.douglas.es", {
        "item": ".product-tile, .product-grid-column, article",
        "name": ".name, .product-tile__name, h2, h3",
        "price": ".price, .product-tile__price, [class*=price]",
        "link": "a",
    })


def search_druni(query: str) -> list[Product]:
    url = f"https://www.druni.es/search?q={quote_plus(query)}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("Druni", "perfumería", query, html, "https://www.druni.es", {
        "item": ".product-item, .product, article",
        "name": ".product-item-link, .product-name, h2, h3",
        "price": ".price, [data-price-type], [class*=price]",
        "link": "a",
    })


def search_primor(query: str) -> list[Product]:
    url = f"https://www.primor.eu/es_es/search?search_query={quote_plus(query)}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("Primor", "perfumería", query, html, "https://www.primor.eu", {
        "item": ".product-miniature, .product, article",
        "name": ".product-title, .product-name, h2, h3",
        "price": ".price, .product-price, [class*=price]",
        "link": "a",
    })


def search_mercadona(query: str) -> list[Product]:
    # Mercadona's web is dynamic; this adapter provides a search URL and best-effort parsing.
    url = f"https://tienda.mercadona.es/search-results?query={quote_plus(query)}"
    html = fetch(url)
    if not html:
        return [Product("Mercadona", "supermercado", f"Búsqueda manual: {query}", "", url, query)]
    items = parse_generic("Mercadona", "supermercado", query, html, "https://tienda.mercadona.es", {
        "item": ".product-cell, article, li",
        "name": ".product-cell__description-name, h4, h3",
        "price": ".product-price__unit-price, [class*=price]",
        "link": "a",
    })
    return items or [Product("Mercadona", "supermercado", f"Búsqueda manual: {query}", "", url, query)]


def search_amazon(query: str) -> list[Product]:
    url = f"https://www.amazon.es/s?k={quote_plus(query + ' perfume')}"
    html = fetch(url)
    if not html:
        return []
    return parse_generic("Amazon.es", "tienda online", query, html, "https://www.amazon.es", {
        "item": "div[data-component-type='s-search-result']",
        "name": "h2 span",
        "price": ".a-price .a-offscreen",
        "link": "h2 a",
    })


STORES: dict[str, Callable[[str], list[Product]]] = {
    "carrefour": search_carrefour,
    "elcorteingles": search_elcorteingles,
    "douglas": search_douglas,
    "druni": search_druni,
    "primor": search_primor,
    "mercadona": search_mercadona,
    "amazon": search_amazon,
}


def run_search(query: str, stores: list[str], delay: float) -> list[Product]:
    results: list[Product] = []
    for i, store in enumerate(stores):
        fn = STORES[store]
        log(f"Buscando en {store}...")
        try:
            results.extend(fn(query))
        except Exception as e:
            log(f"[warn] Error en {store}: {e}")
        if i < len(stores) - 1 and delay > 0:
            time.sleep(delay)
    return dedupe(results)


def print_table(items: list[Product]) -> None:
    if HAS_RICH:
        table = Table(title=f"Resultados ({len(items)})")
        table.add_column("Tienda")
        table.add_column("Categoría")
        table.add_column("Producto")
        table.add_column("Precio")
        table.add_column("URL")
        for it in items:
            table.add_row(it.store, it.category, it.name[:80], it.price, it.url[:80])
        console.print(table)
        return
    for it in items:
        print(f"- [{it.store}] {it.name} | {it.price} | {it.url}")


def save_json(items: list[Product], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([asdict(i) for i in items], f, ensure_ascii=False, indent=2)


def save_csv(items: list[Product], path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["store", "category", "name", "price", "url", "query"])
        w.writeheader()
        for it in items:
            w.writerow(asdict(it))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Busca perfumes en tiendas, supermercados e hipermercados")
    p.add_argument("query", nargs="?", help="Perfume o marca a buscar")
    p.add_argument("--stores", default=",".join(STORES.keys()), help="Tiendas separadas por coma")
    p.add_argument("--list-stores", action="store_true", help="Lista tiendas disponibles")
    p.add_argument("--json", dest="json_out", help="Guardar resultados en JSON")
    p.add_argument("--csv", dest="csv_out", help="Guardar resultados en CSV")
    p.add_argument("--delay", type=float, default=1.0, help="Segundos entre tiendas")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    if args.list_stores:
        for k, fn in STORES.items():
            print(f"{k}: {fn.__doc__ or 'buscador'}")
        return 0
    if not args.query:
        print("Uso: python perfume_search.py \"Dior Sauvage\" [--json out.json] [--csv out.csv]")
        return 2
    stores = [s.strip().lower() for s in args.stores.split(",") if s.strip()]
    unknown = [s for s in stores if s not in STORES]
    if unknown:
        print(f"Tiendas desconocidas: {', '.join(unknown)}")
        print(f"Disponibles: {', '.join(STORES.keys())}")
        return 2
    items = run_search(args.query, stores, args.delay)
    print_table(items)
    if args.json_out:
        save_json(items, args.json_out)
        log(f"JSON guardado en {args.json_out}")
    if args.csv_out:
        save_csv(items, args.csv_out)
        log(f"CSV guardado en {args.csv_out}")
    if not items:
        log("No se encontraron resultados. Prueba otra consulta o revisa la conexión.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
