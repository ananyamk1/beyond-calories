# Beyond Calories
**Enough food. Unequal health.** Trace how food availability, dietary composition, and grain trade intersect with anaemia prevalence in women aged 15–49.

## Use case
National food energy availability cannot fully explain health outcomes. Beyond Calories connects countries, annual food profiles, food groups, comparable dietary peers and bilateral grain suppliers. It lets a user select and compare two countries in the same year, investigate similar food profiles with different anaemia outcomes, trace shared suppliers, and simulate direct import exposure to removal of a supplier. The default Spain–Czechia comparison opens in 2023; the browser queries Relate for both selected profiles. It is an exploratory research prototype, not a causal or clinical decision system.

## How it uses Relate, and why
- **Mode:** single persistent native file, `data/nutrition.rl` (Relate 1.6.0). Single-file mode keeps the entire persistent graph portable and reproducible. Anyone can clone the repository and inspect or query the graph locally without setting up a database server, creating an account or paying for infrastructure.
- **Web mode:** embedded Relate WebAssembly 1.6.0, rebuilding a selected year's graph from the native graph's exported evidence. Queries actually execute in a browser worker. The UI labels any precomputed-export fallback explicitly.
- **Why graph:** same-year comparable profiles and supplier overlap are multi-hop relationships; the graph stores evidence and paths rather than just a country-level table. Each query is parameterized. Food group observations preserve amount, units by property, year, and country. See `graph.py` and `dist/engine.js`.
- **Schema:** `(:Country)-[:HAS_YEAR]->(:Profile)-[:HAS_FOOD]->(:Food)`; `(:Profile)-[:SIMILAR_DIET]->(:Profile)`; `(:Country)-[:IMPORTS_FROM {food,year,tonnes}]->(:Country)`.
- Native store: 2,605 nodes, 37,734 relationships, including 4,064 bilateral raw wheat/maize trade edges.

## Setup and run (free)
Python 3.10+ and a modern browser; no API keys or paid services needed.
```sh
python -m pip install -r requirements.txt
python -m unittest test_graph -v
python query_demo.py --m49 586 --year 2023 --food wheat
python -m http.server 8000 --directory dist
```
Visit http://localhost:8000. Choose a year, a country to explore and a comparison country. The two selected profiles are highlighted on the scatterplot and compared in the health, food composition, peer relationship and (2023 only) trade panels. Use Swap countries to explore either profile in depth. The two Relate implementations are independent: native persistence for judges and a live in-browser graph for visitors. The browser downloads the bundled 9 MB engine and 4.8 MB evidence JSON once; wait for its status message.

