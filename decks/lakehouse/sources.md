# Sources

Evidence: measured results to 28 December 2026, mainly the final report R4-01 and docs/reports/content-check-20261228.md; the first sources below were read on 17 November (repo commit 6bf0af2). Plan numbers are labelled as plan. Page faces link only to the public sources below; this file is provenance and is not linked from slides.

| ID | Source | Used on | Notes |
|---|---|---|---|
| repo | [sydney-transit-lakehouse at 6bf0af2](https://github.com/tuannm3812/sydney-transit-lakehouse/tree/6bf0af2): docs/1_brief.md, 2_architecture.md, 3_decisions.md (D-001 to D-020), STATUS.md | Most content slides | Public link used on page faces. Plan sections are cited by name with the brief as their public link. |
| plan | [Sydney Transport Live Lakehouse: Research and Project Plan](sources/sydney-transit-lakehouse-plan.md), Mike, 16 Nov 2026, with `architecture.png` and `phased-plan.png` | All content slides | Source of truth for scope, stack, data model, checks, cost, phases, risks and angles. Figures reproduced unchanged in `assets/project/`. |
| tfnsw-faq | [TfNSW Open Data Hub FAQ](https://opendata.transport.nsw.gov.au/faqs) | live-data | 15 s update statement; CC BY 4.0 licence. Cited via the plan. |
| tfnsw-guide | [TfNSW developer user guide](https://opendata.transport.nsw.gov.au/developers/userguide) | live-data, next | Token registration steps. |
| tfnsw-spec | [TfNSW GTFS and GTFS-R Implementation Specification v2, June 2025](https://opendata.transport.nsw.gov.au/sites/default/files/2025-09/TfNSW%20GTFS%20%20GTFS%20R%20Implementation%20Specification%20v2%20June%202025.pdf) | live-data | Trip updates at least every 10 s. Cited via the plan. |
| forum-quota | [Open Data Forum thread 1006](https://opendataforum.transport.nsw.gov.au/t/intermittent-http-503-response-your-api-quota-or-rate-limit-has-been-exceeded/1006) | quota | Developer-reported ~60,000 requests/day and 5/s; **unconfirmed** until the Phase 0 24-hour report. |
| forum-history | [Open Data Forum: historical GTFS and GTFS-R](https://opendataforum.transport.nsw.gov.au/t/historical-gtfs-and-gtfs-realtime/2052?page=2) | live-data | No public realtime archive. |
| lit | Boudabbous et al. 2026; Sun et al. 2016 (two papers); Moreira-Matias et al. c. 2013 (links on the Sources slide) | gap | Summarised from the plan's literature table; papers not re-read for this deck. |
| phase0 | Phase 0 work thread in this project, 16 Nov 2026 | gates, phase0 | Status of scaffold, collector and checks. Update from the repo's checklist. |
| p15 | `tuannm3812/project-15-strategy` and `ilab-project-15-terminal-bench-harness` AGENTS.md (read 16 Nov 2026) | borrowed | Register-every-claim and frozen-comparison practice. |
| fire | `36126-active-fire-research` README (local checkout, read 16 Nov 2026) | borrowed | STATUS.md + decision log + execution receipts. |
| bde | `uts-deck-kit/assignments/big-data-engineering-assignment-3` brief (local checkout, read 16 Nov 2026) | borrowed, worked | Medallion, SCD2, follow-one-record pattern. |

Cover image and motif are original artwork drawn for this deck (`assets/project/cover-network.png`, `cover-motif.svg`); see DESIGN.project.md.

## Photographs (added 17 Nov 2026)

| File | Source | Licence | Used on |
|---|---|---|---|
| `assets/project/cover-photo-qvb.jpg` | Nick-D, [Bus stops in front of the QVB December 2021](https://commons.wikimedia.org/wiki/File:Bus_stops_in_front_of_the_QVB_December_2021.jpg), Wikimedia Commons, 1280 px copy, cropped to portrait | CC BY-SA 4.0 (the crop is shared under the same licence) | cover |
| `assets/project/poll-timeline-photo.png` (left panel) | Steelkamp, [Macquarie University Station, May 2023 01](https://commons.wikimedia.org/wiki/File:Macquarie_University_Station,_May_2023_01.jpg), Wikimedia Commons, cropped | CC0 | live-data |
| `assets/project/street-bunching.jpg` | -wuppertaler, [AUS Sydney, CBD, York Street 002](https://commons.wikimedia.org/wiki/File:AUS_Sydney,_Central_Business_District,_York_Street_002.jpg), cropped 5:4 | CC BY 4.0 | street |
| `assets/project/street-waiting.jpg` | -wuppertaler, [AUS Sydney, CBD, York Street 008](https://commons.wikimedia.org/wiki/File:AUS_Sydney,_Central_Business_District,_York_Street_008.jpg), cropped 5:4 | CC BY 4.0 | street |
| `assets/project/street-board.jpg` | MDRX, [Central Station Departures Board Sydney](https://commons.wikimedia.org/wiki/File:Central_Station_Departures_Board_Sydney.jpg), cropped 5:4 | CC BY-SA 4.0 | street |

The Metro platform photo (Steelkamp, CC0) was tried on live-data and removed on 17 Nov. Photo credits are on the Photo credits appendix page, not on slide faces.

## Tech logos (assets/logos/)

Official project logos, used only to name the tool at each layer: Python (python.org), Redpanda (redpanda.com brand), Apache Spark and Apache Iceberg (Apache Software Foundation project sites), dbt (dbt Labs), DuckDB (duckdb.org), AWS (Amazon brand), Hetzner (PD-textlogo, Wikimedia Commons File:Logo_Hetzner.svg). Platform comparison marks (slide 33): Snowflake (Wikimedia Commons File:Snowflake_Logo.svg), Databricks (Wikimedia Commons File:Databricks_Logo.png), Google BigQuery (Simple Icons glyph, brand colour #669DF6), DuckDB mark cropped from the DuckDB logo. Trademarks belong to their owners; no endorsement implied.

## Added 17 Nov 2026 (Mike's review of slides 5–10)

| Asset | Source | Licence | Used on |
|---|---|---|---|
| `assets/icons/*.png` | Google Material Symbols (rounded, npm `@material-symbols/svg-400`), rasterised | Apache 2.0 (`assets/icons/LICENSE-material-symbols`) | feeds, modes, categories, timelines |
| `assets/project/stake-hiring.jpg` | [Laptop coding programs (Unsplash)](https://commons.wikimedia.org/wiki/File:Laptop_coding_programs_(Unsplash).jpg), cropped 3:2 | CC0 | stakeholders |
| `assets/project/stake-rider/planner/press.jpg` | removed 17 Nov (reused earlier photos); slide 8 uses Material Symbols tiles until new photos can be fetched | — | stakeholders |
| Prior-work timeline | Google Developers Blog 22 Aug 2011; Streetsblog Mass 11 Aug 2020; Cal-ITP data-infra architecture docs; plan §Academic work | facts only | gap |
| Sydney prior work | Xian et al. 2024, Nature Scientific Data s41597-024-03873-1; TfNSW Open Data Forum threads 2052 (p2) and 5844; GTFS-Observations GitHub README; checked 18 Nov 2026 | facts only | gap |
| `assets/flags/*.png` | flag-icons 7.6.0 (npm), 4x3 SVGs rasterised | MIT (`assets/flags/LICENSE-flag-icons`) | prior work |
| `assets/project/stake-press.jpg` | Michal Bělka, [BBC Broadcasting House newsroom 2013](https://commons.wikimedia.org/wiki/File:BBC_Broadcasting_House_newsroom_2013.jpg), Wikimedia Commons, 960 px copy, cropped and tinted | CC BY-SA 4.0 | stakeholders |
| `assets/project/stake-rider.jpg` | Purplecubeinc, [130 and 140 bus line overcrowding Image 2](https://commons.wikimedia.org/wiki/File:130_and_140_bus_line_overcrowding_Image_2.jpg), Wikimedia Commons, 960 px copy, cropped and tinted | CC BY-SA 4.0 | stakeholders |
| `assets/project/stake-planner.jpg` | AccuCities, [2019 City of London 3D model](https://commons.wikimedia.org/wiki/File:2019_City_of_London_3D_model.jpg), Wikimedia Commons, 960 px copy, cropped and tinted | CC BY-SA 4.0 | stakeholders |
| `assets/project/close-druitt.jpg`, `close-photo.jpg`, `close-photo-crop.jpg` | -wuppertaler, [AUS Sydney, Central Business District, Druitt Street 004](https://commons.wikimedia.org/wiki/File:AUS_Sydney,_Central_Business_District,_Druitt_Street_004.jpg), Wikimedia Commons, 1280 px copy, cropped | CC BY 4.0 | closing |
| `assets/project/tfnsw/mode-*.png`, `tfnsw-logo.png` | © State of New South Wales (Transport for NSW), [Transport Mode Symbols and Pictograms](https://opendata.transport.nsw.gov.au/data/dataset/transport-mode-symbols-and-pictograms), TfNSW Open Data (downloaded 18 Nov 2026; 400 px colour PNGs trimmed; logo rendered from Waratah_TFNSW_Trans_Rel1_Hor_Grad_RGB.eps). Logo use agreed with TfNSW, per Mike, 18 Nov 2026 | CC non-commercial (as listed on the dataset page) | cover, quota, volume |

## Map backgrounds (slides 9 and 29)

Street maps © OpenStreetMap contributors, ODbL (tile.openstreetmap.org standard tiles, fetched once 26 Nov 2026 and cached in scripts/data/tiles; shown in light grey). Route lines and stops from the TfNSW timetable of 23 Nov 2026.

## Platform prices (slide 33, read 24 Nov 2026)

- Snowflake: https://www.snowflake.com/pricing/pricing-guide/ and https://docs.snowflake.com/en/user-guide/cost-understanding-compute
- BigQuery: https://cloud.google.com/bigquery/pricing
- Athena: https://aws.amazon.com/athena/pricing/
- Glue: https://aws.amazon.com/glue/pricing/
- Databricks: https://www.databricks.com/product/pricing (the page is script-rendered, so the rates used come from secondary sources) and https://aws.amazon.com/marketplace/pp/prodview-wtyi5lgtce6n6
