# Mirror Status
- GitHub: https://github.com/BENDER35/busqueda_perfumes_7000
- GitLab: https://gitlab.com/BENDER_5000/busqueda_perfumes_7000

This project is mirrored between GitHub and GitLab for backup and accessibility.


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


## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`perfume_search.py`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/busqueda-perfumes-7000.cmd` / `windows/busqueda-perfumes-7000.ps1`, o el proyecto .NET: `dotnet/PerfumeSearch/PerfumeSearch.csproj` | `powershell -ExecutionPolicy Bypass -File windows\busqueda-perfumes-7000.ps1 --list` · `windows\busqueda-perfumes-7000.cmd` |
| Android (APK) | `android/busqueda-perfumes-7000.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/busqueda-perfumes-7000.sh` | `bash termux/busqueda-perfumes-7000.sh --install` · `bash termux/busqueda-perfumes-7000.sh --list` · `bash termux/busqueda-perfumes-7000.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/busqueda_perfumes_7000 · GitLab: https://gitlab.com/BENDER_5000/busqueda_perfumes_7000
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->

---

## Versión para Linux de bajos recursos / equipos antiguos (release aparte)

Se publica una release separada **`v2026.12.20-lowres`** pensada para equipos con pocos recursos o hardware antiguo.

### Artefactos (según el proyecto)
- `*-linux-portable.zip` / `.tar.gz`: paquete portable para Linux (scripts/JAR/binarios incluidos cuando aplica).
- `*_all.deb` / `*_amd64.deb`: paquete Debian/Ubuntu.
- `*-windows-x64.zip`: ejecutable/paquete para Windows x64 (cuando aplica).
- `*-linux-x64.zip`, `*-linux-arm64.zip`, `*-linux-armhf.zip`: binarios Linux (cuando aplica).
- `*.jar`: ejecutable Java (requiere JRE 8+), opción ligera para equipos antiguos.

### Recomendaciones para equipos antiguos / bajos recursos
- Preferir el binario/script/ JAR más simple (menor RAM/CPU).
- En Linux usar `.deb` o el paquete portable `.tar.gz`.
- Evitar modos con historial completo o ejecución paralela masiva; usar opciones de límite cuando existan.
- No requiere GPU ni servicios en segundo plano.
