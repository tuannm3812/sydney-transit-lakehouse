# Decks

Slide decks built from this repository's results. Each deck has its own folder: the source and a built PDF are committed, so a pull request shows how the deck changed.

| Deck | Folder | What it is |
|---|---|---|
| Presentation deck | [lakehouse/](lakehouse/) | The project story for hiring managers: problem, design, live results, plan |
| Progress deck | [progress/](progress/) | Every milestone, incident, fix and decision, read from `docs/` |
| Tools deck | [tools/](tools/) | A screenshot of every tool the project runs on, with what we use it for |

**Rule (Mike, 3 Dec 2026):** a pull request that changes a result, status, gate or decision also updates the decks in the same pull request. If a deck cannot be rebuilt in that session, say so in the pull request description.

Output policy: commit the source and the built PDF; HTML builds stay out of git (the presentation deck's is 16 MB and is published as a private Claude artifact instead). Numbers on a slide must already be in this repository: they are registered in each deck's claims register with the commit they came from.
