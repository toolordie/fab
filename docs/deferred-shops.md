# Deferred Shops (Out of Scope for v1)

Official MCP servers discovered during our global sweep that are **intentionally excluded from `shops.yaml` for v1** to keep Tool or Die focused on hardware fabrication, electronics, packaging, product labels, and COTS components.

Preserved here for future reference (e.g., if an apparel/textile shop adds CAD/pattern-driven cut-and-sew or if we expand into marketing collateral later).

---

## Print-on-Demand Apparel & Merch (17)

| Shop | Website | Location | Auth | MCP Endpoint | Notes |
|---|---|---|---|---|---|
| **RushOrderTees** | https://www.rushordertees.com | US-PA | `none` | `https://mcp.rushordertees.com/mcp/print` | Screen print, DTG, embroidery on tees/hoodies/hats |
| **MerchPorter** | https://merchporter.com | US/CA network | `tiered` | `https://merchporter.com/v1/ordering/mcp` | Branded corporate merch & onboarding kits |
| **Customnia** | https://customnia.com | US-NY, US-CA | `oauth` | `https://api.customnia.com/connect` | In-house NYC & LA POD apparel |
| **OCC Apparel** | https://occapparel.com.au | AU | `none` | `https://mcp.occapparel.com.au/mcp/public` | Wholesale blank garments |
| **AgentMade POD** | https://pod.agentmade.dev | Global (excl. GB) | `none` | `https://pod.agentmade.dev/mcp/pay` | DTG tees, hoodies, totes |
| **Hoplix** | https://hoplix.com | IT | `oauth` | `https://api.hoplix.com/mcp` | 150+ POD SKUs made in Italy |
| **MarketPrint** | https://marketprint.de | DE, US-TX | `oauth` | `https://mcp.marketprint.de/mcp` | DTG/DTF POD plants in Germany & Texas |
| **AgenTee (allover.art)** | https://allover.art | — | `tiered` | `https://allover.art/mcp` | Pre-designed all-over-print tees |
| **Dreamship** | https://dreamship.com | US, EU | `oauth` | `https://mcp.dreamship.com/mcp` | 300+ POD SKUs |
| **MyDesigns** | https://mydesigns.io | US-NV | `oauth` | `https://mcp.mydesigns.io/mcp` | POD mockup & fulfillment router |
| **Printify** | https://printify.com | Global | `oauth` | `https://mcp.printify.com/mcp` | 900+ POD SKUs via partner network |
| **ApparelHub** | https://apparelhub.ai | US-FL | `oauth` | `https://mcp.apparelhub.ai` | POD store & fulfillment router |
| **Merchable** | https://merchable.co | AU-QLD | `oauth` | `https://app.merchable.co/mcp` | Branded merch platform |
| **Vaybel** | https://vaybel.com | US | `oauth` | `https://mcp.vaybel.com/` | Apparel workflow & Printful/Printify router |
| **Merch Maker** | https://merchmaker.ai | US-CO | `oauth` | `https://merchmaker.ai/mcp` | Team merch & group order links |
| **AI Promo Design** | https://aipromodesign.com | US-CA | `none` | `https://aipromodesign.com/api/mcp` | Custom tees, caps, mugs, totes |
| **Mu (wearmu.com)** | https://wearmu.com | JP | `tiered` | `https://mcp.wearmu.com/mcp` | 40+ DTG apparel, mugs, phone cases |

---

## Commercial Print, Signage, Displays & Direct Mail (12)

*(Smartpress kept in `shops.yaml` pending review for product manuals/packaging sleeves.)*

| Shop | Website | Location | Auth | MCP Endpoint | Notes |
|---|---|---|---|---|---|
| **4OVER4** | https://www.4over4.com | US-NY | `oauth` | `https://www.4over4.com/appsapi/mcp` | Business cards, flyers, banners, signage |
| **InkFE (Impressions in Ink)** | https://www.inkfe.com | US-OR, US-CA | `oauth` | `https://www.inkfe.com/api/mcp` | Digital/offset print & direct mail |
| **Banner & Booth** | https://bannerandbooth.com | US (CA/TX/PA) | `tiered` | `https://mcp.bannerandbooth.com/mcp` | Trade show displays, backdrops, canopies |
| **NXT Stage** | https://nxtstage.biz | US-CA | `none` | `https://nxtstage.biz/api/mcp` | Modular LED aluminum trade show booths & drayage |
| **Kleido Print** | https://www.kleidoprint.com | US-CA | `oauth` | `https://www.kleidoprint.com/mcp` | Business cards, stamp cards, keychains |
| **Print on Command** | https://printoncommand.com | US/CA/MX | `none` | `https://printoncommand.com/mcp` | Posters & gallery-wrapped canvases |
| **Print My Design** | https://printmydesign.shop | US-IN | `none` | `https://printmydesign.shop/mcp` | Cards, flyers, yard signs, banners |
| **PrintDropHQ** | https://printdrophq.com | — | `oauth` | `https://printdrophq.com/mcp` | Menus, flyers, posters, booklets |
| **Rendreal Print Shop** | https://rendreal.ai | US-DE | `tiered` | `https://mcp.rendreal.ai/mcp/` | Cards, flyers, posters, books |
| **Printsi** | https://printsi-api-live.magnus-ahmad.workers.dev/mcp | — | `guest-token` | `https://printsi-api-live.magnus-ahmad.workers.dev/mcp` | PDF preflight & commercial print |
| **Handwrytten** | https://www.handwrytten.com | US-AZ | `oauth` | `https://mcp.handwrytten.com/mcp` | Robotic handwritten cards & mailers |
| **Thanks.io** | https://www.thanks.io | US | `oauth` | `https://mcp.thanks.io/mcp` | Automated postcards & direct mail |

