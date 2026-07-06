test:
	uv run mediawiki-tools db-make ~/share/wiktionary/enwiktionary-20200501-pages-articles-multistream.xml.bz2
	sqlite3 enwiktionary.db ".read db.sql"
	sqlite3 enwiktionary.db ".read rank.sql" > rank.tsv
	uv run mediawiki-tools db-template enwiktionary.db
	uv run mediawiki-tools search-title enwiktionary.db
	uv run mediawiki-tools collect-title enwiktionary.db Lojban.txt "^Appendix:Lojban/"
	uv run mediawiki-tools collect-title enwiktionary.db Klingon.txt "^Appendix:Klingon/"
	uv run mediawiki-tools collect-title enwiktionary.db Toki_Pona.txt "^Appendix:Toki Pona/"
	uv run mediawiki-tools collect-lang enwiktionary.db English
	uv run mediawiki-tools collect-lang enwiktionary.db Russian
	uv run mediawiki-tools collect-lang enwiktionary.db Arabic Estonian Hebrew Hittite Ido Interlingua Interlingue Novial "Old English" "Old High German" "Old Saxon" Phoenician Vietnamese Volapük Yiddish
