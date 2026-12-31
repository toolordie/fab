# Tool or Die (`/fab`) — Instant-Quote Manufacturing Directory

A clean, agent-ready directory of **instant-quote physical manufacturing shops** — covering sheet metal, waterjet, CNC, metal casting, heat treating, 3D printing, laser cutting, PCBs, wire harnesses, enclosures, raw stock, packaging, labels, and COTS components.

**Our line is instant quote; official MCP instant quote is preferred.** Shops with official Model Context Protocol (MCP) servers are live-polled automatically, and instant-quote web shops (without an MCP yet) are listed right alongside them so your agent can always find the right shop to get a part made.

> **Note:** `/fab` is a discovery index, not the final source of truth. Shop capabilities, materials, shipping regions, and ordering availability change — when unsure, verify directly against the shop's live MCP or quote page.

## Use It Without Installing Anything (Fastest)

Don't want to install a skill? Just point any AI agent (Claude, ChatGPT, Cursor, Codex, Gemini, Antigravity) straight at [`llms.txt`](./llms.txt):

> *"Read `https://raw.githubusercontent.com/toolordie/fab/main/llms.txt` and find me the best instant-quote shop for this part."*

### Quick MCP Connect

For any **Streamable HTTP MCP** shop below (Claude Code or `mcp.json`):
```bash
claude mcp add --transport http <shop-id> <mcp-url>
```
```json
{ "mcpServers": { "<shop-id>": { "url": "<mcp-url>" } } }
```
*(Check `mcp.auth_note` for API-key headers — typically `--header "Authorization: Bearer <token>"`, though some shops use `x-api-key`. See [`SKILL.md`](./SKILL.md) for zero-restart `curl` calls and `stdio`/`local-app` setups.)*

## Optional: Install as an Agent Skill (`/fab`)

```bash
npx skills add toolordie/fab
```

Or copy this repo (`SKILL.md`, `index.tsv`, `categories/`, `directory.json`, `shops.yaml`, and `cache/`) into your agent's skills directory.

When invoked (`/fab`), your agent will:
1. Read `index.tsv` (~10 KB) or the matching `categories/<category>.json` shard (or full `directory.json`, ~70 KB) to match your part's process, file format, shipping region, ordering status, and domestic-manufacturing needs.
2. Check local file size/format limits first, tell you which matches have a **live official MCP** (reading the compact `tool_summary` in `cache/<shop-id>.json`) vs. a **web instant-quote URL** (`quote_url`).
3. Ask before connecting to any remote MCP or uploading CAD files — and either hand you a native `mcp.json` / `claude mcp add` snippet or query open Streamable HTTP endpoints in parallel without restarting.

## How This Repo Works

- **[`shops.yaml`](./shops.yaml)** — Human-edited catalog (instant-quote shops only; official MCPs preferred, web instant-quote shops welcome; ISO 3166 geography, SI `mm` units, never guessing unverified countries).
- **[`schema/shops.schema.json`](./schema/shops.schema.json)** — JSON Schema Draft 2020-12 enforced in CI on every pull request.
- **[`llms.txt`](./llms.txt)** (~3 KB), **[`index.tsv`](./index.tsv)** (~10 KB), & **[`categories/`](./categories/)** — Auto-generated single-hop routers and per-category JSON shards so agents load only the slice they need.
- **[`directory.json`](./directory.json)** — Full compact merged index (~70 KB, one shop per line) combining `shops.yaml` with live MCP status.
- **[`status.json`](./status.json)** & **[`cache/<shop-id>.json`](./cache/)** — Auto-refreshed on every merge to `shops.yaml` and every 6 hours via GitHub Actions (`initialize` → `tools/list` → optional read-only capability tools, deduplicated with top-of-file `tool_summary`), committing **only** when status, tools, or capabilities actually change.

## Instant-Quote Shop Directory

> Automatically synced from `shops.yaml` and `status.json`. Want to add a shop? See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

<!-- SHOPS_TABLE:START -->
**120 instant-quote shops** (**87 with official MCP**, 83 HTTP online + 4 local/stdio; **33 web instant-quote**) across **17 categories**.

*Legend: `?` = unverified (we never guess geography) · `direct` = in-house factory/OEM · `broker` = multi-shop network · `distributor` = COTS/stock supplier · `tiered` = open discovery/browsing, auth for quotes or orders · `ordering paused` / `quote-only` = live MCP quoting without active checkout.*

