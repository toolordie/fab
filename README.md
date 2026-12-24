# Tool or Die (`/fab`) — Instant-Quote Manufacturing Directory

A clean, agent-ready directory of **instant-quote physical manufacturing shops** — covering sheet metal, waterjet, CNC, metal casting, heat treating, 3D printing, laser cutting, PCBs, wire harnesses, enclosures, raw stock, packaging, labels, and COTS components.

**Our line is instant quote; official MCP instant quote is preferred.** Shops with official Model Context Protocol (MCP) servers are live-polled automatically, and instant-quote web shops (without an MCP yet) are listed right alongside them so your agent can always find the right shop to get a part made.

## Use It Without Installing Anything (Fastest)

Don't want to install a skill? Just point any AI agent (Claude, ChatGPT, Cursor, Codex, Gemini, Antigravity) straight at this repo or the compact JSON index:

> *"Read `https://raw.githubusercontent.com/toolordie/fab/main/directory.json` (and `SKILL.md` for connection steps) and find me the best instant-quote shop for this part."*

### Quick MCP Connect

For any **Streamable HTTP MCP** shop below (Claude Code or `mcp.json`):
```bash
claude mcp add --transport http <shop-id> <mcp-url>
```
```json
{ "mcpServers": { "<shop-id>": { "url": "<mcp-url>" } } }
```
*(Add `--header "Authorization: Bearer <token>"` for `api-key` shops; see [`SKILL.md`](./SKILL.md) for zero-restart `curl` calls and `stdio`/`local-app` setups.)*

## Optional: Install as an Agent Skill (`/fab`)

```bash
npx skills add toolordie/fab
```

Or copy this repo (`SKILL.md`, `directory.json`, `shops.yaml`, and `cache/`) into your agent's skills directory.

When invoked (`/fab`), your agent will:
1. Read `directory.json` (~65 KB, one shop per line) to match your part's process, file format, shipping region, and domestic-manufacturing needs.
2. Tell you which matches have a **live official MCP** (and inspect `cache/<shop-id>.json` for their exact schemas) vs. a **web instant-quote URL** (`quote_url`).
3. Ask before connecting to any remote MCP or uploading CAD files — and either hand you a native `mcp.json` / `claude mcp add` snippet or query open Streamable HTTP endpoints immediately without restarting.

## How This Repo Works

- **[`shops.yaml`](./shops.yaml)** — Human-edited source of truth (instant-quote shops only; official MCPs preferred, web instant-quote shops welcome; ISO 3166 geography, SI `mm` units, never guessing unverified countries).
- **[`schema/shops.schema.json`](./schema/shops.schema.json)** — JSON Schema Draft 2020-12 enforced in CI on every pull request.
- **[`directory.json`](./directory.json)** — Compact merged index (~65 KB, one shop per line) combining `shops.yaml` with live MCP status for fast routing on any model.
- **[`status.json`](./status.json)** & **[`cache/<shop-id>.json`](./cache/)** — Auto-refreshed on every merge to `shops.yaml` and every 6 hours via GitHub Actions (`initialize` → `tools/list` → optional read-only capability tools), committing **only** when status, tools, or capabilities actually change.

## Instant-Quote Shop Directory

> Automatically synced from `shops.yaml` and `status.json`. Want to add a shop? See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

<!-- SHOPS_TABLE:START -->
**82 instant-quote shops** (**67 with official MCP**, 63 verified online; **15 web instant-quote**) across **15 categories**.

*Legend: `?` = unverified (we never guess geography) · `direct` = in-house factory/shop · `broker` = multi-shop network · `tiered` = keyless browsing/quoting, auth to order.*

