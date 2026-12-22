# Operations

## Keeping data fresh

Diavgeia publishes continuously. A weekly incremental run is enough:

```bash
make weekly     # ingest new decisions, rescore, back up
```

### Schedule it in WSL (cron)

```bash
sudo service cron start
crontab -e
```
Add (every Monday at 07:15):
```
15 7 * * 1 cd ~/projects/elenchos && make weekly >> ~/elenchos-weekly.log 2>&1
```
WSL only runs while a WSL window or service is active. If that's unreliable, use Windows Task Scheduler instead
with the action `wsl.exe -d Ubuntu -- bash -lc "cd ~/projects/elenchos && make weekly >> ~/elenchos-weekly.log 2>&1"`.
Docker Desktop must be running at that time.

## Checking on things

| Command | Shows |
|---|---|
| `make status` | download progress per municipality and the last ingest runs |
| `make smoke` | whether the running stack answers correctly |
| `make logs` | container logs |

## Backups and restore

```bash
make backup                          # writes ~/backups/elenchos-YYYY-MM-DD.dump
docker compose exec -T db pg_restore -U elenchos -d elenchos --clean --if-exists < ~/backups/elenchos-2026-12-22.dump
```
Keep a few recent dumps; delete older ones by hand.

## Starting over

`make reset` deletes the database volume. The next `make ingest` downloads everything again (1-2 hours for
Attica), so take a backup first.
