using System.Net;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace PerfumeSearch;

public record Product(string Store, string Category, string Name, string Price, string Url, string Query);

public static class Program
{
    private static readonly HttpClient Http = CreateClient();
    private static readonly Dictionary<string, Func<string, Task<List<Product>>>> Stores = new(StringComparer.OrdinalIgnoreCase)
    {
        ["carrefour"] = q => SearchGeneric("Carrefour", "hipermercado", q,
            $"https://www.carrefour.es/?q={Uri.EscapeDataString(q + " perfume")}", "https://www.carrefour.es",
            "article, .product-card, .ebx-result", "h2, h3, .ebx-result-title, .product-card__title", ".ebx-result-price, .product-card__price, [class*=price]", "a"),
        ["elcorteingles"] = q => SearchGeneric("El Corte Inglés", "tienda", q,
            $"https://www.elcorteingles.es/search/?s={Uri.EscapeDataString(q + " perfume")}", "https://www.elcorteingles.es",
            "[data-test='product-list-item'], li.product, article", "h3, h2, [data-test='product-name'], .product_preview-title", "[data-test='product-price'], .product_preview-price, [class*=price]", "a"),
        ["douglas"] = q => SearchGeneric("Douglas", "perfumería", q,
            $"https://www.douglas.es/es/search?q={Uri.EscapeDataString(q)}", "https://www.douglas.es",
            ".product-tile, .product-grid-column, article", ".name, .product-tile__name, h2, h3", ".price, .product-tile__price, [class*=price]", "a"),
        ["druni"] = q => SearchGeneric("Druni", "perfumería", q,
            $"https://www.druni.es/search?q={Uri.EscapeDataString(q)}", "https://www.druni.es",
            ".product-item, .product, article", ".product-item-link, .product-name, h2, h3", ".price, [data-price-type], [class*=price]", "a"),
        ["primor"] = q => SearchGeneric("Primor", "perfumería", q,
            $"https://www.primor.eu/es_es/search?search_query={Uri.EscapeDataString(q)}", "https://www.primor.eu",
            ".product-miniature, .product, article", ".product-title, .product-name, h2, h3", ".price, .product-price, [class*=price]", "a"),
        ["mercadona"] = SearchMercadona,
        ["amazon"] = q => SearchGeneric("Amazon.es", "tienda online", q,
            $"https://www.amazon.es/s?k={Uri.EscapeDataString(q + " perfume")}", "https://www.amazon.es",
            "div[data-component-type='s-search-result']", "h2 span", ".a-price .a-offscreen", "h2 a"),
    };

    public static async Task<int> Main(string[] args)
    {
        if (args.Contains("--list-stores"))
        {
            foreach (var k in Stores.Keys) Console.WriteLine(k);
            return 0;
        }

        string? query = args.FirstOrDefault(a => !a.StartsWith("--", StringComparison.Ordinal));
        if (string.IsNullOrWhiteSpace(query))
        {
            Console.WriteLine("Uso: dotnet run -- \"Dior Sauvage\" [--stores carrefour,douglas] [--json out.json] [--csv out.csv] [--delay 1000]");
            return 2;
        }

        var storesArg = GetArg(args, "--stores") ?? string.Join(",", Stores.Keys);
        var jsonOut = GetArg(args, "--json");
        var csvOut = GetArg(args, "--csv");
        var delayMs = int.TryParse(GetArg(args, "--delay"), out var d) ? d : 1000;
        var selected = storesArg.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        var unknown = selected.Where(s => !Stores.ContainsKey(s)).ToList();
        if (unknown.Count > 0)
        {
            Console.Error.WriteLine($"Tiendas desconocidas: {string.Join(", ", unknown)}");
            Console.Error.WriteLine($"Disponibles: {string.Join(", ", Stores.Keys)}");
            return 2;
        }

        var results = new List<Product>();
        for (int i = 0; i < selected.Length; i++)
        {
            var store = selected[i];
            Console.WriteLine($"Buscando en {store}...");
            try
            {
                results.AddRange(await Stores[store](query));
            }
            catch (Exception ex)
            {
                Console.Error.WriteLine($"[warn] Error en {store}: {ex.Message}");
            }
            if (i < selected.Length - 1 && delayMs > 0) await Task.Delay(delayMs);
        }

        results = Dedup(results);
        PrintTable(results);

        if (!string.IsNullOrWhiteSpace(jsonOut))
        {
            var json = JsonSerializer.Serialize(results, new JsonSerializerOptions { WriteIndented = true });
            await File.WriteAllTextAsync(jsonOut, json);
            Console.WriteLine($"JSON guardado en {jsonOut}");
        }
        if (!string.IsNullOrWhiteSpace(csvOut))
        {
            await SaveCsv(results, csvOut);
            Console.WriteLine($"CSV guardado en {csvOut}");
        }
        if (results.Count == 0) Console.WriteLine("No se encontraron resultados. Prueba otra consulta o revisa la conexión.");
        return 0;
    }

