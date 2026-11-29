# Wikipedia/Wiktionary dump download and mediawiki-tools DB indexing.
#
# Dumps and DBs are shared by multiple projects, so they are built in a common location
# (same rule as src/mediawiki_tools/paths.py: $MEDIAWIKI_TOOLS_DATA,
# otherwise ~/.local/share/mediawiki-tools).
#
#   <data>/downloads/<wiki>-<date>-pages-articles-multistream.xml.bz2
#   <data>/db/<wiki>/<wiki>.db
#
# Wikimedia dumps are published per-date (no stable "latest" filename), so
# each wiki's dump date is tracked below via *_DATE variables. Run
# `make dump-dates` to fetch the current values from dumps.wikimedia.org and
# update them here, or override on the command line for one-off use, e.g.:
#   make download ENWIKTIONARY_DATE=20260601

DATA_DIR := $(or $(MEDIAWIKI_TOOLS_DATA),$(HOME)/.local/share/mediawiki-tools)
DOWNLOADS_DIR := $(DATA_DIR)/downloads
DB_DIR := $(DATA_DIR)/db
DB_SQL := $(abspath src/mediawiki_tools/db.sql)
MWT := uv run --project $(CURDIR) mediawiki-tools

DUMP_WIKIS := iowiki enwiktionary frwiktionary iowiktionary eowiktionary

# Latest completed run dates obtained with `make dump-dates` (as of 2026-07-06).
# Dumps are updated, so check the latest values with `make dump-dates` before re-downloading.
IOWIKI_DATE ?= 20260701
ENWIKTIONARY_DATE ?= 20260601
FRWIKTIONARY_DATE ?= 20260601
IOWIKTIONARY_DATE ?= 20260701
EOWIKTIONARY_DATE ?= 20260701

upper = $(shell echo $(1) | tr a-z A-Z)
dump_path = $(DOWNLOADS_DIR)/$(1)-$($(call upper,$(1))_DATE)-pages-articles-multistream.xml.bz2
db_path = $(DB_DIR)/$(1)/$(1).db

.PHONY: all download db dump-index dump-dates clean

all: db

download: $(foreach w,$(DUMP_WIKIS),$(call dump_path,$(w)))

db: $(foreach w,$(DUMP_WIKIS),$(call db_path,$(w)))

# Dump download and DB build (the same rules for each wiki).
# db-make writes intermediate TSVs to the current directory and stores the dump path relative to the DB.
define wiki_rules
$(call dump_path,$(1)):
	mkdir -p $(DOWNLOADS_DIR)
	curl -fSL -o $$@ https://dumps.wikimedia.org/$(1)/$($(call upper,$(1))_DATE)/$$(notdir $$@)

$(call db_path,$(1)): $(call dump_path,$(1))
	mkdir -p $(DB_DIR)/$(1)
	cd $(DB_DIR)/$(1) && $(MWT) db-make $$(abspath $$<)
	cd $(DB_DIR)/$(1) && sqlite3 $(1).db ".read $(DB_SQL)"
endef
$(foreach w,$(DUMP_WIKIS),$(eval $(call wiki_rules,$(w))))

# Fetch the index (rss.xml) into downloads/ to check the date of each wiki's
# "latest" (the most recent actually completed dump).
#
# The top-level date listing at https://dumps.wikimedia.org/<wiki>/ includes runs still
# in progress (incomplete), so just taking the largest date can be wrong (in practice, at the
# time of checking, the latest date directories of enwiktionary/frwiktionary had multistream jobs
# still waiting and the files did not exist). rss.xml under "latest/" always
# points to the date of the most recent completed run, so it is used as the index.
dump-index:
	mkdir -p $(DOWNLOADS_DIR)
	for w in $(DUMP_WIKIS); do \
	  curl -fSL -o $(DOWNLOADS_DIR)/$$w-latest.rss.xml \
	    https://dumps.wikimedia.org/$$w/latest/$$w-latest-pages-articles-multistream.xml.bz2-rss.xml; \
	done
# Extract each wiki's date from the rss.xml fetched by dump-index and print it as *_DATE assignments.
dump-dates: dump-index
	@for w in $(DUMP_WIKIS); do \
	  date=$$(grep -oP "(?<=download.wikimedia.org/$$w/)[0-9]{8}" $(DOWNLOADS_DIR)/$$w-latest.rss.xml | head -1); \
	  echo "$$(echo $$w | tr a-z A-Z)_DATE=$$date"; \
	done

# Remove the DBs (including intermediate TSVs and collect-lang output). Dumps are kept.
clean:
	rm -rf $(DB_DIR)
