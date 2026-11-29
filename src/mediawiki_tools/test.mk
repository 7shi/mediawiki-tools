# Manual smoke test of every command. Run in an empty directory:
#   make -f <path>/test.mk DUMP=<path to enwiktionary-*-pages-articles-multistream.xml.bz2>
DUMP ?= $(HOME)/.local/share/mediawiki-tools/downloads/enwiktionary-20260601-pages-articles-multistream.xml.bz2
SRC := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
MWT := uv run --project $(SRC)../.. mediawiki-tools

test:
	$(MWT) db-make $(DUMP)
	sqlite3 enwiktionary.db ".read $(SRC)db.sql"
	sqlite3 enwiktionary.db ".read $(SRC)rank.sql" > rank.tsv
	$(MWT) db-template enwiktionary.db
	$(MWT) search-title enwiktionary.db
	$(MWT) collect-title enwiktionary.db Lojban.txt "^Appendix:Lojban/"
	$(MWT) collect-title enwiktionary.db Klingon.txt "^Appendix:Klingon/"
	$(MWT) collect-title enwiktionary.db Toki_Pona.txt "^Appendix:Toki Pona/"
	$(MWT) collect-lang enwiktionary.db English
	$(MWT) collect-lang enwiktionary.db Russian
	$(MWT) collect-lang enwiktionary.db Arabic Estonian Hebrew Hittite Ido Interlingua Interlingue Novial "Old English" "Old High German" "Old Saxon" Phoenician Vietnamese Volapük Yiddish