    private static HttpClient CreateClient()
    {
        var handler = new HttpClientHandler { AutomaticDecompression = DecompressionMethods.All };
        var client = new HttpClient(handler) { Timeout = TimeSpan.FromSeconds(15) };
        client.DefaultRequestHeaders.UserAgent.ParseAdd("Mozilla/5.0 (Windows NT 10.0; Win64; x64) PerfumeSearch/1.0");
        client.DefaultRequestHeaders.AcceptLanguage.ParseAdd("es-ES,es;q=0.9,en;q=0.8");
        return client;
    }

    private static string? GetArg(string[] args, string name)
    {
        for (int i = 0; i < args.Length; i++)
        {
            if (args[i].Equals(name, StringComparison.OrdinalIgnoreCase) && i + 1 < args.Length)
                return args[i + 1];
            if (args[i].StartsWith(name + "=", StringComparison.OrdinalIgnoreCase))
                return args[i][(name.Length + 1)..];
        }
        return null;
    }

    private static async Task<string?> Fetch(string url)
    {
        try
        {
            using var resp = await Http.GetAsync(url);
            resp.EnsureSuccessStatusCode();
            return await resp.Content.ReadAsStringAsync();
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"[warn] No se pudo obtener {url}: {ex.Message}");
            return null;
        }
    }

    private static async Task<List<Product>> SearchMercadona(string query)
    {
        var url = $"https://tienda.mercadona.es/search-results?query={Uri.EscapeDataString(query)}";
        var html = await Fetch(url);
        if (html is null)
            return [new Product("Mercadona", "supermercado", $"Búsqueda manual: {query}", "", url, query)];
        var items = ParseGenericHtml("Mercadona", "supermercado", query, html, "https://tienda.mercadona.es",
            ".product-cell, article, li", ".product-cell__description-name, h4, h3", ".product-price__unit-price, [class*=price]", "a");
        return items.Count > 0 ? items : [new Product("Mercadona", "supermercado", $"Búsqueda manual: {query}", "", url, query)];
    }

    private static async Task<List<Product>> SearchGeneric(string store, string category, string query, string url, string baseUrl,
        string itemSel, string nameSel, string priceSel, string linkSel)
    {
        var html = await Fetch(url);
        return html is null ? [] : ParseGenericHtml(store, category, query, html, baseUrl, itemSel, nameSel, priceSel, linkSel);
    }

    // Lightweight HTML parsing via regex/heuristics to avoid external HTML parser dependency.
    // This is best-effort; real stores may require dedicated adapters or official APIs.
    private static List<Product> ParseGenericHtml(string store, string category, string query, string html, string baseUrl,
        string itemSel, string nameSel, string priceSel, string linkSel)
    {
        var results = new List<Product>();
        // Split by common product containers as fallback when selectors can't be evaluated without a DOM engine.
        var chunks = Regex.Split(html, "(?=<article|<li|<div[^>]+class=\"[^\"]*product[^\"]*\"|<div[^>]+data-component-type=\"s-search-result\")", RegexOptions.IgnoreCase);
        foreach (var chunk in chunks.Take(60))
        {
            if (chunk.Length < 40) continue;
            var name = Clean(FirstMatch(chunk, [
                @"<h2[^>]*>\s*<span[^>]*>(.*?)</span>",
                @"<h2[^>]*>(.*?)</h2>",
                @"<h3[^>]*>(.*?)</h3>",
                @"<h4[^>]*>(.*?)</h4>",
                @"class=""[^""]*(?:title|name|description)[^""]*""[^>]*>(.*?)<",
            ]));
            var price = Clean(FirstMatch(chunk, [
                @"class=""a-offscreen""[^>]*>([^<]*€[^<]*)<",
                @"(\d+[.,]\d{2}\s*€)",
                @"(€\s*\d+[.,]\d{2})",
            ]));
            var href = FirstAttr(chunk, "href");
            var url = NormalizeUrl(baseUrl, href);
            name = WebUtility.HtmlDecode(Regex.Replace(name, "<.*?>", " "));
            name = Clean(name);
            price = WebUtility.HtmlDecode(Regex.Replace(price, "<.*?>", " "));
            price = Clean(price);
            if (name.Length < 3) continue;
            if (!name.Contains("perf", StringComparison.OrdinalIgnoreCase) && !name.Contains(query, StringComparison.OrdinalIgnoreCase))
                continue;
            results.Add(new Product(store, category, name, price, url, query));
            if (results.Count >= 12) break;
        }
        // selectors are kept in signature for parity/future HTML parser integration
        _ = itemSel; _ = nameSel; _ = priceSel; _ = linkSel;
        return Dedup(results);
    }

    private static string FirstMatch(string input, IEnumerable<string> patterns)
    {
        foreach (var p in patterns)
        {
            var m = Regex.Match(input, p, RegexOptions.IgnoreCase | RegexOptions.Singleline);
            if (m.Success) return m.Groups[1].Value;
        }
        return "";
    }

    private static string FirstAttr(string input, string attr)
    {
        var m = Regex.Match(input, $@"{Regex.Escape(attr)}\s*=\s*""([^""]+)""", RegexOptions.IgnoreCase);
        return m.Success ? m.Groups[1].Value : "";
    }

    private static string NormalizeUrl(string baseUrl, string href)
    {
        if (string.IsNullOrWhiteSpace(href)) return "";
        if (href.StartsWith("http", StringComparison.OrdinalIgnoreCase)) return href;
        if (href.StartsWith("//")) return "https:" + href;
        if (Uri.TryCreate(new Uri(baseUrl), href, out var abs)) return abs.ToString();
        return href;
    }

    private static string Clean(string? s) => Regex.Replace(s ?? "", @"\s+", " ").Trim();

    private static List<Product> Dedup(List<Product> items)
    {
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var outList = new List<Product>();
        foreach (var i in items)
        {
            var key = $"{i.Store}|{i.Name}|{i.Url}";
            if (seen.Add(key)) outList.Add(i);
        }
        return outList;
    }

    private static void PrintTable(List<Product> items)
    {
        Console.WriteLine($"Resultados: {items.Count}");
        foreach (var it in items)
        {
            Console.WriteLine($"- [{it.Store}] {it.Name} | {it.Price} | {it.Url}");
        }
    }

    private static async Task SaveCsv(List<Product> items, string path)
    {
        static string Esc(string v) => "\"" + (v ?? "").Replace("\"", "\"\"") + "\"";
        var lines = new List<string> { "store,category,name,price,url,query" };
        lines.AddRange(items.Select(i => string.Join(",", new[] { i.Store, i.Category, i.Name, i.Price, i.Url, i.Query }.Select(Esc))));
        await File.WriteAllLinesAsync(path, lines);
    }
}
