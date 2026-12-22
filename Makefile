.PHONY: up probe ingest rescore map down reset logs smoke test psql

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

logs:
	docker compose logs -f --tail=100

smoke:
	./scripts/smoke.sh

psql:
	docker compose exec db psql -U elenchos -d elenchos

test:
	cd ingest && python3 -m pytest -q
	cd api && python3 -m pytest -q
