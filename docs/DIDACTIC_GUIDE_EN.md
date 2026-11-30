# Didactic Guide (English)

## 1. Goal
Learn how to build a command-line perfume finder that queries stores, supermarkets, and hypermarkets, then exports results.

## 2. Concepts you will practice
- **HTTP**: fetching web pages with `requests` (Python) or `HttpClient` (.NET).
- **HTML parsing**: extracting name, price, and link using BeautifulSoup/heuristics.
- **Data modeling**: representing a product with common fields.
- **CLI**: arguments like `--stores`, `--json`, `--csv`.
- **Export**: saving results to JSON and CSV.
- **Good practices**: timeouts, user-agent, error handling, deduplication.

## 3. Program structure
1. **Input**: user provides a query, e.g. `"Dior Sauvage"`.
2. **Store selection**: all stores or a subset via `--stores`.
3. **Search**: build a search URL per store and download HTML.
4. **Extraction**: locate product name, price, and URL.
5. **Normalization**: clean whitespace and deduplicate.
6. **Output**: print a table and optionally write JSON/CSV.

## 4. Guided exercise
### Step A: Run
```bash
python3 perfume_search.py "Dior Sauvage" --stores douglas,druni --json output.json
```
### Step B: Observe
- Which stores responded?
- Which fields are missing?
- Any duplicates?

### Step C: Modify
- Add a new store by creating an adapter function.
- Register it in the `STORES` map.
- Test with `--list-stores`.

## 5. Common issues
- **No results**: store HTML changed or bot protection triggered.
- **Timeout**: increase timeout or check network.
- **Encoding**: write files as UTF-8.
- **Dependencies**: install `requirements.txt`.

## 6. Challenges
1. Add max price filter.
2. Sort by price.
3. Add local cache.
4. Use official APIs where available.
5. Add unit tests for parsing.
