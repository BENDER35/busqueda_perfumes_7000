# Guía didáutica (Bable / Asturianu)

## 1. Oxetivu
Deprender a facer un guetador de perfumes pela llinia de comandos que consulte tiendes, supermercaos y hipermercaos, y esportar los resultaos.

## 2. Conceutos que vas practicar
- **HTTP**: pidir páxines web con `requests` (Python) o `HttpClient` (.NET).
- **Análisis d'HTML**: sacar nome, preciu y enllaz con BeautifulSoup/heurístiques.
- **Modeláu de datos**: representar un productu con campos comunes.
- **CLI**: argumentos como `--stores`, `--json`, `--csv`.
- **Esportación**: guardar resultaos en JSON y CSV.
- **Bones práutiques**: timeouts, user-agent, xestión d'errores, deduplicación.

## 3. Estructura del programa
1. **Entrada**: l'usuariu escribe una consulta, por exemplu `"Dior Sauvage"`.
2. **Escoyeta de tiendes**: toles tiendes o un subconxuntu con `--stores`.
3. **Gueta**: constrúyese una URL por tienda y báxase l'HTML.
4. **Estracción**: allúguense nome, preciu y URL del productu.
5. **Normalización**: llímpiense espacios y quítense duplicaos.
6. **Salida**: amuésase una tabla y, si quies, guárdase JSON/CSV.

## 4. Exerciciu guiáu
### Pasu A: executar
```bash
python3 perfume_search.py "Dior Sauvage" --stores douglas,druni --json salida.json
```
### Pasu B: observar
- ¿Qué tiendes respuenden?
- ¿Qué campos falten?
- ¿Hai duplicaos?

### Pasu C: modificar
- Amiesta una tienda nueva creando una función/adaptador.
- Rexístrala nel diccionariu `STORES`.
- Prueba con `--list-stores`.

## 5. Fallos comunes
- **Ensin resultaos**: la tienda camudó l'HTML o bloquia bots.
- **Timeout**: xube'l timeout o revisa la rede.
- **Codificación**: guarda ficheros en UTF-8.
- **Dependencies**: instala `requirements.txt`.

## 6. Retos
1. Amestar filtru por preciu máximu.
2. Ordenar por preciu.
3. Amestar caché llocal.
4. Usar APIs oficiales onde esistan.
5. Amestar pruebes unitaries pal parser.
