ifneq ($(and $(HTTPS_PROXY),$(SSL_CERT_FILE)),)
export COMPOSE_FILE ?= compose.yaml:compose.proxy.yaml
endif

.PHONY: up down check check-local eval
CHECKS = python -m pytest -q && ruff check && ruff format --check && pyright

up:
	mkdir -p reports
	docker compose build app
	docker compose up -d --wait --wait-timeout 90 ollama
	docker compose run --rm -T --no-deps app timeout 1200 python -m app.prepare
	docker compose up -d --no-deps --force-recreate --wait --wait-timeout 60 app
	@echo "Abre http://$$(docker compose port app 8000)"

down:
	docker compose down

check:
	mkdir -p reports
	docker compose run --rm -T --build --no-deps app sh -ec '$(CHECKS)'

check-local:
	poetry run sh -ec '$(CHECKS)'

eval: EXPERIMENT = eval.hundred
eval-v6: EXPERIMENT = eval.holdout --panel
eval-v5: EXPERIMENT = eval.holdout --validation
eval-lists: EXPERIMENT = eval.holdout --final
eval-models: EXPERIMENT = eval.holdout
eval-original: EXPERIMENT = eval.run
eval-original: MODEL_ENV = -e MODEL=qwen2.5:0.5b
eval-original: prepare-original
.PHONY: eval-v6 eval-v5 eval-original eval-models eval-lists prepare-original
prepare-original:
	docker compose exec -T -e MODEL=qwen2.5:0.5b app timeout 1200 python -m app.prepare

eval eval-v6 eval-v5 eval-original eval-models eval-lists:
	@revision=$$(git rev-parse HEAD 2>/dev/null || echo unknown); \
	dirty=unknown; \
	if state=$$(git status --porcelain 2>/dev/null); then \
		if [ -n "$$state" ]; then dirty=true; else dirty=false; fi; \
	fi; \
	docker compose exec -T -e CODE_REVISION="$$revision" -e CODE_DIRTY="$$dirty" $(MODEL_ENV) app python -m $(EXPERIMENT)

.PHONY: audit
audit:
	docker compose run --rm -T --no-deps app sh -ec 'python -m eval.report && python -m eval.holdout --audit && python -m eval.holdout --audit --final && python -m eval.holdout --audit --validation && python -m eval.holdout --audit --panel && python -m eval.hundred --audit'

.PHONY: mutate
mutate:
	@docker compose run --rm -T --build --no-deps app python scripts/mutations.py