## Live demo
[Open Beyond Calories](https://ananyamk1.github.io/beyond-calories/) · [Deployment workflow](https://github.com/ananyamk1/beyond-calories/actions/workflows/pages.yml).

## Data sources and methods
| Source | Use |
|---|---|
| [WHO indicator 8D58801](https://data.who.int/indicators/i/8D58801) | Anaemia in women 15–49, total pregnancy status, country-level estimate and uncertainty bounds |
| [FAOSTAT food balances](https://www.fao.org/faostat/en/#data/FBS) | Energy, food group supply, production, imports, domestic supply |
| [FAOSTAT detailed trade matrix](https://www.fao.org/faostat/en/#data/TM) | Importer-reported 2023 raw wheat (15) and maize (56) quantities in tonnes |
| [World Bank GDP PPP](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD) | Economic context |
| [World Bank sanitation](https://data.worldbank.org/indicator/SH.STA.BASS.ZS) | Basic sanitation access |

Join by UN M49 and year, retain WHO country and TOTAL rows, exclude aggregates. FAO flags retained in long form. Missing outcomes or total calories excluded, predictors imputed inside CV folds. Data source links and exact download URLs are in prepare.py and trade.py. Raw source files not bundled; download on demand. Source data retains original terms (FAO CC BY 4.0; WHO and World Bank attribution/terms apply). This repo includes derived observations, attribution and no personal records.

2,405 matched profiles across 178 countries, 2010–2023; 175 countries in 2023. Spearman correlations in 2023: total energy -0.549, cereal calorie share +0.534, animal-product calorie share -0.652, log GDP -0.645, sanitation -0.599. Associations are unadjusted; repeated country-year rows are not independent. ML: five-fold country-grouped CV; ridge baseline MAE 6.53 pp, with composition 6.35 pp; random forest baseline 7.27 pp, with composition 6.31 pp. No country crosses folds; test is geographic generalization, not future forecasting. Correlations are descriptive, not multiple-testing-adjusted. Peers selected using standardized energy and six food-group shares within the same year, without anaemia. Model features are food composition proxies, NOT micronutrient measurements. Trade exposure = removed supplier tonnes / recorded positive bilateral tonnes; not a shortage forecast.

## Rebuild
```sh
python prepare.py
python trade.py
python analyze.py
# On rebuild only, move the original data/nutrition.rl to a backup first.
python graph.py
```
The FAO trade archive is ~402 MB compressed and ~8.5 GB uncompressed; trade.py reads in chunks, without extracting it to disk. Native tests run against the included persistent store without downloading raw datasets.

## Optional Neo4j AuraDB Free
Connect an empty AuraDB Free instance at https://console.neo4j.io/; export NEO4J_URI, NEO4J_USERNAME and NEO4J_PASSWORD locally (never commit them). Run `python aura_sync.py` to copy the full native graph to Aura using the official driver. This adapter is included but cloud credentials were not available for a live sync. Query in Aura Query or Explore; this is not a requirement for the public app or core Relate project.

## Limitations
Food balances reflect availability, not individual intake or absorption. Animal-product share cannot measure iron or B12; food categories may overlap, so the interface shows selected disjoint groups without forcing a 100% sum. Anaemia is multifactorial, and national estimates do not establish causality or individual risk. Trade is a raw-grain snapshot, not an allocation of imported grain to individual diets; no reallocation, pricing or capacity is modeled. The app does not use an LLM. Cross-sectional descriptive associations are not clinical evidence. AI assistance was used for implementation, statistical analysis and documentation; review the code and findings before presenting.

## Repository and hackathon
Public repository must be tagged **relate** (recommended also **relate-neo4j-hackathon**). Judges can run the smoke test and query demo without credentials. See SUBMISSION.md for the Devpost copy and demo outline.

### Verification
All four native smoke tests passed. The actual deployed WebAssembly worker returned three nearest peers, ten food groups, four wheat suppliers and twelve shared-supplier paths for Pakistan in 2023. In the published app, removing the Russian Federation yields 78.0% direct recorded import exposure (2,031,905 of 2,605,291 tonnes). The online explorer uses free static hosting and local computation. The native store and data pipeline are included for reproducibility, independent of the hosting platform.

## Zero-cost deployment and usage

Core features have no API keys, billing accounts, metered model calls or paid infrastructure. The public browser app executes Relate locally in WebAssembly. The persistent native graph is included and can be queried offline. All core Python dependencies are free/open-source; data is sourced from public official downloads. AuraDB is strictly optional; use only its Free plan if you choose to try it, and do not upgrade. The project includes a GitHub Actions workflow to deploy to GitHub Pages from a public repository on GitHub Free (subject to the service's published usage limits), so the hosted demo does not depend on any paid account or on ChatGPT. Demo video is included in `demo/Beyond_Calories_Demo.mp4`.

## Web integration checks

Optional (free): install Playwright and Chromium, then run the browser tests. The tests validate all 14 years, two-country selection and swap, Spain/Czechia, supplier removal and missing trade, the three navigation sections, mobile overflow, live graph queries, and the integrity of all 2,405 observations.

```sh
python -m pip install playwright
python -m playwright install chromium
python -m unittest test_web -v
```

Set `CHROME_BIN` only if using a separate Chromium executable.
