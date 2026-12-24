# Tool or Die (`/fab`) — Instant-Quote Manufacturing MCP Directory

A clean, agent-ready directory of **official Model Context Protocol (MCP) servers** for instant-quote physical manufacturing shops, print farms, PCB fabs, wire harness shops, enclosures, packaging/label suppliers, and COTS component platforms worldwide.

Built and maintained by **Tool or Die** so you can go from AI CAD to physical parts without hunting through generic registries.

## Install as an Agent Skill

```bash
npx skills add toolordie/fab
```

Or clone/copy this repository (`SKILL.md`, `directory.json`, `shops.yaml`, and `cache/`) into your agent's skills directory.

When invoked (`/fab`), your agent will:
1. Read `directory.json` (~55 KB, every shop's capabilities + live status) to match your part's process, file format, shipping region, and domestic-manufacturing needs.
2. Open `cache/<shop-id>.json` only for the 1–3 matching shops to inspect full MCP schemas and cached materials/options.
3. Ask you before connecting to any remote shop MCP or uploading CAD files.
4. Either hand you the exact `mcp.json` / `claude mcp add` snippet to connect natively, or query open Streamable HTTP MCP endpoints immediately without restarting your editor.

## How This Repo Works

- **[`shops.yaml`](./shops.yaml)** — Human-edited source of truth (official vendor MCPs only; ISO 3166 geography, SI `mm` units, never guessing unverified countries).
- **[`schema/shops.schema.json`](./schema/shops.schema.json)** — JSON Schema Draft 2020-12 enforced in CI on every pull request.
- **[`directory.json`](./directory.json)** — Compact merged index (~55 KB) combining `shops.yaml` with live liveness status for fast routing on any model.
- **[`status.json`](./status.json)** & **[`cache/<shop-id>.json`](./cache/)** — Auto-refreshed on every merge to `shops.yaml` and every 6 hours via GitHub Actions (`initialize` → `tools/list` → optional read-only capability tools), committing **only** when status, tools, or capabilities actually change.

## Official Shop Directory

> Automatically synced from `shops.yaml` and `status.json`. Want to add a shop? See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

<!-- SHOPS_TABLE:START -->
**67 official MCP shops** across **13 categories** (63 verified online on last poll). *(`?` in HQ / Made In or Ships To means unverified — we never guess geography.)*

| Shop | Category | Type | Checkout | Processes | Auth | HQ / Made In | Ships To | Status | MCP Endpoint |
|---|---|---|---|---|---|---|---|---|---|
| [3D Farmen](https://3dfarmen.no) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (11 tools) | `https://mcp.3dfarmen.no/api/mcp` |
| [3D Print Everything](https://3dprinteverything.org) | `3d-printing` | `direct` | `human-quote` | `fdm`, `sla`, `sls`, `dmls` | `none` | ? / US | US | Online (6 tools) | `https://3dprinteverything.org/mcp` |
| [3D Printer on Demand](https://3dprinterondemand.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (13 tools) | `https://3dprinterondemand.com/api/mcp` |
| [3D Services USA](https://3dservicesusa.com) | `3d-printing` | `direct` | `cart-url` | `fdm`, `sla` | `tiered` | ? / US | US | Online (5 tools) | `https://3dservicesusa.com/mcp` |
| [3Descu](https://3descu.com) | `3d-printing` | `direct` | `cart-url` | `fdm`, `sla` | `none` | RO / RO | EU | Online (4 tools) | `https://zzamnvhadwibvafqcfpd.supabase.co/functions/v1/mcp` |
| [3DNow](https://3dnow.uk) | `3d-printing` | `direct` | `direct-order` | `fdm` | `oauth` | ? / GB | GB | Online (auth) | `https://3dnow.uk/mcp` |
| [Agent Print Desk](https://agentprintdesk.com) | `3d-printing` | `broker` | `direct-order` | `fdm`, `sla`, `sls`, `mjf`, `dmls` | `api-key` | ? / US | US | Online (11 tools) | `https://agentprintdesk.com/mcp` |
| [Aiurion](https://aiurion.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `guest-token` | US / US | US | Online (14 tools) | `https://aiurion.com/api/agent/v1/mcp` |
| [BrallyWorks](https://brallyworks.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (7 tools) | `https://www.brallyworks.com/mcp` |
| [Formada3D](https://formada3d.com) | `3d-printing` | `direct` | `cart-url` | `fdm`, `sla`, `sls` | `none` | AU / AU | AU | Online (35 tools) | `https://mcp.formada3d.com/` |
| [FormNord](https://formnord.no) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | NO / NO | NO | Online (6 tools) | `https://formnord.no/mcp` |
| [Foundri Labs](https://www.foundrilabs.com) | `3d-printing` | `direct` | `human-quote` | `fdm`, `sla` | `none` | ? / US | US-CA, US-OR, US-WA | Online (3 tools) | `https://www.foundrilabs.com/mcp` |
| [HardCopy Labs](https://hardcopylabs.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | US / US | US | Online (5 tools) | `https://mcp.hardcopylabs.com/mcp` |
| [Hark Tech 3D Printing](https://harktech.co.uk) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (9 tools) | `https://harktech.co.uk/mcp` |
| [IDO 3D Printing](https://ido3dprint.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / KR | KR | `stdio` | `npx -y ido3dprint-mcp` |
| [Mandarin 3D](https://mandarin3d.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / US | US | Online (7 tools) | `https://mandarin3d.com/mcp` |
| [Mano detale](https://www.manodetale.lt) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | LT / LT | LT | Online (2 tools) | `https://www.manodetale.lt/api/mcp` |
| [Phoenix Additive](https://phoenixadditive.co.uk) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | GB / GB | GB | Online (4 tools) | `https://phoenixadditive.co.uk/mcp/` |
| [PLAPANG](https://plapang.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `oauth` | KR / KR | KR | Online (auth) | `https://mcp.plapang.com` |
| [ply 3D Printing](https://www.plyparts.com) | `3d-printing` | `direct` | `cart-url` | `fdm`, `sla` | `none` | US / US | US | Online (9 tools) | `https://www.plyparts.com/mcp` |
| [Printlooper](https://printlooper.com) | `3d-printing` | `broker` | `cart-url` | `fdm`, `sla` | `oauth` | US / US | US | Online (45 tools) | `https://api.printlooper.com/mcp` |
| [PrintYourDuck](https://printyourduck.com) | `3d-printing` | `broker` | `human-quote` | `fdm`, `sla` | `none` | US | US, CA, EU | Online (3 tools) | `https://printyourduck.com/api/mcp` |
| [Slant 3D](https://www.slant3d.com) | `3d-printing` | `direct` | `direct-order` | `fdm` | `none` | US / US | US | Online (10 tools) | `https://www.slant3d.com/mcp` |
| [The Creative Parrot](https://www.thecreativeparrot.co.uk) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / GB | GB | Online (5 tools) | `https://www.thecreativeparrot.co.uk/mcp/` |
| [X3D Studios](https://x3dstudios.com) | `3d-printing` | `direct` | `cart-url` | `fdm` | `none` | ? / US | US, CA, IN | Online (45 tools) | `https://x3dstudios.com/api/mcp` |
| [Digital Metal](https://www.digitalmetal.io) | `casting` | `direct` | `cart-url` | `investment-casting` | `none` | US / US | US | Online (29 tools) | `https://www.digitalmetal.io/api/v1/mcp` |
| [Cimtech Manufacturing](https://cimtechmanufacturing.com) | `cnc` | `direct` | `rfq` | `cnc-milling`, `metal-fab` | `none` | US / US | ? | Online (4 tools) | `https://mcp.cimtechmanufacturing.com/mcp` |
| [KinetiCAD](https://kineticad.ai) | `cnc` | `broker` | `human-quote` | `cnc-milling`, `cnc-turning` | `none` | ? / US | US | Online (4 tools) | `https://get.kineticad.ai/mcp` |
| [Smartpress](https://smartpress.com) | `commercial-print` | `direct` | `cart-url` | `commercial-print`, `signage-banners`, `packaging-sleeves` | `none` | US / US | US | Online (31 tools) | `https://mcp.smartpress.com/mcp` |
| [Microchip Technology](https://www.microchip.com) | `cots-components` | `distributor` | `catalog-only` | `semiconductors` | `none` | US | GLOBAL | Online (6 tools) | `https://api.microchip.com/mcp/resources` |
| [Next Everything](https://nexteverything.io) | `cots-components` | `broker` | `cart-url` | `electronic-components` | `api-key` | US | GLOBAL | Online (auth) | `https://mcp.nexteverything.io/mcp` |
| [Source Parts](https://source.parts) | `cots-components` | `broker` | `rfq` | `electronic-components` | `oauth` | NL | GLOBAL | Online (auth) | `https://mcp.source.parts/` |
| [Formlab](https://formlab.ru) | `enclosures` | `broker` | `human-quote` | `plastic-enclosures` | `none` | RU / CN, RU | RU | Online (1 tool) | `https://formlab.ru/mcp` |
| [Front Panel Express / Schaeffer AG](https://www.frontpanelexpress.com) | `enclosures` | `direct` | `direct-order` | `front-panels`, `enclosures` | `none` | US / DE, US | GLOBAL | `local-app` | `Front Panel Designer v6.6.0+ (built-in local MCP)` |
| [FSH Labs](https://www.fshlabs.com) | `laser-nonmetal` | `direct` | `cart-url` | `laser-cutting`, `laser-marking` | `none` | ? / US | US | Online (16 tools) | `https://www.fshlabs.com/mcp` |
| [Agentic Fabrication Network](https://agenticfabricationnetwork.ai) | `multi-process` | `broker` | `direct-order` | `cnc`, `sheet-metal`, `fdm`, `sla`, `decals` | `api-key` | US | US | Online (23 tools) | `https://agenticfabricationnetwork.ai/mcp` |
| [ce-net](https://ce-net.com) | `multi-process` | `broker` | `rfq` | `cnc`, `3d-printing`, `injection-molding`, `sheet-metal`, `pcba` | `tiered` | SE | GLOBAL | Online (14 tools) | `https://ce-net.com/mcp` |
| [Cliff](https://api.cliff.ai) | `multi-process` | `broker` | `cart-url` | `cnc`, `cots-bom` | `tiered` | ? | ? | `stdio` | `npx -y @cliff-hq/mcp` |
| [EveryMkr](https://everymkr.com) | `multi-process` | `broker` | `cart-url` | `cnc`, `sheet-metal`, `3d-printing`, `pcb`, `packaging` | `none` | US | ? | Online (7 tools) | `https://mcp.everymkr.com/mcp` |
| [Hands for Agents](https://handsforagents.com) | `multi-process` | `broker` | `human-quote` | `fdm`, `cnc`, `sheet-metal`, `assembly-inspection` | `none` | CZ / CZ | GLOBAL | Online (5 tools) | `https://mcp.handsforagents.com/mcp` |
| [Maglev](https://trymaglev.com) | `multi-process` | `broker` | `rfq` | `cnc`, `sheet-metal`, `injection-molding`, `casting`, `wire-harness` | `tiered` | US | US | Online (13 tools) | `https://trymaglev.com/mcp` |
| [Make Parts Now](https://makepartsnow.com) | `multi-process` | `direct` | `direct-order` | `cnc`, `sls`, `fdm` | `tiered` | ? / US | US | Online (18 tools) | `https://makepartsnow.com/mcp` |
| [PartPacket](https://partpacket.com) | `multi-process` | `broker` | `human-quote` | `fdm`, `sheet-metal`, `cnc`, `pcb` | `tiered` | SG | ? | Online (6 tools) | `https://partpacket.com/mcp` |
| [Summonmade](https://summonmade.com) | `multi-process` | `broker` | `cart-url` | `pcb`, `pcba`, `cnc`, `sheet-metal`, `sls`, `mjf`, `sla`, `dmls`, `mechanical-hardware` | `tiered` | ? | US, GB, EU | Online (48 tools) | `https://summonmade.com/mcp` |
| [Fold Bury](https://foldbury.com) | `packaging` | `direct` | `human-quote` | `custom-packaging` | `none` | US / CN, US | US | Online (7 tools) | `https://foldbury.com/mcp` |
| [Inkable Label Co.](https://inkablelabel.com) | `packaging` | `direct` | `cart-url` | `labels-packaging` | `none` | TW / TW | GLOBAL | Online (4 tools) | `https://agents.inkablelabel.com/mcp` |
| [Packpat](https://packpat.com) | `packaging` | `broker` | `cart-url` | `custom-packaging` | `oauth` | JP | US, CA, GB, EU, CH, NO, AU, NZ, JP, KR, SG, IL | Online (auth) | `https://packpat.com/mcp` |
| [Packrift](https://packrift.com) | `packaging` | `distributor` | `cart-url` | `stock-packaging` | `none` | US | US | Online (13 tools) | `https://mcp.packrift.com/mcp` |
| [Pouch.me](https://pouch.me) | `packaging` | `direct` | `human-quote` | `flexible-packaging` | `none` | TW / TW | GLOBAL | Online (9 tools) | `https://agents.pouch.me/mcp` |
| [Teal Packaging](https://tealpackaging.com) | `packaging` | `direct` | `human-quote` | `custom-packaging` | `none` | US / AE, CN, PK, US | US, CA, GB, AU, EU | Online (8 tools) | `https://tealpackaging.com/mcp` |
| [AISLER](https://aisler.net) | `pcb-electronics` | `broker` | `cart-url` | `pcb`, `pcba` | `oauth` | NL / DE | GLOBAL | Online (auth) | `https://aisler.net/mcp` |
| [AtlasPCB](https://atlaspcb.com) | `pcb-electronics` | `broker` | `cart-url` | `pcb`, `pcba` | `api-key` | CN / CN | GLOBAL | `stdio` | `npx -y @atlaspcb/mcp-server` |
| [CircuitHub](https://circuithub.com) | `pcb-electronics` | `direct` | `cart-url` | `pcba` | `oauth` | US / US | GLOBAL | Online (auth) | `https://mcp.circuithub.com/mcp` |
| [CircuitNinja](https://circuitninja.com) | `pcb-electronics` | `direct` | `cart-url` | `pcb` | `oauth` | CZ / CZ | EU | Online (auth) | `https://circuitninja.com/mcp` |
| [Cu Circuits](https://cucircuits.com) | `pcb-electronics` | `direct` | `cart-url` | `pcb`, `3d-printing` | `oauth` | IN / IN | IN | Online (23 tools) | `https://cucircuits.com/mcp` |
| [pcb.dog](https://pcb.dog) | `pcb-electronics` | `broker` | `cart-url` | `pcb` | `none` | ? | US, EU | Online (7 tools) | `https://pcb.dog/mcp` |
| [Fabworks](https://www.fabworks.com) | `sheet-metal` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `oauth` | US / US | US, CA | Online (auth) | `https://api.fabworks.com/mcp` |
| [KERF](https://kerf.au) | `sheet-metal` | `direct` | `cart-url` | `sheet-metal`, `waterjet` | `oauth` | AU / AU | AU | Online (auth) | `https://kerf.au/mcp` |
| [Metal Fabrication Quotes](https://metalfabricationquotes.co.uk) | `sheet-metal` | `broker` | `rfq` | `sheet-metal` | `none` | ? / GB | GB | Online (3 tools) | `https://metalfabricationquotes.co.uk/mcp` |
| [OSH Cut](https://www.oshcut.com) | `sheet-metal` | `direct` | `cart-url` | `sheet-metal`, `tube-laser`, `tube-bending` | `none` | US / US | US, CA | Online (25 tools) | `https://app.oshcut.com/api/mcp` |
| [RMFG](https://www.rmfg.com) | `sheet-metal` | `direct` | `cart-url` | `sheet-metal`, `tube-laser` | `tiered` | US / US | US | Online (21 tools) | `https://api.rmfg.com/mcp` |
| [Bottle Your Brand](https://www.bottleyourbrand.com) | `stickers-labels` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | GLOBAL | Online (7 tools) | `https://mcp.bottleyourbrand.com/mcp` |
| [PrintedSimply](https://printedsimply.com) | `stickers-labels` | `direct` | `direct-order` | `stickers-labels`, `posters-magnets` | `tiered` | US / US | US, EU | Online (28 tools) | `https://printedsimply.com/api/mcp` |
| [Sticker Supply Co.](https://www.thestickersupply.com) | `stickers-labels` | `direct` | `cart-url` | `stickers-labels` | `none` | US / US | US | Online (7 tools) | `https://www.thestickersupply.com/api/mcp` |
| [Acorn Harness](https://acornharness.com) | `wire-harness` | `direct` | `cart-url` | `wire-harness` | `none` | US / US | US | Online (4 tools) | `https://acornharness.com/mcp` |
| [Loombotic](https://loombotic.com) | `wire-harness` | `direct` | `cart-url` | `wire-harness` | `oauth` | US / US | US | Online (auth) | `https://mcp.loombotic.com/mcp` |
| [MiniProto](https://www.miniproto.com) | `wire-harness` | `direct` | `cart-url` | `wire-harness` | `tiered` | US / US | US | Online (15 tools) | `https://www.miniproto.com/api/mcp` |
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