### Sheet Metal, Tube & Waterjet (6)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Fabworks](https://www.fabworks.com) | `fabworks` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `oauth` | US / US | US, CA | Online (auth) | `https://api.fabworks.com/mcp` |
| [KERF](https://kerf.au) | `kerf-au` | `direct` | `cart-url` | `sheet-metal`, `waterjet` | `oauth` | AU / AU | AU | Online (auth) | `https://kerf.au/mcp` |
| [Metal Fabrication Quotes](https://metalfabricationquotes.co.uk) | `metal-fabrication-quotes-uk` | `broker` | `rfq` | `sheet-metal` | `none` | ? / GB | GB | Online (3 tools) | `https://metalfabricationquotes.co.uk/mcp` |
| [OSH Cut](https://www.oshcut.com) | `oshcut` | `direct` | `cart-url` | `sheet-metal`, `tube-laser`, `tube-bending` | `none` | US / US | US, CA | Online (25 tools) | `https://app.oshcut.com/api/mcp` |
| [RMFG](https://www.rmfg.com) | `rmfg` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `tiered` | US / US | US | Online (21 tools) | `https://api.rmfg.com/mcp` |
| [SendCutSend](https://sendcutsend.com) | `sendcutsend` | `direct` | `web-quote` | `sheet-metal`, `waterjet`, `cnc-routing` | — | US / US | US, CA | Web quote ([`llms.txt`](https://sendcutsend.com/llm-search-specs/)) | [Quote page](https://app.sendcutsend.com/) |

### CNC Machining (2)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Cimtech Manufacturing](https://cimtechmanufacturing.com) | `cimtech-manufacturing` | `direct` | `rfq` | `cnc-milling`, `metal-fab` | `none` | US / US | ? | Online (4 tools) | `https://mcp.cimtechmanufacturing.com/mcp` |
| [KinetiCAD](https://kineticad.ai) | `kineticad` | `broker` | `human-quote` | `cnc-milling`, `cnc-turning` | `none` | ? / US | US | Online (4 tools) | `https://get.kineticad.ai/mcp` |

### Metal Casting (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Digital Metal](https://www.digitalmetal.io) | `digital-metal` | `direct` | `cart-url` | `investment-casting` | `none` | US / US | US | Online (29 tools) | `https://www.digitalmetal.io/api/v1/mcp` |

### Finishing & Heat Treating (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Phoenix Heat Treating](https://phoenix-heat-treating.com) | `phoenix-heat-treating` | `direct` | `web-quote` | `heat-treating` | — | US / US | US | Web quote | [Quote page](https://phoenix-heat-treating.com/quote) |

### Multi-Process Factories & Brokers (14)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Agentic Fabrication Network](https://agenticfabricationnetwork.ai) | `afn` | `broker` | `direct-order` | `cnc`, `sheet-metal`, `fdm`, `sla`, `decals` | `api-key` | US | US | Online (23 tools) | `https://agenticfabricationnetwork.ai/mcp` |
| [ce-net](https://ce-net.com) | `ce-net` | `broker` | `rfq` | `cnc`, `3d-printing`, `injection-molding`, `sheet-metal`, `pcba` | `tiered` | SE | GLOBAL | Online (14 tools) | `https://ce-net.com/mcp` |
| [Cliff](https://api.cliff.ai) | `cliff` | `broker` | `cart-url` | `cnc`, `cots-bom` | `tiered` | ? | ? | `stdio` | `npx -y @cliff-hq/mcp` |
| [EveryMkr](https://everymkr.com) | `everymkr` | `broker` | `cart-url` | `cnc`, `sheet-metal`, `3d-printing`, `pcb`, `packaging` | `none` | US | ? | Online (7 tools) | `https://mcp.everymkr.com/mcp` |
| [Hands for Agents](https://handsforagents.com) | `hands-for-agents` | `broker` | `human-quote` | `fdm`, `cnc`, `sheet-metal`, `assembly-inspection` | `none` | CZ / CZ | GLOBAL | Online (5 tools) | `https://mcp.handsforagents.com/mcp` |
| [Maglev](https://trymaglev.com) | `maglev` | `broker` | `rfq` | `cnc`, `sheet-metal`, `injection-molding`, `casting`, `wire-harness` | `tiered` | US | US | Online (13 tools) | `https://trymaglev.com/mcp` |
| [Make Parts Now](https://makepartsnow.com) | `makepartsnow` | `direct` | `direct-order` | `cnc`, `sls`, `fdm` | `tiered` | ? / US | US | Online (18 tools) | `https://makepartsnow.com/mcp` |
| [PartPacket](https://partpacket.com) | `partpacket` | `broker` | `human-quote` | `fdm`, `sheet-metal`, `cnc`, `pcb` | `tiered` | SG | ? | Online (6 tools) | `https://partpacket.com/mcp` |
| [Summonmade](https://summonmade.com) | `summonmade` | `broker` | `cart-url` | `pcb`, `pcba`, `cnc`, `sheet-metal`, `sls`, `mjf`, `sla`, `dmls`, `mechanical-hardware` | `tiered` | ? | US, GB, EU | Online (48 tools) | `https://summonmade.com/mcp` |
| [Fictiv](https://www.fictiv.com) | `fictiv` | `broker` | `web-quote` | `cnc`, `injection-molding`, `urethane-casting`, `sheet-metal`, `sla`, `sls`, `mjf` | — | US | US | Web quote | [Quote page](https://app.fictiv.com/) |
| [JLCPCB](https://jlcpcb.com) | `jlcpcb` | `direct` | `web-quote` | `pcb`, `pcba`, `cnc`, `sla`, `sls`, `mjf`, `dmls` | — | CN / CN | GLOBAL | Web quote | [Quote page](https://cart.jlcpcb.com/quote) |
| [PCBWay](https://www.pcbway.com) | `pcbway` | `direct` | `web-quote` | `pcb`, `pcba`, `cnc`, `sheet-metal`, `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | CN / CN | GLOBAL | Web quote | [Quote page](https://www.pcbway.com/orderonline.aspx) |
| [Protolabs](https://www.protolabs.com) | `protolabs` | `direct` | `web-quote` | `cnc`, `injection-molding`, `sheet-metal`, `sla`, `sls`, `mjf`, `dmls` | — | US / DE, GB, US | GLOBAL | Web quote | [Quote page](https://www.protolabs.com/upload/) |
| [Xometry](https://www.xometry.com) | `xometry` | `broker` | `web-quote` | `cnc`, `sheet-metal`, `waterjet`, `injection-molding`, `urethane-casting`, `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | US | GLOBAL | Web quote | [Quote page](https://get.xometry.com/quote) |

### 3D Printing Farms, Bureaus & Brokers (27)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [3D Farmen](https://3dfarmen.no) | `3d-farmen` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (11 tools) | `https://mcp.3dfarmen.no/api/mcp` |
| [3D Print Everything](https://3dprinteverything.org) | `3d-print-everything` | `direct` | `human-quote` | `fdm`, `sla`, `sls`, `dmls` | `none` | ? / US | US | Online (6 tools) | `https://3dprinteverything.org/mcp` |
| [3D Printer on Demand](https://3dprinterondemand.com) | `3d-printer-on-demand` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (13 tools) | `https://3dprinterondemand.com/api/mcp` |
| [3D Services USA](https://3dservicesusa.com) | `3d-services-usa` | `direct` | `cart-url` | `fdm`, `sla` | `tiered` | ? / US | US | Online (5 tools) | `https://3dservicesusa.com/mcp` |
| [3Descu](https://3descu.com) | `3descu` | `direct` | `cart-url` | `fdm`, `sla` | `none` | RO / RO | EU | Online (4 tools) | `https://zzamnvhadwibvafqcfpd.supabase.co/functions/v1/mcp` |
| [3DNow](https://3dnow.uk) | `3dnow-uk` | `direct` | `direct-order` | `fdm` | `oauth` | ? / GB | GB | Online (auth) | `https://3dnow.uk/mcp` |
| [Agent Print Desk](https://agentprintdesk.com) | `agent-print-desk` | `broker` | `direct-order` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | `api-key` | ? / US | US | Online (11 tools) | `https://agentprintdesk.com/mcp` |
| [Aiurion](https://aiurion.com) | `aiurion` | `direct` | `cart-url` | `fdm` | `guest-token` | US / US | US | Online (14 tools) | `https://aiurion.com/api/agent/v1/mcp` |
| [BrallyWorks](https://brallyworks.com) | `brallyworks` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (7 tools) | `https://www.brallyworks.com/mcp` |
| [Formada3D](https://formada3d.com) | `formada3d` | `direct` | `cart-url` | `fdm`, `sla`, `sls` | `none` | AU / AU | AU | Online (35 tools) | `https://mcp.formada3d.com/` |
| [FormNord](https://formnord.no) | `formnord` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (6 tools) | `https://formnord.no/mcp` |
| [Foundri Labs](https://www.foundrilabs.com) | `foundri-labs` | `direct` | `human-quote` | `fdm`, `sla` | `none` | ? / US | US-CA, US-OR, US-WA | Online (3 tools) | `https://www.foundrilabs.com/mcp` |
| [HardCopy Labs](https://hardcopylabs.com) | `hardcopy-labs` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (5 tools) | `https://mcp.hardcopylabs.com/mcp` |
| [Hark Tech 3D Printing](https://harktech.co.uk) | `hark-tech` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (9 tools) | `https://harktech.co.uk/mcp` |
| [IDO 3D Printing](https://ido3dprint.com) | `ido-3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / KR | KR | `stdio` | `npx -y ido3dprint-mcp` |
| [Mandarin 3D](https://mandarin3d.com) | `mandarin3d` | `direct` | `cart-url` | `fdm` | `none` | ? / US | US | Online (7 tools) | `https://mandarin3d.com/mcp` |
| [Mano detale](https://www.manodetale.lt) | `mano-detale` | `direct` | `cart-url` | `fdm` | `none` | LT / LT | LT | Online (2 tools) | `https://www.manodetale.lt/api/mcp` |
| [Phoenix Additive](https://phoenixadditive.co.uk) | `phoenix-additive` | `direct` | `cart-url` | `fdm` | `none` | GB / GB | GB | Online (4 tools) | `https://phoenixadditive.co.uk/mcp/` |
| [PLAPANG](https://plapang.com) | `plapang` | `direct` | `cart-url` | `fdm` | `oauth` | KR / KR | KR | Online (auth) | `https://mcp.plapang.com` |
| [ply 3D Printing](https://www.plyparts.com) | `ply` | `direct` | `cart-url` | `fdm`, `sla` | `none` | US / US | US | Online (9 tools) | `https://www.plyparts.com/mcp` |
| [Printlooper](https://printlooper.com) | `printlooper` | `broker` | `cart-url` | `fdm`, `sla` | `oauth` | US / US | US | Online (45 tools) | `https://api.printlooper.com/mcp` |
| [PrintYourDuck](https://printyourduck.com) | `printyourduck` | `broker` | `human-quote` | `fdm`, `sla` | `none` | US | US, CA, EU | Online (3 tools) | `https://printyourduck.com/api/mcp` |
| [Slant 3D](https://www.slant3d.com) | `slant3d` | `direct` | `direct-order` | `fdm` | `none` | US / US | US | Online (10 tools) | `https://www.slant3d.com/mcp` |
| [The Creative Parrot](https://www.thecreativeparrot.co.uk) | `creative-parrot` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (5 tools) | `https://www.thecreativeparrot.co.uk/mcp/` |
| [X3D Studios](https://x3dstudios.com) | `x3d-studios` | `direct` | `cart-url` | `fdm` | `none` | ? / US | US, CA, IN | Online (45 tools) | `https://x3dstudios.com/api/mcp` |
| [Craftcloud](https://craftcloud3d.com) | `craftcloud` | `broker` | `web-quote` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | — | DE | GLOBAL | Web quote | [Quote page](https://craftcloud3d.com/) |
| [JawsTec](https://www.jawstec.com) | `jawstec` | `direct` | `web-quote` | `mjf`, `sls`, `sla`, `dmls` | — | US / US | US | Web quote | [Quote page](https://www.jawstec.com/3d-printing-quote/) |

### PCB Fabrication & PCBA (7)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [AISLER](https://aisler.net) | `aisler` | `broker` | `cart-url` | `pcb`, `pcba` | `oauth` | NL / DE | GLOBAL | Online (auth) | `https://aisler.net/mcp` |
| [AtlasPCB](https://atlaspcb.com) | `atlaspcb` | `broker` | `cart-url` | `pcb`, `pcba` | `api-key` | CN / CN | GLOBAL | `stdio` | `npx -y @atlaspcb/mcp-server` |
| [CircuitHub](https://circuithub.com) | `circuithub` | `direct` | `cart-url` | `pcba` | `oauth` | US / US | GLOBAL | Online (auth) | `https://mcp.circuithub.com/mcp` |
| [CircuitNinja](https://circuitninja.com) | `circuitninja` | `direct` | `cart-url` | `pcb` | `oauth` | CZ / CZ | EU | Online (auth) | `https://circuitninja.com/mcp` |
| [Cu Circuits](https://cucircuits.com) | `cu-circuits` | `direct` | `cart-url` | `pcb`, `3d-printing` | `oauth` | IN / IN | IN | Online (23 tools) | `https://cucircuits.com/mcp` |
| [pcb.dog](https://pcb.dog) | `pcb-dog` | `broker` | `cart-url` | `pcb` | `none` | ? | US, EU | Online (7 tools) | `https://pcb.dog/mcp` |
| [OSH Park](https://oshpark.com) | `oshpark` | `direct` | `web-quote` | `pcb` | — | US / US | GLOBAL | Web quote | [Quote page](https://oshpark.com/) |

### Wire Harnesses & Cable Assemblies (3)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Acorn Harness](https://acornharness.com) | `acorn-harness` | `direct` | `cart-url` | `wire-harness` | `none` | US / US | US | Online (4 tools) | `https://acornharness.com/mcp` |
| [Loombotic](https://loombotic.com) | `loombotic` | `direct` | `cart-url` | `wire-harness` | `oauth` | US / US | US | Online (auth) | `https://mcp.loombotic.com/mcp` |
| [MiniProto](https://www.miniproto.com) | `miniproto` | `direct` | `cart-url` | `wire-harness` | `tiered` | US / US | US | Online (15 tools) | `https://www.miniproto.com/api/mcp` |

### Custom Enclosures & Front Panels (2)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Formlab](https://formlab.ru) | `formlab-ru` | `broker` | `human-quote` | `plastic-enclosures` | `none` | RU / CN, RU | RU | Online (1 tool) | `https://formlab.ru/mcp` |
| [Front Panel Express / Schaeffer AG](https://www.frontpanelexpress.com) | `front-panel-express` | `direct` | `direct-order` | `front-panels`, `enclosures` | `none` | US / DE, US | GLOBAL | `local-app` | `Front Panel Designer v6.6.0+ (built-in local MCP)` |

### Non-Metal Laser Cutting (2)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [FSH Labs](https://www.fshlabs.com) | `fsh-labs` | `direct` | `cart-url` | `laser-cutting`, `laser-marking` | `none` | ? / US | US | Online (16 tools) | `https://www.fshlabs.com/mcp` |
| [Ponoko](https://www.ponoko.com) | `ponoko` | `broker` | `web-quote` | `laser-cutting` | — | US | GLOBAL | Web quote | [Quote page](https://www.ponoko.com/) |

### Raw Material Stock (Cut-to-Size) (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [OnlineMetals](https://www.onlinemetals.com) | `onlinemetals` | `distributor` | `web-quote` | `raw-stock` | — | US | US | Web quote | [Quote page](https://www.onlinemetals.com/) |

### COTS Hardware & Electronic Components (4)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Microchip Technology](https://www.microchip.com) | `microchip` | `distributor` | `catalog-only` | `semiconductors` | `none` | US | GLOBAL | Online (6 tools) | `https://api.microchip.com/mcp/resources` |
| [Next Everything](https://nexteverything.io) | `next-everything` | `broker` | `cart-url` | `electronic-components` | `api-key` | US | GLOBAL | Online (auth) | `https://mcp.nexteverything.io/mcp` |
| [Source Parts](https://source.parts) | `source-parts` | `broker` | `rfq` | `electronic-components` | `oauth` | NL | GLOBAL | Online (auth) | `https://mcp.source.parts/` |
| [McMaster-Carr](https://www.mcmaster.com) | `mcmaster-carr` | `distributor` | `web-quote` | `mechanical-hardware` | — | US | US | Web quote | [Quote page](https://www.mcmaster.com/) |

### Custom Packaging & Stock Boxes (7)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Fold Bury](https://foldbury.com) | `fold-bury` | `direct` | `human-quote` | `custom-packaging` | `none` | US / CN, US | US | Online (7 tools) | `https://foldbury.com/mcp` |
| [Inkable Label Co.](https://inkablelabel.com) | `inkable-label` | `direct` | `cart-url` | `labels-packaging` | `none` | TW / TW | GLOBAL | Online (4 tools) | `https://agents.inkablelabel.com/mcp` |
| [Packpat](https://packpat.com) | `packpat` | `broker` | `cart-url` | `custom-packaging` | `oauth` | JP | US, CA, GB, EU, CH, NO, AU, NZ, JP, KR, SG, IL | Online (auth) | `https://packpat.com/mcp` |
| [Packrift](https://packrift.com) | `packrift` | `distributor` | `cart-url` | `stock-packaging` | `none` | US | US | Online (13 tools) | `https://mcp.packrift.com/mcp` |
| [Pouch.me](https://pouch.me) | `pouch-me` | `direct` | `human-quote` | `flexible-packaging` | `none` | TW / TW | GLOBAL | Online (9 tools) | `https://agents.pouch.me/mcp` |
| [Teal Packaging](https://tealpackaging.com) | `teal-packaging` | `direct` | `human-quote` | `custom-packaging` | `none` | US / AE, CN, PK, US | US, CA, GB, AU, EU | Online (8 tools) | `https://tealpackaging.com/mcp` |
| [Packlane](https://packlane.com) | `packlane` | `direct` | `web-quote` | `custom-packaging` | — | US | US, CA | Web quote | [Quote page](https://packlane.com/) |

### Custom Stickers & Product Labels (4)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Bottle Your Brand](https://www.bottleyourbrand.com) | `bottle-your-brand` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | GLOBAL | Online (7 tools) | `https://mcp.bottleyourbrand.com/mcp` |
| [PrintedSimply](https://printedsimply.com) | `printedsimply` | `direct` | `direct-order` | `stickers-labels`, `posters-magnets` | `tiered` | US / US | US, EU | Online (28 tools) | `https://printedsimply.com/api/mcp` |
| [Sticker Supply Co.](https://www.thestickersupply.com) | `sticker-supply-co` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | US | Online (7 tools) | `https://www.thestickersupply.com/api/mcp` |
| [Sticker Mule](https://www.stickermule.com) | `sticker-mule` | `direct` | `web-quote` | `stickers-labels` | — | US | GLOBAL | Web quote | [Quote page](https://www.stickermule.com/) |

### Manuals, Packaging Sleeves & Commercial Print (1)

| Shop | ID | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP / Quote URL |
|---|---|---|---|---|---|---|---|---|---|
| [Smartpress](https://smartpress.com) | `smartpress` | `direct` | `cart-url` | `commercial-print`, `signage-banners`, `packaging-sleeves` | `none` | US / US | US | Online (31 tools) | `https://mcp.smartpress.com/mcp` |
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
