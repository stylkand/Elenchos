.PHONY: up probe ingest rescore map down reset logs smoke test psql help backup status weekly check

up:            ## build and start db, api, web
	docker compose up -d --build

probe:         ## fetch a few real Diavgeia decisions and show their structure (no database writes)
	docker compose run --rm --build ingest python -m elenchos_ingest.probe

ingest:        ## download decisions (incremental) and compute scores
	docker compose run --rm --build ingest

rescore:       ## recompute scores from data already downloaded
	docker compose run --rm --build ingest python -m elenchos_ingest.run --score-only

map:           ## (re)load municipality borders for the map, without downloading decisions
	docker compose run --rm --build ingest python -m elenchos_ingest.run --boundaries-only

down:          ## stop containers (keeps data)
	docker compose down

reset:         ## stop containers and delete the database volume
	docker compose down -v

logs:          ## follow container logs
	docker compose logs -f --tail=100

smoke:         ## end-to-end check of the running stack
	./scripts/smoke.sh

psql:          ## open a SQL prompt in the database
	docker compose exec db psql -U elenchos -d elenchos

test:          ## unit tests (needs python3 + pytest + starlette + httpx)
	cd ingest && python3 -m pytest -q
	cd api && python3 -m pytest -q

check: test    ## everything CI checks that doesn't need Docker or Postgres
	node --check web/public/app.js
	node scripts/check_i18n.mjs
	python3 scripts/check_links.py
	bash -n scripts/*.sh

weekly:        ## fetch new decisions, rescore and back up (for a scheduled job)
	./scripts/weekly.sh

status:        ## show download progress and the last ingest runs
	./scripts/status.sh

backup:        ## dump the database to ~/backups
	./scripts/backup.sh

help:          ## list commands
	@awk -F':.*## ' '/^[a-z-]+:.*## /{printf "  make %-9s %s\n", $$1, $$2}' Makefile
