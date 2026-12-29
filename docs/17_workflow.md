# 17. Workflow: how the project runs

*2026-12-28. Describes what is deployed (gold and checks at 9776982) and how a change reaches it. Times are Sydney summer time; cron on the server runs in UTC.*

## One normal day

![One day of the pipeline: what runs all day, the once-a-day chain from the gold build at 10:30 am to the live site at about 12:25 pm, and what happens when a step fails](img/daily-workflow.png)

The whole chain has run without anyone touching it since the 22 Dec publish. On 25 to 28 Dec the site finished deploying between 12:24 and 12:26 pm.

| When (UTC) | Sydney | Step | Where | Command or workflow |
|---|---|---|---|---|
| every 15 to 60 s | all day | Poll 11 realtime feeds (and the static timetable every 6 h), land new snapshots, log every attempt | server | `collector` service, `config/feeds.toml` |
| every 30 s | all day | Turn new raw files into bronze and silver Iceberg tables | server | `worker run --loop 30` (D-061) |
| every 5 min | all day | Watch for silent or empty feeds, low disk, failed gold builds; alert by phone | server cron | `checks watch` (D-034, D-093, D-101) |
| hourly at :20 | all day | Send closed raw hours to S3 and read them back | server cron | `offload upload` (D-026) |
| 00:05 | 11:05 am | Capture and freshness over the last 24 hours | server cron | `checks capture --window 24h` |
| 01:00 | 12:00 pm | Guard, then publish the public extract, daily brief and map replay to S3 | server cron | `scripts/dashboard_publish.sh` (D-086, D-103) |
| about 01:20 | about 12:20 pm | Build the Evidence site and deploy it to Cloudflare Pages, started by the publish | GitHub Actions | `dashboard-deploy.yml` |
| 01:40 | 12:40 pm | Delete raw files older than 3 days that are verified in S3 | server cron | `offload prune --keep 3d` |
| 23:30 | 10:30 am | Build yesterday's service day in gold, test it, run the quality gate | server cron | `scripts/gold_nightly.sh` (D-069, D-072) |

GitHub's own schedule also runs the deploy later in the day as a backup (`37 2` and `43 6` UTC, in practice hours late). It rebuilds the same extract, so it changes nothing.

## When a step fails

| What fails | What happens by itself | What a person does |
|---|---|---|
| A feed goes silent or empty | Polling carries on, every failed attempt is in the manifest, one phone alert and a reminder every 3 hours | Log it in [10_incidents.md](10_incidents.md) |
| The gold build | One alert; the 12 pm publish stops, so the site keeps the last good day. A day that builds but misses a quality bar is still published, and a failed test shows on the Data quality page | Fix, then `scripts/gold_nightly.sh <day>` and `scripts/dashboard_publish.sh <day>` |
| The site deploy | The live site keeps its last version; the schedule tries again later | Read the failed run in GitHub Actions |
| Disk under 10 GB free | One alert. The noon publish needs about 13 GB for a short time, so a brief alert then is expected (I-54) | If it stays low, see [6_deployment.md](6_deployment.md), "Updating an image" |
| A rule turns out wrong | Nothing: the numbers are wrong but reproducible | Fix the rule, rebuild the days; replay older days from S3 first (silver keeps 14 days, D-090) |

## How a change gets there

1. **Branch and pull request.** One branch per piece of work. Results, gates and decisions update the docs and the decks in the same pull request.
2. **Check.** `ruff`, `pytest`, `collector --check-config`, a Docker build and a dashboard build on synthetic data run in CI.
3. **Review.** A second agent reviews large changes read-only; findings and their fixes are recorded in [reviews/](reviews/).
4. **Merge.** Mike merges, after main is merged into the branch and CI is green.
5. **Deploy.** Dashboard changes go live with the next publish. Server changes need Mike's approval naming the host and the commit; the old image is kept under a `pre-<commit>` tag for rollback.
6. **Record.** A decision gets a `D-NNN` row, a problem an `I-NN` row, a phase gate a report.

## Where to read more

- The parts and the on-disk layout: [2_architecture.md](2_architecture.md). Tables and columns: [7_data_model.md](7_data_model.md) and [14_data_dictionary.md](14_data_dictionary.md).
- Setting up the server and its crons: [6_deployment.md](6_deployment.md), [8_offload.md](8_offload.md) and [dashboard/README.md](../dashboard/README.md).

The two diagrams are drawn by `decks/lakehouse/scripts/fig_daily.py` and `fig_arch_detail.py --plain`. Redraw them when a schedule or a part changes.
