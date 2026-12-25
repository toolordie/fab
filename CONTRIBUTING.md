# Contributing a Shop to Tool or Die (`/fab`)

EASY: Know an instant-quote manufacturing shop, print farm, PCB house, heat treater, wire harness fab, packaging supplier, or hardware distributor — with an **official MCP server** (preferred) or a **web instant-quote engine**? Pull requests are welcome and take about two minutes.

EASIER: email joel@toolordie.com with your MCP URL or instant-quote URL and we will verify and add it for you.

## Inclusion Rules

1. **Instant quote required; official MCP preferred.** Every shop must provide either an **official vendor-operated MCP server** (`official: true`, no unofficial scrapers or third-party wrappers) that returns live pricing/estimates OR a real **online instant-quote engine** (`quote_url`). Pure lead-gen referral forms and manual "email sales for a quote" forms are excluded. For MCP submissions, include proof of official ownership in your PR (docs URL, `.well-known/mcp.json`, or `llms.txt`).
2. **Hardware, fabrication, packaging, labels, and COTS components only.** The service must manufacture, fabricate, print product packaging/labels, or supply real physical components/materials — not software/DFM-only calculators, novelty POD t-shirt merch, or generic Shopify storefront carts without custom part quoting.
3. **Never guess geography.** Only set `incorporated_in` and `manufactured_in` (per process) when verified from first-party public documentation. Omit unknown fields rather than guessing.
4. **Follow standards:**
   - **ISO 3166-1 alpha-2** for countries (`US`, `DE`, `GB` not `UK`, `CA`, `AU`, `JP`, `CN`; quote `"NO"` for Norway so YAML 1.1 doesn't parse it as `false`).
   - **ISO 3166-2** for states/provinces (`US-UT`, `US-CA`, `CA-ON`).
   - **Controlled region tokens** for `ships_to` (optional if unverified): `GLOBAL`, `EU`, `NA`, `APAC`, or ISO codes. Don't combine `GLOBAL` with individual countries.
   - **SI millimeters (`mm`)** for all tolerances, thicknesses, diameters, and build volumes (`max_build_mm: [X, Y, Z]`; for 2D laser/waterjet beds, put max material thickness as Z or use `max_thickness_mm`).
   - Quote purely numeric alloy grades like `"304"`, `"316"`, or `"1045"` so YAML keeps them as strings.

## Field Reference

- **`type`:** `direct` (in-house factory/shop), `broker` (multi-shop network/marketplace), or `distributor` (COTS/stock supplier).
- **`mcp.checkout`:**
  - `cart-url` — MCP returns a web cart/checkout link for human payment.
  - `direct-order` — MCP supports placing orders directly (typically with API key/OAuth/wallet).
  - `human-quote` — MCP returns live estimates/quotes with human-confirmed order finalization.
  - `rfq` — Live catalog/stock/landed-cost discovery with RFQ checkout (pure email-only lead-gen forms are excluded).
  - `catalog-only` — Live specs/pricing/stock lookup only; purchase externally.
- **`ordering_status`** *(optional)*: `paused` (MCP/quoting is up, live order placement is temporarily closed) or `quote-only` (MCP provides live pricing/estimates without online checkout). Omit when ordering is active; pair with `ordering_status_note` for a short explanation.
- **`processes.<slug>.quote_url`** *(optional)*: Process-specific web instant-quote URL override for multi-storefront web shops (e.g., `jlccnc.com` vs. `jlc3dp.com`).
- **`mcp.poll_capability_tools`** *(optional, max 6)*: Zero-argument read-only MCP tool names (like `list_materials`, `get_capabilities`, `list_options`) that our poller can cache into `cache/<id>.json`.
- **Notes hygiene:** Don't hardcode volatile tool counts in `notes` — `status.json` tracks live tool counts automatically.

## How to Submit a PR

1. Append your shop entry to the matching section of [`shops.yaml`](./shops.yaml).
2. Validate locally (optional — CI also runs this automatically):
   ```bash
   pip install -r requirements.txt
   python scripts/validate.py
   python scripts/poll.py --shop <your-shop-id> --check-only
   ```
3. Open a pull request! Do **not** manually edit `status.json`, `directory.json`, `index.tsv`, `categories/`, `llms.txt`, `cache/`, or the auto-generated table in `README.md` — our GitHub Action refreshes those automatically when merged to `main` (and every 6 hours thereafter).

## Minimal Shop Template

```yaml
  - id: example-shop
    name: Example Fab
    website: https://example.com
    docs_url: https://example.com/mcp
    official: true
    type: direct # direct | broker | distributor
    category: sheet-metal # see schema/shops.schema.json for allowed categories
    incorporated_in: US # optional — omit if unverified
    manufactured_in: # optional — omit unknown processes
      sheet-metal: [US]
    locations: [US-TX] # optional
    ships_to: [US] # optional — omit if unverified
    mcp:
      url: https://api.example.com/mcp
      transport: streamable-http
      auth: none # none | guest-token | tiered | api-key | oauth
      checkout: cart-url # cart-url | direct-order | human-quote | rfq | catalog-only
      poll_capability_tools: [list_materials] # optional zero-arg read tools
    processes:
      sheet-metal:
        file_formats: [STEP, DXF]
        materials: [5052-H32, 6061-T6, "304"]
        max_thickness_mm: 12.7
    notes: Concise factual note on capabilities or caveats.
```

### Web Instant-Quote Template (No MCP Yet)

```yaml
  - id: example-web-quote
    name: Example Instant Quote Shop
    website: https://example.com
    quote_url: https://example.com/quote
    llms_txt: https://example.com/llms.txt # optional
    type: direct
    category: finishing-heat-treat
    incorporated_in: US
    manufactured_in:
      heat-treating: [US]
    locations: [US-AZ]
    ships_to: [US]
    processes:
      heat-treating:
        file_formats: [spec-only]
    notes: Instant online quote engine (no MCP yet).
```
