# DataCivicLab — OECD Benchmark
# CLI toolkit del Lab. La memoria DuckDB è controllata da safe_connect
# (lab-connectors) via env DUCKDB_MEMORY_LIMIT (default 2GB).
TOOLKIT ?= toolkit
PYTHON ?= python3
STEP ?= all

# --- Dataset discovery ------------------------------------------------------
DATASETS := $(shell find datasets -name dataset.yml 2>/dev/null | sort)
COMPOSES := $(shell find compose -name dataset.yml 2>/dev/null | sort)

DATASET_BATCH := .tmp/datasets.txt
COMPOSE_BATCH := .tmp/compose.txt
CHECK_BATCH := .tmp/check.txt

config_for = $(firstword $(wildcard datasets/$(1)/dataset.yml compose/$(1)/dataset.yml))

.PHONY: lint test check run run-all run-batch run-compose compose \
        run-raw run-clean run-mart batch-all run/% status/% status \
        generate-fua-lookup generate-geo-lookup pipeline \
        registry registry-write clean clean-runs dashboard help FORCE

FORCE:

$(DATASET_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(DATASETS) > $@

$(COMPOSE_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(COMPOSES) > $@

$(CHECK_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(DATASETS) $(COMPOSES) > $@

# --- Standard interface ------------------------------------------------------

lint:
	ruff check .

test:
	$(PYTHON) -m pytest tests/ -v

check: $(CHECK_BATCH)
	@$(TOOLKIT) run preflight --batch $(CHECK_BATCH)

# --- Pre-run: support files --------------------------------------------------

generate-fua-lookup:
	@if [ ! -f datasets/support/fua_lookup.csv ]; then \
		echo "Generating FUA lookup from OECD API..."; \
		$(PYTHON) scripts/generate_fua_lookup.py; \
	else \
		echo "FUA lookup already exists"; \
	fi

# Lookup geografiche del contratto benchmark (richiedono i clean gia' costruiti).
# L'ordine conta: la sub-nazionale valida i paesi contro geo_lookup.csv.
generate-geo-lookup:
	$(PYTHON) scripts/generate_geo_lookup.py
	$(PYTHON) scripts/generate_geo_subnazionale.py

# --- Run pipeline ------------------------------------------------------------

run: generate-fua-lookup $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step all

# Batch selettivo locale. La pipeline CI usa `run-all`: il compose legge i clean
# di tutti i fratelli, quindi un batch parziale non lo alimenta.
run-batch:
	@test -s batch.txt || { echo "❌ batch.txt vuoto — genera con: make batch-all"; exit 1; }
	@if [ ! -f datasets/support/fua_lookup.csv ]; then \
		echo "Generating FUA lookup from OECD API..."; \
		$(PYTHON) scripts/generate_fua_lookup.py; \
	fi
	@$(TOOLKIT) run --batch batch.txt --step $(STEP)

batch-all:
	@find datasets -name dataset.yml 2>/dev/null | sort > batch.txt
	@echo "📦 $$(grep -c . batch.txt) dataset in batch.txt"

# Il compose legge i clean dei dataset fratelli e le lookup geografiche: va
# dopo `run` e rigenera le lookup a ogni esecuzione (niente file in git).
run-compose: generate-geo-lookup $(COMPOSE_BATCH)
	@if grep -q . $(COMPOSE_BATCH); then \
		$(TOOLKIT) run --batch $(COMPOSE_BATCH) --step all; \
	else \
		echo "Nessun compose dataset"; \
	fi

compose: run-compose

run-all: run run-compose

# --- Fasi del batch (dataset) ------------------------------------------------
# Richiedono gli input del layer in locale: il compose ha una ricetta separata
# (`run-compose`) perché dipende dai clean e dalle lookup geografiche.
run-raw: generate-fua-lookup $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step raw

run-clean: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step clean

run-mart: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step mart

# --- Singolo dataset (dataset o compose) -------------------------------------

run/% run-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	case "$$cfg" in \
		compose/*) \
			$(PYTHON) scripts/generate_geo_lookup.py && \
			$(PYTHON) scripts/generate_geo_subnazionale.py ;; \
		*) \
			if [ ! -f datasets/support/fua_lookup.csv ]; then \
				echo "Generating FUA lookup from OECD API..."; \
				$(PYTHON) scripts/generate_fua_lookup.py; \
			fi ;; \
	esac; \
	$(TOOLKIT) run --config "$$cfg"

status/% status-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	$(TOOLKIT) inspect runs --config "$$cfg"

# --- Pipeline completa: test + run-all ---------------------------------------

pipeline: test run-all
	@echo "✅ Pipeline complete"

# --- Status / diagnostics (riepilogo di tutti i dataset) ---------------------

status:
	@echo "=== Pipeline Status ==="
	@for ds in datasets/*/; do \
		name=$$(basename "$$ds"); \
		last_run=$$(ls -t out/data/_runs/$$name/*/ 2>/dev/null | head -1); \
		if [ -n "$$last_run" ]; then \
			status=$$(cat "out/data/_runs/$$name/$$last_run"/*.json 2>/dev/null | $(PYTHON) -c "import sys,json; d=json.load(sys.stdin); print(d.get('status','?'))" 2>/dev/null || echo "?"); \
			echo "  $$name: $$status"; \
		else \
			echo "  $$name: no runs"; \
		fi \
	done

# --- Registry ---------------------------------------------------------------

registry:
	$(TOOLKIT) registry build --prefix oecd-benchmark

registry-write:
	$(TOOLKIT) registry build --prefix oecd-benchmark --write

# --- Cleanup ----------------------------------------------------------------

clean:
	rm -rf out/data/_runs out/data/probe out/data/raw out/data/clean out/data/mart .tmp/ batch.txt

clean-runs:
	rm -rf out/data/_runs/

# --- Dashboard ---------------------------------------------------------------

dashboard:
	streamlit run dashboard/app.py

help:
	@echo "oecd-benchmark — Makefile (toolkit)"
	@echo ""
	@echo "  make check                       preflight aggregato (dataset + compose)"
	@echo "  make run-all                     lookup FUA → batch dataset → lookup geo → batch compose"
	@echo "  make run                         lookup FUA + batch dataset"
	@echo "  make run-compose | compose       lookup geo + batch compose"
	@echo "  make run-raw|run-clean|run-mart  batch dataset su un solo layer"
	@echo "  make run/<slug>                  pipeline di un dataset/compose (es. run/oecd-tax-revenue)"
	@echo "  make status/<slug>               ultimo run e stato di un dataset"
	@echo "  make batch-all + run-batch       esecuzione selettiva locale da batch.txt"
	@echo "  make test | lint | pipeline      test, ruff, test+run-all"
	@echo "  make registry | registry-write   catalogo artifact"
	@echo "  make clean | clean-runs          pulizia output / run record"
	@echo "  make dashboard                   dashboard Streamlit"
	@echo ""
	@echo "Variabili: STEP=all|raw|clean|mart (run-batch)"