### Sheet Metal, Tube & Waterjet (10)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Fabworks](https://www.fabworks.com) | `fabworks` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `oauth` | US / US | US, CA | Online (auth) | `https://api.fabworks.com/mcp` |
| [KERF](https://kerf.au) | `kerf-au` | `direct` | `cart-url` | `sheet-metal`, `waterjet` | `oauth` | AU / AU | AU | Online (auth) | `https://kerf.au/mcp` |
| [MVG Frankfurt](https://mvg-frankfurt.de) | `mvg-frankfurt` | `direct` | `cart-url` | `sheet-metal`, `raw-stock` | `none` | DE / DE | DE | Online (27 tools) | `https://mvg-frankfurt.de/mcp` |
| [OSH Cut](https://www.oshcut.com) | `oshcut` | `direct` | `cart-url` | `sheet-metal`, `tube-laser`, `tube-bending` | `none` | US / US | US, CA | Online (28 tools) | `https://app.oshcut.com/api/mcp` |
| [PartFab](https://partfab.co.uk) | `partfab` | `broker` | `cart-url` | `sheet-metal` | `none` | GB / GB | GB | Online (15 tools) | `https://partfab.co.uk/mcp` |
| [RMFG](https://www.rmfg.com) | `rmfg` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `tiered` | US / US | US | Online (21 tools) | `https://api.rmfg.com/mcp` |
| [Steady Steel](https://www.steadysteel.org) | `steady-steel` | `direct` | `cart-url` | `sheet-metal` | `none` | CA / CA | CA-ON | Online (7 tools) | `https://www.steadysteel.org/mcp` |
| [247TailorSteel](https://247tailorsteel.com) | `247tailorsteel` | `direct` | `web-quote` | `sheet-metal`, `tube-laser` | — | NL / BE, DE, NL | EU | Web quote | [Quote page](https://247tailorsteel.com/) |
| [LaserBoost](https://www.laserboost.com) | `laserboost` | `direct` | `web-quote` | `sheet-metal` | — | ES / ES | EU, GB, CH, NO | Web quote | [Quote page](https://www.laserboost.com/) |
| [SendCutSend](https://sendcutsend.com) | `sendcutsend` | `direct` | `web-quote` | `sheet-metal`, `waterjet`, `cnc-routing` | — | US / US | US, CA | Web quote ([`llms.txt`](https://sendcutsend.com/llm-search-specs/)) | [Quote page](https://app.sendcutsend.com/) |

### CNC Machining (6)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Austin Custom CNC](https://austincustomcnc.com/cut/) | `austin-custom-cnc` | `direct` | `human-quote` | `cnc-routing` | `none` | US / US | US | Online (5 tools) | `https://austincustomcnc.com/mcp` |
| [KinetiCAD](https://kineticad.ai) | `kineticad` | `broker` | `human-quote` | `cnc` | `none` | ? / US | US | Online (4 tools) | `https://get.kineticad.ai/mcp` |
| [Standard Wood Co.](https://standardwood.co) | `standard-wood` | `direct` | `cart-url` | `cnc-routing` | `none` | US / US | US | Online (3 tools) | `https://standardwood.co/api/mcp` |
| [Vormig](https://vormig.nl) | `vormig` | `direct` | `cart-url` | `cnc-routing` | `none` | NL / NL | NL | Online (4 tools) | `https://vormig.nl/wp-json/vormig-editor/v1/mcp` |
| [Danny's Dowel Factory](https://dannysdowelfactory.com) | `dannys-dowel-factory` | `direct` | `web-quote` | `cnc` | — | US / US | US | Web quote | [Quote page](https://dannysdowelfactory.com/) |
| [Spanflug](https://spanflug.de) | `spanflug` | `broker` | `web-quote` | `cnc` | — | DE / DE | EU, CH | Web quote | [Quote page](https://spanflug.de/) |

### Metal Casting (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Digital Metal](https://www.digitalmetal.io) | `digital-metal` | `direct` | `cart-url` | `investment-casting` | `none` | US / US | US, CA, MX, GB, IE, DE, FR, NL, BE, LU, AT, CH, IT, ES, PT, DK, SE, NO, FI, PL, CZ, AU, NZ, JP, KR, SG, IL, AE, IN, BR | Online (29 tools) | `https://www.digitalmetal.io/api/v1/mcp` |

### Composites & Carbon Fiber (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [TraceFrame](https://traceframe.ai) | `traceframe` | `direct` | `web-quote` | `composites` | — | US / US | US | Web quote | [Quote page](https://traceframe.ai/) |

### Technical Ceramics (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Polysynth](https://www.polysynth.io) | `polysynth` | `direct` | `web-quote` | `ceramics` | — | US / US | US | Web quote | [Quote page](https://www.polysynth.io/) |

### Finishing & Heat Treating (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Phoenix Heat Treating](https://phoenix-heat-treating.com) | `phoenix-heat-treating` | `direct` | `web-quote` | `heat-treating` | — | US / US | US | Web quote | [Quote page](https://phoenix-heat-treating.com/quote) |

### Multi-Process Factories & Brokers (12)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Agentic Fabrication Network](https://agenticfabricationnetwork.ai) | `afn` | `broker` | `direct-order` | `cnc`, `sheet-metal`, `laser-cutting`, `fdm`, `sla`, `sls`, `dmls`, `elastomer-printing`, `stickers-labels` | `tiered` | US / ? | US | Online (23 tools) | `https://agenticfabricationnetwork.ai/mcp` |
| [Cliff](https://api.cliff.ai) | `cliff` | `broker` | `cart-url` | `cnc`, `cots-bom` | `tiered` | ? / ? | ? | `stdio` | `npx -y @cliff-hq/mcp` |
| [EveryMkr](https://everymkr.com) | `everymkr` | `broker` | `catalog-only` | `cnc`, `sheet-metal`, `3d-printing`, `custom-packaging`, `stickers-labels` | `none` | US / ? | ? | Online (7 tools) (quote-only) | `https://mcp.everymkr.com/mcp` |
| [Make Parts Now](https://makepartsnow.com) | `makepartsnow` | `direct` | `direct-order` | `cnc`, `sls`, `fdm` | `tiered` | ? / US | US | Online (18 tools) | `https://makepartsnow.com/mcp` |
| [PartPacket](https://partpacket.com) | `partpacket` | `broker` | `cart-url` | `fdm`, `sheet-metal`, `pcb` | `tiered` | SG / ? | ? | Online (6 tools) | `https://partpacket.com/mcp` |
| [Summonmade](https://summonmade.com) | `summonmade` | `broker` | `cart-url` | `pcb`, `pcba`, `stencil`, `flex-heater`, `cnc`, `sheet-metal`, `fdm`, `sls`, `mjf`, `sla`, `dmls`, `mechanical-hardware`, `electronic-components` | `tiered` | ? / ? | US, GB, EU | Online (48 tools) | `https://summonmade.com/mcp` |
| [Fictiv](https://www.fictiv.com) | `fictiv` | `broker` | `web-quote` | `cnc`, `injection-molding`, `urethane-casting`, `sheet-metal`, `sla`, `sls`, `mjf` | — | US / ? | US | Web quote | [Quote page](https://app.fictiv.com/) |
| [JLCPCB](https://jlcpcb.com) | `jlcpcb` | `direct` | `web-quote` | `pcb`, `pcba`, `cnc`, `sla`, `sls`, `mjf`, `dmls` | — | CN / CN | GLOBAL | Web quote | [Quote page](https://cart.jlcpcb.com/quote) |
| [PCBWay](https://www.pcbway.com) | `pcbway` | `direct` | `web-quote` | `pcb`, `pcba`, `cnc`, `sheet-metal`, `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | CN / CN | GLOBAL | Web quote | [Quote page](https://www.pcbway.com/orderonline.aspx) |
| [Protolabs](https://www.protolabs.com) | `protolabs` | `direct` | `web-quote` | `cnc`, `injection-molding`, `sheet-metal`, `sla`, `sls`, `mjf`, `dmls` | — | US / DE, GB, US | GLOBAL | Web quote | [Quote page](https://www.protolabs.com/upload/) |
| [Weerg](https://www.weerg.com) | `weerg` | `direct` | `web-quote` | `cnc`, `mjf`, `fdm`, `sla` | — | IT / IT | EU, GB, CH, US | Web quote | [Quote page](https://www.weerg.com/) |
| [Xometry](https://www.xometry.com) | `xometry` | `broker` | `web-quote` | `cnc`, `sheet-metal`, `waterjet`, `injection-molding`, `urethane-casting`, `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | US / ? | GLOBAL | Web quote | [Quote page](https://get.xometry.com/quote) |

### 3D Printing Farms, Bureaus & Brokers (39)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [3D Farmen](https://3dfarmen.no) | `3d-farmen` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (11 tools) | `https://mcp.3dfarmen.no/api/mcp` |
| [3D Printer on Demand](https://3dprinterondemand.com) | `3d-printer-on-demand` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (13 tools) | `https://3dprinterondemand.com/api/mcp` |
| [3D Services USA](https://3dservicesusa.com) | `3d-services-usa` | `direct` | `cart-url` | `fdm`, `sla` | `tiered` | ? / US | US | Online (5 tools) | `https://3dservicesusa.com/mcp` |
| [3Descu](https://3descu.com) | `3descu` | `direct` | `catalog-only` | `fdm`, `sla` | `none` | RO / RO | EU, GB, CH, NO | Online (4 tools) (quote-only) | `https://zzamnvhadwibvafqcfpd.supabase.co/functions/v1/mcp` |
| [3DnaKlik](https://3dnaklik.si) | `3dnaklik` | `direct` | `cart-url` | `fdm` | `none` | SI / SI | EU | Online (3 tools) | `https://3dnaklik.si/mcp` |
| [3DNow](https://3dnow.uk) | `3dnow-uk` | `direct` | `direct-order` | `fdm` | `oauth` | ? / GB | GB | Online (auth) | `https://3dnow.uk/mcp` |
| [Agent Print Desk](https://agentprintdesk.com) | `agent-print-desk` | `broker` | `direct-order` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | `tiered` | ? / US | US | Online (11 tools) | `https://agentprintdesk.com/mcp` |
| [Aiurion](https://aiurion.com) | `aiurion` | `direct` | `cart-url` | `fdm` | `guest-token` | US / US | US | Online (14 tools) | `https://aiurion.com/api/agent/v1/mcp` |
| [Assista CNC](https://assistacnc.com) | `assista-cnc` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (6 tools) | `https://assistacnc.com/mcp` |
| [BrallyWorks](https://brallyworks.com) | `brallyworks` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (7 tools) | `https://www.brallyworks.com/mcp` |
| [Brylio](https://brylio.pl) | `brylio` | `direct` | `cart-url` | `fdm` | `none` | PL / PL | EU | Online (1 tool) (quote-only) | `https://brylio.pl/api/mcp` |
| [Formada3D](https://formada3d.com) | `formada3d` | `direct` | `cart-url` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | `none` | AU / AU | GLOBAL | Online (35 tools) | `https://mcp.formada3d.com/` |
| [FormNord](https://formnord.no) | `formnord` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (6 tools) | `https://formnord.no/mcp` |
| [Foundri Labs](https://www.foundrilabs.com) | `foundri-labs` | `direct` | `cart-url` | `fdm`, `sla` | `none` | US / US | US | Online (3 tools) | `https://www.foundrilabs.com/mcp` |
| [HardCopy Labs](https://hardcopylabs.com) | `hardcopy-labs` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (5 tools) | `https://mcp.hardcopylabs.com/mcp` |
| [Hark Tech 3D Printing](https://harktech.co.uk) | `hark-tech` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (9 tools) | `https://harktech.co.uk/mcp` |
| [IDO 3D Printing](https://ido3dprint.com) | `ido-3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / KR | KR | `stdio` | `npx -y ido3dprint-mcp` |
| [Island 3D](https://www.island-3d.com) | `island-3d` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (7 tools) | `https://mcp.island-3d.com/mcp` |
| [Mandarin 3D](https://mandarin3d.com) | `mandarin3d` | `direct` | `cart-url` | `fdm` | `none` | ? / US | US | Online (7 tools) | `https://mandarin3d.com/mcp` |
| [Mano detale](https://www.manodetale.lt) | `mano-detale` | `direct` | `catalog-only` | `fdm` | `none` | LT / LT | LT | Online (2 tools) (quote-only) | `https://www.manodetale.lt/api/mcp` |
| [Phoenix Additive](https://phoenixadditive.co.uk) | `phoenix-additive` | `direct` | `cart-url` | `fdm` | `none` | GB / GB | GB | Online (4 tools) | `https://phoenixadditive.co.uk/mcp/` |
| [PLAPANG](https://plapang.com) | `plapang` | `direct` | `cart-url` | `fdm` | `oauth` | KR / KR | KR | Online (auth) | `https://mcp.plapang.com` |
| [Pluribus Manufacturing](https://pluribusmfg.com) | `pluribus-mfg` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (9 tools) | `https://pluribusmfg.com/api/mcp` |
| [ply 3D Printing](https://www.plyparts.com) | `ply` | `direct` | `cart-url` | `fdm`, `sla` | `none` | US / US | US | Online (9 tools) | `https://www.plyparts.com/mcp` |
| [Printlooper](https://printlooper.com) | `printlooper` | `broker` | `cart-url` | `fdm`, `sla` | `tiered` | US / US | US | Online (45 tools) | `https://api.printlooper.com/mcp` |
| [prototipo.ch](https://prototipo.ch) | `prototipo-ch` | `direct` | `cart-url` | `fdm` | `none` | ? / CH | CH | Online (5 tools) | `https://prototipo.ch/mcp` |
| [Seabright Mechanical](https://seabrightmechanical.com) | `seabright-mechanical` | `direct` | `human-quote` | `fdm` | `none` | ? / US | US | Online (6 tools) | `https://seabrightmechanical.com/mcp` |
| [Slant 3D](https://www.slant3d.com) | `slant3d` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (10 tools) | `https://www.slant3d.com/mcp` |
| [St. Johns 3D Printing](https://stjohns3d.com) | `st-johns-3d-printing` | `direct` | `human-quote` | `fdm` | `none` | US / US | US | Online (10 tools) | `https://stjohns3d.com/mcp` |
| [Tavn 3D](https://tavn3d.com) | `tavn-3d` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (6 tools) | `https://tavn3d.com/mcp` |
| [Teilwunsch](https://teilwunsch.de) | `teilwunsch` | `direct` | `cart-url` | `fdm` | `none` | DE / DE | DE | Online (9 tools) | `https://teilwunsch.de/mcp` |
| [The Creative Parrot](https://www.thecreativeparrot.co.uk) | `creative-parrot` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (5 tools) | `https://www.thecreativeparrot.co.uk/mcp/` |
| [X3D Studios](https://x3dstudios.com) | `x3d-studios` | `direct` | `direct-order` | `fdm`, `sla` | `tiered` | ? / US | GLOBAL | Online (46 tools) | `https://x3dstudios.com/api/mcp` |
| [Y-HOUSE 3DFARM](https://3dfarm.co.kr) | `yhouse-3dfarm` | `direct` | `cart-url` | `fdm` | `none` | KR / KR | KR | Online (7 tools) | `https://mcp.3dfarm.co.kr/mcp` |
| [3DPRINTUK](https://www.3dprint-uk.co.uk) | `3dprintuk` | `direct` | `web-quote` | `sls`, `mjf` | — | GB / GB | GLOBAL | Web quote | [Quote page](https://www.3dprint-uk.co.uk/) |
| [Craftcloud](https://craftcloud3d.com) | `craftcloud` | `broker` | `web-quote` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | DE / ? | GLOBAL | Web quote | [Quote page](https://craftcloud3d.com/) |
| [JawsTec](https://www.jawstec.com) | `jawstec` | `direct` | `web-quote` | `mjf`, `sls`, `sla`, `dmls` | — | US / US | US | Web quote | [Quote page](https://www.jawstec.com/3d-printing-quote/) |
| [Materialise OnSite](https://www.materialise.com/en/industrial/3d-printing-services/online-3d-printing) | `materialise-onsite` | `direct` | `web-quote` | `sls`, `mjf`, `sla`, `dmls` | — | BE / BE | EU, GB, CH, US | Web quote | [Quote page](https://onsite.materialise.com/) |
| [Sculpteo](https://www.sculpteo.com/en/) | `sculpteo` | `direct` | `web-quote` | `sls`, `mjf`, `sla`, `dmls`, `laser-cutting` | — | FR / FR | GLOBAL | Web quote | [Quote page](https://www.sculpteo.com/en/) |

### PCB Fabrication & PCBA (18)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [AISLER](https://aisler.net) | `aisler` | `broker` | `cart-url` | `pcb`, `pcba` | `oauth` | NL / DE | GLOBAL | Online (auth) | `https://aisler.net/mcp` |
| [AtlasPCB](https://atlaspcb.com) | `atlaspcb` | `broker` | `cart-url` | `pcb`, `pcba` | `api-key` | CN / CN | GLOBAL | `stdio` | `npx -y @atlaspcb/mcp-server` |
| [CircuitHub](https://circuithub.com) | `circuithub` | `direct` | `cart-url` | `pcba` | `oauth` | US / US | GLOBAL | Online (auth) | `https://mcp.circuithub.com/mcp` |
| [CircuitNinja](https://circuitninja.com) | `circuitninja` | `direct` | `cart-url` | `pcb` | `oauth` | CZ / CZ | EU | Online (auth) | `https://circuitninja.com/mcp` |
| [Cu Circuits](https://cucircuits.com) | `cu-circuits` | `direct` | `cart-url` | `pcb`, `3d-printing` | `tiered` | IN / IN | ? | Online (23 tools) | `https://cucircuits.com/mcp` |
| [Leiton GmbH](https://www.leiton.de) | `leiton` | `direct` | `cart-url` | `pcb`, `stencil` | `none` | DE / DE | EU | Online (3 tools) | `https://mcp.leiton.de/mcp` |
| [pcb.dog](https://pcb.dog) | `pcb-dog` | `broker` | `cart-url` | `pcb` | `none` | ? / ? | US, EU | Online (7 tools) | `https://pcb.dog/mcp` |
| [ShinePCB](https://shinepcba.com/en/) | `shinepcb` | `direct` | `human-quote` | `pcb` | `none` | ? / ? | GLOBAL | Online (7 tools) (quote-only) | `https://shinepcba.com/api/quote/mcp/` |
| [Tenet Industries](https://tenetindustries.com) | `tenet-industries` | `direct` | `cart-url` | `pcba` | `oauth` | SE / DE | ? | Online (auth) | `https://tenetindustries.com/mcp` |
| [Ulike Technology](https://uliketechnology.com) | `ulike-technology` | `direct` | `cart-url` | `pcb`, `pcba` | `tiered` | HK / CN | GLOBAL | Online (21 tools) | `https://uliketechnology.com/api/mcp` |
| [Beta LAYOUT (PCB-POOL)](https://eu.beta-layout.com/) | `pcb-pool` | `direct` | `web-quote` | `pcb`, `pcba`, `stencil` | — | DE / DE, IE | EU, GB, CH, NO | Web quote | [Quote page](https://eu.beta-layout.com/) |
| [Eurocircuits](https://www.eurocircuits.com) | `eurocircuits` | `direct` | `web-quote` | `pcb`, `pcba` | — | BE / DE, HU | EU, GB, CH, NO | Web quote | [Quote page](https://www.eurocircuits.com/) |
| [MacroFab](https://www.macrofab.com) | `macrofab` | `direct` | `web-quote` | `pcb`, `pcba` | — | US / MX, US | US, CA, MX | Web quote | [Quote page](https://www.macrofab.com/) |
| [OSH Park](https://oshpark.com) | `oshpark` | `direct` | `web-quote` | `pcb` | — | US / US | GLOBAL | Web quote | [Quote page](https://oshpark.com/) |
| [OSH Stencils](https://www.oshstencils.com) | `osh-stencils` | `direct` | `web-quote` | `stencil` | — | US / US | GLOBAL | Web quote | [Quote page](https://www.oshstencils.com/) |
| [Pikkolo Assembly](https://www.pikkoloassembly.com) | `pikkolo-assembly` | `direct` | `web-quote` | `pcb`, `pcba` | — | US / US | US | Web quote ([`llms.txt`](https://www.pikkoloassembly.com/llms.txt)) | [Quote page](https://www.pikkoloassembly.com/) |
| [Sierra Circuits](https://www.protoexpress.com) | `sierra-circuits` | `direct` | `web-quote` | `pcb`, `pcba` | — | US / US | US | Web quote | [Quote page](https://www.protoexpress.com/) |
| [WEdirekt (Würth Elektronik)](https://www.wedirekt.com/en/) | `wedirekt` | `direct` | `web-quote` | `pcb`, `stencil` | — | DE / DE | EU, CH, GB | Web quote | [Quote page](https://www.wedirekt.com/en/) |

### Wire Harnesses & Cable Assemblies (4)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Acorn Harness](https://acornharness.com) | `acorn-harness` | `direct` | `cart-url` | `wire-harness` | `none` | US / US | US, CA, MX, EU, GB, CH, NO, IS, LI, AU, NZ, JP, KR, SG, HK, TW, IN, MY, PH, TH, IL, AE, QA, SA, TR, BR, CL, CO, CR, ZA | Online (4 tools) (ordering paused) | `https://acornharness.com/mcp` |
| [Loombotic](https://loombotic.com) | `loombotic` | `direct` | `cart-url` | `wire-harness` | `oauth` | US / US | US | Online (auth) | `https://mcp.loombotic.com/mcp` |
| [MiniProto](https://www.miniproto.com) | `miniproto` | `direct` | `cart-url` | `wire-harness` | `tiered` | US / US | US | Online (15 tools) | `https://www.miniproto.com/api/mcp` |
| [RREV Labs](https://rrevlabs.com) | `rrev-labs` | `direct` | `cart-url` | `wire-harness` | `none` | US / US | US | Online (12 tools) | `https://rrevlabs.com/mcp` |

### Custom Enclosures & Front Panels (2)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Formlab](https://formlab.ru) | `formlab-ru` | `broker` | `catalog-only` | `plastic-enclosures` | `none` | RU / RU | RU | Online (1 tool) (quote-only) | `https://formlab.ru/mcp` |
| [Front Panel Express / Schaeffer AG](https://www.frontpanelexpress.com) | `front-panel-express` | `direct` | `direct-order` | `front-panels`, `enclosures` | `none` | US / DE, US | GLOBAL | `local-app` | `Front Panel Designer v6.6.0+ (built-in local MCP)` |

### Non-Metal Laser Cutting (2)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [FSH Labs](https://www.fshlabs.com) | `fsh-labs` | `direct` | `cart-url` | `laser-cutting`, `laser-marking` | `none` | ? / US | US | Online (16 tools) | `https://www.fshlabs.com/mcp` |
| [Ponoko](https://www.ponoko.com) | `ponoko` | `broker` | `web-quote` | `laser-cutting` | — | US / ? | GLOBAL | Web quote | [Quote page](https://www.ponoko.com/) |

### Raw Material Stock (Cut-to-Size) (3)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [NOX Metals](https://noxmetals.com) | `nox-metals` | `distributor` | `catalog-only` | `raw-stock` | `none` | US / ? | US | Online (3 tools) | `https://api.noxmetals.co/api/mcp` |
| [materials4me (thyssenkrupp)](https://de.materials4me.com) | `materials4me` | `distributor` | `web-quote` | `raw-stock` | — | DE / ? | DE, AT, CH, EU | Web quote | [Quote page](https://de.materials4me.com/) |
| [OnlineMetals](https://www.onlinemetals.com) | `onlinemetals` | `distributor` | `web-quote` | `raw-stock` | — | US / ? | US | Web quote | [Quote page](https://www.onlinemetals.com/) |

### COTS Hardware & Electronic Components (5)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Maglev](https://trymaglev.com) | `maglev` | `broker` | `rfq` | `mechanical-hardware` | `tiered` | US / ? | US | Online (13 tools) | `https://trymaglev.com/mcp` |
| [Microchip Technology](https://www.microchip.com) | `microchip` | `direct` | `catalog-only` | `semiconductors` | `none` | US / ? | GLOBAL | Online (6 tools) (quote-only) | `https://api.microchip.com/mcp/resources` |
| [Next Everything](https://nexteverything.io) | `next-everything` | `broker` | `cart-url` | `electronic-components` | `api-key` | US / ? | GLOBAL | Online (auth) | `https://mcp.nexteverything.io/mcp` |
| [Source Parts](https://source.parts) | `source-parts` | `broker` | `rfq` | `electronic-components` | `oauth` | NL / ? | GLOBAL | Online (auth) | `https://mcp.source.parts/` |
| [McMaster-Carr](https://www.mcmaster.com) | `mcmaster-carr` | `distributor` | `web-quote` | `mechanical-hardware` | — | US / ? | US | Web quote | [Quote page](https://www.mcmaster.com/) |

### Custom Packaging & Stock Boxes (7)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Inkable Label Co.](https://inkablelabel.com) | `inkable-label` | `direct` | `cart-url` | `labels-packaging` | `none` | TW / TW | GLOBAL | Online (4 tools) | `https://agents.inkablelabel.com/mcp` |
| [jnbox (전남포장)](https://www.jnbox.co.kr) | `jnbox` | `direct` | `cart-url` | `stock-packaging` | `none` | KR / KR | KR | Online (2 tools) | `https://jnbox.co.kr/api/mcp` |
| [Kartoniki.pl](https://kartoniki.pl) | `kartoniki-pl` | `direct` | `cart-url` | `custom-packaging` | `none` | PL / PL | EU | Online (1 tool) | `https://kartoniki.pl/mcp` |
| [Packpat](https://packpat.com) | `packpat` | `broker` | `cart-url` | `custom-packaging` | `oauth` | JP / ? | US, CA, GB, EU, CH, NO, AU, NZ, JP, KR, SG, IL | Online (auth) | `https://packpat.com/mcp` |
| [Packrift](https://packrift.com) | `packrift` | `distributor` | `cart-url` | `stock-packaging` | `none` | US / ? | US | Online (13 tools) | `https://mcp.packrift.com/mcp` |
| [Teal Packaging](https://tealpackaging.com) | `teal-packaging` | `direct` | `human-quote` | `custom-packaging` | `none` | US / AE, CN, PK, US | US, CA, GB, AU, EU | Online (8 tools) (quote-only) | `https://tealpackaging.com/mcp` |
| [Packlane](https://packlane.com) | `packlane` | `direct` | `web-quote` | `custom-packaging` | — | US / ? | US, CA | Web quote | [Quote page](https://packlane.com/) |

### Custom Stickers & Product Labels (5)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Bottle Your Brand](https://www.bottleyourbrand.com) | `bottle-your-brand` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | GLOBAL | Online (7 tools) | `https://mcp.bottleyourbrand.com/mcp` |
| [PrintedSimply](https://printedsimply.com) | `printedsimply` | `direct` | `direct-order` | `stickers-labels`, `posters-magnets` | `tiered` | US / US | US | Online (28 tools) | `https://printedsimply.com/api/mcp` |
| [Sticker Supply Co.](https://www.thestickersupply.com) | `sticker-supply-co` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | US | Online (7 tools) | `https://www.thestickersupply.com/api/mcp` |
| [StickerApp](https://stickerapp.com) | `stickerapp` | `direct` | `cart-url` | `stickers-labels` | `oauth` | SE / SE, US | GLOBAL | Online (auth) | `https://stickerapp.com/mcp` |
| [Sticker Mule](https://www.stickermule.com) | `sticker-mule` | `direct` | `web-quote` | `stickers-labels` | — | US / ? | GLOBAL | Web quote | [Quote page](https://www.stickermule.com/) |

### Manuals, Packaging Sleeves & Commercial Print (3)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Brand 9 Signs](https://brand9signs.com) | `brand9-signs` | `direct` | `cart-url` | `signage-banners` | `none` | US / US | US, CA | Online (11 tools) | `https://brand9signs.com/shop/mcp/` |
| [Smartpress](https://smartpress.com) | `smartpress` | `direct` | `cart-url` | `commercial-print`, `signage-banners`, `packaging-sleeves` | `tiered` | US / US | US | Online (31 tools) | `https://mcp.smartpress.com/mcp` |
| [VistaPrint](https://www.vistaprint.com) | `vistaprint` | `direct` | `cart-url` | `commercial-print`, `stickers-labels`, `signage-banners` | `tiered` | IE / ? | GLOBAL | Online (21 tools) | `https://claude.mcp-pod.es.vpsvc.com/mcp` |
<!-- SHOPS_TABLE:END -->

## Standards Followed

- **ISO 3166-1 / 3166-2** for incorporation, per-process manufacturing origin, and shipping regions (`US`, `US-UT`, `DE`, `GB`, `GLOBAL`, `EU`, etc.)
- **SI / Metric (`mm`)** for all tolerances, thicknesses, and build volumes
- **ISO 8601** for polling timestamps
- **JSON Schema Draft 2020-12** for catalog validation
- **MCP Spec & Agent Skills (`SKILL.md`)** for cross-harness compatibility

## Local Validation

```bash
pip install -r requirements.txt
python scripts/validate.py
python -m unittest discover -s tests -v
```

---

**Editorial Policy:** Maintained by **Tool or Die**. All listings are free and organic — zero paid placements, zero affiliate bias, and we do not operate any listed shop. MIT License.