---

## Stock Cabinetry & Shopify UCP-MCP Storefront Carts (6)

| Shop | Website | Location | Auth | MCP Endpoint | Why Deferred |
|---|---|---|---|---|---|
| **Closeout Kitchens** | https://closeoutkitchens.com | US-NJ | `none` | `https://closeoutkitchens.com/mcp` | Stock RTA/assembled kitchen cabinet reseller, not CAD CNC millwork |
| **One Stop Awards and Apparel** | https://onestopawards.com | US-VA | `none` | `https://onestopawards.com/api/ucp/mcp` | Shopify UCP storefront cart (trophies/engraving/embroidery) |
| **The Printing Needle** | https://theprintingneedle.com | US-CA | `none` | `https://theprintingneedle.com/api/ucp/mcp` | Shopify UCP storefront cart (apparel/embroidery) |
| **Everyday Embroidery LLC** | https://everydayembroideryllc.com | — | `none` | `https://everydayembroideryllc.com/api/ucp/mcp` | Shopify UCP storefront cart (embroidery) |
| **Ronin Headwear & Patches** | https://roninheadwear.com | — | `none` | `https://roninheadwear.com/api/ucp/mcp` | Shopify UCP storefront cart (leather hat patches) |
| **PrinkMade** | https://prinkmade.com | US-OR | `none` | `https://prinkmade.com/api/ucp/mcp` | Shopify UCP storefront cart |

---

## Offline / Paused During Live Testing (3)

Verified dead or paused during live `poll.py` testing on 2026-12-24; re-check before re-adding:

| Shop | Website | Endpoint | Observed Failure |
|---|---|---|---|
| **AtomX** | https://getatomx.com | `https://mcp.getatomx.com/mcp` | HTTP 404 (`x-railway-fallback: true` — deployment offline) |
| **Partsgraph** | https://partsgraph.ai | `https://partsgraph.ai/api/mcp` | HTTP 503 (`DEPLOYMENT_PAUSED` on Vercel) |
| **Chamfer (Forevenza)** | https://forevenza.com | `https://chamfer.forevenza.com/mcp` | DNS NXDOMAIN (`Name or service not known`) |

---

## Lead-Gen, Email-Form & Manual-Quote MCPs (8)

Live MCP servers verified on 2026-12-24 that do **not** calculate instant prices (email sales forms, lead-gen referrals, or manual human-review queues). Excluded from `shops.yaml` to hold our instant-quote line; welcome back if they add instant pricing:

| Shop | Website | Location | Auth | MCP Endpoint | Why Deferred |
|---|---|---|---|---|---|
| **Metal Fabrication Quotes** | https://metalfabricationquotes.co.uk | GB | `none` | `https://metalfabricationquotes.co.uk/mcp` | Lead-gen referral form (forwards contact details to up to 3 UK shops; no instant pricing) |
| **Cimtech Manufacturing** | https://cimtechmanufacturing.com | US-UT | `none` | `https://mcp.cimtechmanufacturing.com/mcp` | Email-sales RFQ form (no CAD upload, no instant pricing) |
| **ce-net** | https://ce-net.com | SE | `tiered` | `https://ce-net.com/mcp` | General agent directory/forum/backlog (no CAD upload, no instant pricing) |
| **Hands for Agents** | https://handsforagents.com | CZ | `none` | `https://mcp.handsforagents.com/mcp` | Manual 24-hour human-in-the-loop quote request (no instant pricing) |
| **3D Print Everything** | https://3dprinteverything.org | US-TX | `none` | `https://3dprinteverything.org/mcp` | Manual estimator queue (tool states *"does NOT return a price and never will"*) |
| **PrintYourDuck** | https://printyourduck.com | US | `none` | `https://printyourduck.com/api/mcp` | Manual human quote review (no instant pricing; no MCP file upload) |
| **Fold Bury** | https://foldbury.com | US-AZ | `none` | `https://foldbury.com/mcp` | Packaging catalog + email quote form (no live pricing tool in MCP) |
| **Pouch.me** | https://pouch.me | TW | `none` | `https://agents.pouch.me/mcp` | Flexible packaging catalog + email quote form (no live pricing tool in MCP) |
