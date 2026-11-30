# Guía didáctica (Español)

## 1. Objetivo
Aprender a crear un buscador de perfumes por línea de comandos que consulte varias tiendas, supermercados e hipermercados, y exporte resultados.

## 2. Conceptos que practicarás
- **HTTP**: pedir páginas web con `requests` (Python) o `HttpClient` (.NET).
- **Parsing HTML**: extraer nombre, precio y enlace con BeautifulSoup/heurísticas.
- **Modelado de datos**: representar un producto con campos comunes.
- **CLI**: argumentos como `--stores`, `--json`, `--csv`.
- **Exportación**: guardar resultados en JSON y CSV.
- **Buenas prácticas**: timeouts, user-agent, manejo de errores, deduplicación.

## 3. Estructura del programa
1. **Entrada**: el usuario escribe una consulta, por ejemplo `"Dior Sauvage"`.
2. **Selección de tiendas**: se eligen todas o un subconjunto con `--stores`.
3. **Búsqueda**: por cada tienda se construye una URL de búsqueda y se descarga el HTML.
4. **Extracción**: se localizan productos, nombre, precio y URL.
5. **Normalización**: se limpian espacios, se deduplican resultados.
6. **Salida**: se muestra tabla y opcionalmente se guarda JSON/CSV.

## 4. Ejercicio guiado
### Paso A: ejecutar
```bash
python3 perfume_search.py "Dior Sauvage" --stores douglas,druni --json salida.json
```
### Paso B: observar
- ¿Qué tiendas responden?
- ¿Qué campos faltan?
- ¿Hay duplicados?

### Paso C: modificar
- Añade una tienda nueva creando una función/adaptador.
- Registra la tienda en el diccionario `STORES`.
- Prueba con `--list-stores`.

## 5. Errores comunes
- **Sin resultados**: la tienda cambió HTML o bloquea bots.
- **Timeout**: sube el timeout o revisa la red.
- **Caracteres raros**: usa UTF-8 al guardar.
- **Dependencias**: instala `requirements.txt`.

## 6. Retos
1. Añadir filtro por precio máximo.
2. Ordenar por precio.
3. Añadir caché local.
4. Usar una API oficial donde exista.
5. Añadir pruebas unitarias para el parser.
