# Buscador de Perfumes

Script para buscar perfumes en tiendas, supermercados e hipermercados desde la línea de comandos. Incluye:

- **Python**: `perfume_search.py` (multiplataforma)
- **.NET / C#**: `dotnet/PerfumeSearch` (versión Windows/.NET, también funciona en Linux/macOS)

> **Aviso**: Los buscadores web de las tiendas pueden cambiar su HTML, aplicar protección anti-bot o requerir JavaScript. El script usa adaptadores best-effort; para producción se recomiendan APIs oficiales o feeds.

## Tiendas incluidas

| Clave | Tienda | Categoría |
|---|---|---|
| `carrefour` | Carrefour | hipermercado |
| `elcorteingles` | El Corte Inglés | tienda |
| `douglas` | Douglas | perfumería |
| `druni` | Druni | perfumería |
| `primor` | Primor | perfumería |
| `mercadona` | Mercadona | supermercado |
| `amazon` | Amazon.es | tienda online |

## Requisitos

### Python
- Python 3.10+
- `pip install -r requirements.txt`

### .NET
- .NET SDK 10.0+ (o ajustar `TargetFramework` en el `.csproj`)

## Uso - Python

```bash
python3 -m pip install -r requirements.txt
python3 perfume_search.py "Dior Sauvage"
python3 perfume_search.py "Chanel" --stores douglas,druni,primor
python3 perfume_search.py "Nº5" --json resultados.json --csv resultados.csv
python3 perfume_search.py --list-stores
```

## Uso - .NET

```bash
cd dotnet/PerfumeSearch
dotnet run -- "Dior Sauvage"
dotnet run -- "Chanel" --stores douglas,druni,primor --json resultados.json --csv resultados.csv
dotnet run -- --list-stores
```

En Windows PowerShell:

```powershell
cd dotnet\PerfumeSearch
dotnet run -- "Dior Sauvage"
dotnet run -- "Chanel" --stores douglas,druni --json resultados.json
```

## Salida

- Tabla por consola con tienda, categoría, nombre, precio y URL.
- Exportación opcional a `--json` y `--csv`.

## Estructura

```text
.
├── perfume_search.py          # Script Python
├── requirements.txt
├── dotnet/
│   └── PerfumeSearch/         # Proyecto .NET
│       ├── PerfumeSearch.csproj
│       └── Program.cs
├── docs/
│   ├── GUIA_DIDACTICA_ES.md
│   ├── DIDACTIC_GUIDE_EN.md
│   └── GUIA_DIDACTICA_AST.md
└── README.md
```

## Licencia

MIT. Ver `LICENSE`.
