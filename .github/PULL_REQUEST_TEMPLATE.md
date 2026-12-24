## Add or Update an Instant-Quote Shop

- Shop name & website:
- Official MCP endpoint URL (preferred) OR direct web instant-quote URL (`quote_url`):
- Category / processes:
- For MCP shops: proof of official vendor ownership (docs page, `.well-known/mcp.json`, or `llms.txt`):

### Checklist
- [ ] Instant online quoting — either an official vendor MCP server (`official: true`) OR a real web instant-quote engine (`quote_url`)
- [ ] Hardware, fabrication, finishing/heat-treating, raw stock, packaging, labels, or COTS components (not software/DFM-only or novelty POD merch)
- [ ] Only verified ISO 3166 codes entered for `incorporated_in` / `manufactured_in` (no guessing)
- [ ] Dimensions/tolerances in SI millimeters (`mm`)
- [ ] Did not manually edit `status.json`, `directory.json`, `cache/`, or the auto-generated `README.md` table
