# Devpost submission
**Project name:** Beyond Calories — Enough Food, Unequal Health

**Elevator pitch:** Explore why similar food systems have different anaemia outcomes across 178 countries, using graph analytics, machine learning and interactive grain trade simulations.

## About the project

## Inspiration
If two countries have roughly the same amount of food available, shouldn't they have similar nutritional outcomes?

Well, not necessarily.

I came across an interesting discussion about persistent anaemia during a previous datathon. It got me wondering how much we could learn by looking beyond calories and connecting food composition, health outcomes and global trade dependencies.

That's where Beyond Calories began. Inspired by the UN's goals of Zero Hunger and Good Health and Well-being, I wanted to explore these relationships through data rather than look at each indicator in isolation.

## What it does
Beyond Calories is an interactive data exploration platform covering 178 countries and 14 years of observations.

Visitors can:
- Compare national food availability with anaemia prevalence among women.
- Discover countries with similar food profiles but different health outcomes.
- Trace international wheat and maize supply networks.
- Simulate the removal of a supplier to understand direct import exposure.
- Explore statistical associations and machine learning results.

## Why a graph database?
The interesting part isn't just what each country consumes or imports. It's how countries are connected.

Relate connects country-year observations, food groups, similar food profiles and international suppliers in a graph containing 2,605 nodes and 37,734 relationships.

Rather than stopping at a correlation, I wanted users to be able to follow the relationships behind it. For example, which countries have similar food profiles? Which suppliers do they share? How concentrated are their grain imports?

The website runs Relate through WebAssembly directly in the browser, executing Cypher queries without requiring a remote database server or API key. The repository also includes a persistent, single-file Relate database that can be inspected and queried locally.

## What the data revealed
Adding food composition features improved the random forest model's mean absolute error from 7.27 to 6.31 percentage points when evaluated on held-out countries.

Another interesting example emerged from the trade network: approximately 78% of Pakistan's recorded bilateral raw wheat imports in 2023 came from one supplier, the Russian Federation.

These findings illustrate two different dimensions of food systems: nutritional composition and supply dependency. Neither tells the full story on its own.

The results are exploratory. Food availability is not individual food intake, and statistical associations do not establish the causes of anaemia.

## How I built it
The project brings together publicly available data from WHO, FAOSTAT and the World Bank using standardized country and year identifiers.

The pipeline includes data cleaning, feature engineering, exploratory statistical analysis, country-grouped cross-validation, graph construction, Cypher queries and interactive browser-based visualizations.

AI-assisted development supported the implementation. The source code, processed data, methods and persistent database are included for reproducibility.

## Challenges and lessons
One of the biggest challenges was bringing together datasets that described the same countries in very different ways.

Another was figuring out where a graph database actually added value rather than using one for the sake of it.

This project brings together two approaches I wanted to explore: statistical models to identify patterns and graph analytics to understand the connections behind those patterns.

The biggest takeaway? Sometimes the most interesting part of a dataset is not the individual observation, but its relationship to everything else.

## Built with
Python, pandas, NumPy, SciPy, scikit-learn, Relate, Neo4j, Cypher, WebAssembly, JavaScript, HTML, CSS, GitHub Actions, GitHub Pages.

## Additional information
- **Mode:** Single file
- **Path:** data/nutrition.rl
- **Reason:** Single-file mode keeps the entire persistent graph portable and reproducible. Anyone can clone the repository and inspect or query the graph locally without setting up a database server, creating an account or paying for infrastructure.
- **GitHub topics:** relate (required), relate-neo4j-hackathon (recommended).
- **Video:** Record the walkthrough below, or upload the included silent 91-second presentation at demo/Beyond_Calories_Demo.mp4 to a supported video host. Paste its share URL into the Devpost video field.

## Walkthrough script (~90 seconds)

**0–13 sec — Hero and scatterplot**
"Hi, I'm Ananya. If two countries have about the same amount of food available, would you expect similar anaemia rates? That's what I wanted to check with Beyond Calories."

**13–30 sec — Scatterplot; select Pakistan, 2023**
"Here, you can compare 178 countries over 14 years. I'll select Pakistan. Notice how countries with similar calorie availability can still have very different anaemia rates."

**30–50 sec — Graph; point to peers and query**
"Now, here's where it gets interesting. The graph lets me move from Pakistan to countries with similar food profiles and see what connects them. These aren't just decorative lines — Relate is actually running Cypher queries right here in the browser."

**50–70 sec — Supply network; select wheat and remove Russian Federation**
"Next, let's look at wheat. If I remove Pakistan's largest recorded supplier, around 78 percent of its recorded imports are directly exposed. That's not a prediction of a shortage, but it shows how concentrated a supply network can be."

**70–90 sec — Models and GitHub**
"Adding food composition also improved the random forest's error on held-out countries. So calories alone don't tell the full story. Everything is free to explore, and the code, data and persistent Relate graph are available on GitHub. Thanks for watching!"

## Deployment
Repository: https://github.com/ananyamk1/beyond-calories
Live explorer: https://ananyamk1.github.io/beyond-calories/
Deployment status: https://github.com/ananyamk1/beyond-calories/actions/workflows/pages.yml

Before submitting, verify that the public repo contains the topic relate, check that the Pages workflow completed, and test the video share link in a signed-out browser. Do not mark the Devpost public-repo confirmation before publishing and verifying.
