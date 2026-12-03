# mediawiki-tools

Tools for efficiently parsing, extracting, and investigating Wikipedia and Wiktionary dump data (multistream-compressed XML files), and a library for using them from programs. Licensed under CC0 ([LICENSE](LICENSE)).

## Origin

This package is the Python successor of [`python/tools`](https://github.com/7shi/wiktionary-tools/tree/master/python/tools) in [wiktionary-tools](https://github.com/7shi/wiktionary-tools). The standalone scripts there (`db-make.py`, `collect-lang.py`, `mediawiki.py`, ...) were turned into an installable package with a single `mediawiki-tools` CLI, a shared data directory for dumps and DBs, and tests.

## Requirements

- Python >= 3.13
- `sqlite3` command (to load the intermediate TSVs into a DB) and `curl` (for `make download`)

## Installation

### As a library

To use mediawiki-tools as a library in your project:

```bash
uv add https://github.com/7shi/mediawiki-tools.git
uv add "mediawiki-tools[lua] @ git+https://github.com/7shi/mediawiki-tools.git"   # with Lua module support (lupa)
```

### As a command

To install the `mediawiki-tools` command once, independent of any project:

```bash
uv tool install git+https://github.com/7shi/mediawiki-tools.git
```

### For development

To download and develop the project (the `Makefile` for dumps and DBs is part of the repository):

```bash
git clone https://github.com/7shi/mediawiki-tools.git
cd mediawiki-tools
uv sync
uv run pytest     # tests on synthetic data (no dump needed)
```

Changes are recorded in [CHANGELOG.md](CHANGELOG.md).

## Usage

The CLI is `mediawiki-tools <COMMAND>` (`uv run mediawiki-tools <COMMAND>` inside a project that depends on it); `--help` on each command shows its options, and `mediawiki-tools --version` shows the installed version.

| Command | Purpose |
|---|---|
| `db-make` | Build the seek index (intermediate TSVs) from a multistream dump; load them with `sqlite3 <wiki>.db ".read db.sql"` |
| `db-template` | Dump the index tables of a DB (smoke test) |
| `collect-lang` | Extract the sections of given languages from a Wiktionary DB into `<Language>.txt` (`--etymology`: only the Etymology sections, into `<Language>.etymology.txt`; `-o DIR`: output directory) |
| `collect-title` | Extract pages whose titles match a regular expression |
| `search-title` | Aggregate title prefixes; with terms, search titles ignoring diacritics, modifier letters (ˀ), case, `·` and hyphens (`-l LANGUAGE` before the DB restricts to a heading or a prefix such as `Reconstruction:Proto-Celtic`; a reconstructed language may be given by name or code: `-l Proto-Balto-Slavic`, `-l ine-bsl-pro`; the first search builds the search keys of the dump, about 1.5 minutes for the English Wiktionary, and later ones take a fraction of a second) |
| `mediawiki` | Look up a page by title or ID (`-i`): text with templates and links expanded by default, `--raw` as is, `--strip` as plain text, `-x` as XML |
| `wikt-entry` | English Wiktionary: one language's entry of a term (`wikt-entry la cor`, `wikt-entry ine-pro '*ḱḗr'`; `-e` only the Etymology, `-s REGEX` only matching subsections such as `Descendants`); the language is a code or a canonical name |
| `wikt-cites` | English Wiktionary: the entries of one language whose etymology cites a term (`wikt-cites French la cor` → `cœur inh inherited`, `courage der inherited`: the citing template and `relation()` of the whole etymology; `-l` also mentions, `-c` also calques and semantic loans, `-v` with the etymologies) |
| `wikt-reach` | English Wiktionary: whether a reconstruction's descendant lists reach given terms (`wikt-reach ine-pro '*ḱḗr' grc:καρδία la:cordis` → `✓` per term, matching inflected forms by their lemma; only the Descendants and Derived terms sections are followed; `-v` shows the path; for `✗`, the root-language terms of the term's own etymology; a term whose etymology cites the root is `✓` with `(one-way link)`) |
| `cache` | `cache list` shows the caches (per dump and per MediaWiki version) with their sizes and whether a DB uses them; `cache prune` removes those no DB uses, `cache clean [WIKI...]` removes all (`-n`: dry run). Dumps and DBs are never touched |
| `lua` | Run a wiki Lua module from the dump: `lua hi-translit tr हृदय` calls `export.tr`, `lua -t fer sga-IPA show fi0nd` expands `{{sga-IPA\|fi0nd}}` on the page "fer"; with `-t` but no arguments it stops with an error showing the page's calls of templates that invoke the module, such as `{{lt-pr\|kálnas}}` for `lt-pron show` (`--stdin` for batches, `--luajit`, `-w WIKI`; needs the `lua` extra, see below) |

### Looking up a word in the English Wiktionary

With the enwiktionary DB built (see [Downloading and building](#downloading-and-building-makefile)):

```bash
mediawiki-tools wikt-entry la cor                       # the Latin entry of "cor" (LANG is a code or a name: Latin)
mediawiki-tools wikt-entry ine-pro '*ḱḗr'               # a reconstructed language gives its Reconstruction page
mediawiki-tools wikt-entry -e sga cride                 # only the Etymology
mediawiki-tools wikt-entry -s Descendants sla-pro '*sьrdьce'   # only matching subsections (Pronunciation, ...)
mediawiki-tools search-title enwiktionary eriu          # when the spelling is uncertain -> Ériu
mediawiki-tools search-title -l Latin enwiktionary cor  # restricted to one language
mediawiki-tools mediawiki --raw enwiktionary cor        # the whole page, as is
```

`wikt-entry` retries without common macrons and accents, so `wikt-entry la cōr` also finds *cor*. A usual session finds the entry with `wikt-entry`, reads its etymology with `-e` and follows the chain upwards (`wikt-entry itc-pro '*kord'`, ...), and falls back on `search-title` when a form is not found. `wikt-cites`, `wikt-reach` and `lua` go further (words citing a term, descendants reaching given words, generated pronunciations and transliterations); [docs/research-workflow.md](docs/research-workflow.md) describes the whole workflow.

## Where dumps and DBs live

Dumps and DBs are shared by multiple projects, so they are kept in a common data directory: `MEDIAWIKI_TOOLS_DATA` if the environment variable is set, otherwise `~/.local/share/mediawiki-tools`.

```
<data>/downloads/<wiki>-<date>-pages-articles-multistream.xml.bz2
<data>/db/<wiki>/<wiki>.db      with its intermediate TSVs (db-*.tsv); a usual place for collect-lang output (-o)
<data>/cache/<wiki>-<date>/     files derived from one dump (e.g. <Language>.etymology.txt, lua/ for Lua modules, titlekeys.db for search-title); a new dump gets a new directory
<data>/scribunto/<version>/     Scribunto's Lua library for a MediaWiki version (lualib/)
```

Caches (`cache/`, `scribunto/`) are rebuilt when needed. After updating a dump, `mediawiki-tools cache prune` removes the ones for old dumps and MediaWiki versions.

From code, look them up with `mediawiki_tools.paths`.

```python
from mediawiki_tools.paths import open_db, db_path, data_dir, cache_dir
db = open_db("enwiktionary")
print(db["heart"].text)
```

A DB stores the dump path (`target` in the `settings` table) relative to the DB file, so the whole data directory can be moved (absolute paths are also accepted).

### Downloading and building (`Makefile`)

Wikimedia dumps are published per date directory, and the fixed name `latest` does not tell which revision was fetched, so the `Makefile` tracks each wiki's date in a `*_DATE` variable (the default is the value last checked).

```bash
make dump-dates   # show each wiki's latest completed run date (as *_DATE=<date>)
make download     # fetch dumps into <data>/downloads
make db           # build <data>/db/<wiki>/<wiki>.db
make download ENWIKTIONARY_DATE=20260601   # to override a date
```

The top-level date listing at `https://dumps.wikimedia.org/<wiki>/` includes runs still in progress (incomplete), so mechanically taking the largest date can point to a file that does not exist. `dump-dates` is safe because it reads the date from `rss.xml` under `latest/`, which always points to the most recent completed run. Update `*_DATE ?=` in the `Makefile` with the displayed values, or override them on the command line. The target wikis are listed in `DUMP_WIKIS`.

## English Wiktionary helpers (`mediawiki_tools.wiktionary`)

| Module | Contents |
|---|---|
| `page` | `Wiktionary` (page access with redirects, `lookup(title, heading)`), `section(text, heading)`, `subsections(text, pattern)` (sections of any level by heading, e.g. `"Derived terms\|Related terms"`) |
| `templates` | `flat()` for innermost templates, `walk()` for all templates with arguments (inner ones first), `parse()` for nested templates (`Template` objects), argument helpers, `strip_links()`, `etymons()` ({{ety}}/{{etymon}}), `sources()` for inh/der/bor (optionally with `{{m}}`-style links, or with `families=CALQUE` for calques), `kind()` (inherited/borrowed/calque/semantic loan/phono-semantic matching), and the template families (`SOURCE`, `CALQUE`, `LINK`, `DESCENDANT`, `FORM_OF`) |
| `langs` | `Languages`: code → canonical name and entry heading, read at run time from `Module:languages` and `Module:etymology languages` (etymology-only languages resolve to their parent's heading), whether a language lives in the Reconstruction namespace, and `varieties()` (a language with the etymology-only languages under it) |
| `etymology` | `etym_sections()`, `etym_text()`, `norm()`, `affix_key()` (`norm()` keeping edge hyphens), `strip_marks()`; `cognates()` ({{cog}} terms of given languages); `relation(text, child, parents)`: inherited / borrowed / derived (`{{der}}` only) from the parent languages, read from the {{inh}} chain, {{bor}}-type templates and {{ety}} (calque / semantic loan with `families=CALQUE`); `etymology_pages(language)`, the Etymology sections of one language, cached per dump and built with `collect-lang --etymology` on first use; `ReverseIndex`, source term → pages whose etymology cites it; and `Resolver` (`get` an entry by language and term, `lemma` through form-of templates, `ancestors` through inh/der/bor, `descendants` of one language through descendant lists, optionally via intermediate languages, `reach` / `reach_paths` through the descendant lists of the Descendants and Derived terms sections) |
| `pron` | `ipa_templates(text, code)` ({{IPA}} transcriptions with their accent qualifier), `select_ipa()` (choose by dialect: preferred qualifiers, then unqualified), `pron_scopes(text, etym_no)` (the texts to search for one etymology's pronunciation) |
| `modules` | content generated by Lua modules: `translit()` and the shared `scribunto()` instance (needs the `lua` extra; not imported by the package) |

```python
from mediawiki_tools.wiktionary import Resolver
r = Resolver()                      # shared enwiktionary DB
title, text = r.get("la", "cor")    # the Latin section of "cor"
print(r.ancestors("la", text))      # [('itc-pro', '*kord'), ('ine-pro', '[[*ḱḗr]] ~ [[*ḱr̥d-]]')]
print(r.descendants("la", "nox", "fr", via={"fro", "frm"}, depth=2))
# [('nuit', False, (('fro', 'noit'), ('frm', 'nuyt')))]   (term, borrowed, entries passed through)

from mediawiki_tools.wiktionary import ReverseIndex, etymology_pages
idx = ReverseIndex(etymology_pages("French"), "fr")   # first call builds the cache (a few minutes)
print(idx.get("cor", r.langs.varieties("la")))      # {'courage': 'der', 'cœur': 'inh'}

from mediawiki_tools.wiktionary import ipa_templates, select_ipa, pron_scopes
_, text = r.wikt.lookup("beir", "Irish")
for scope in pron_scopes(text):                     # the first etymology, then the shared part
    if (p := select_ipa(ipa_templates(scope, "ga"), ["Galway", "Connacht"])): break
```

`mediawiki_tools.wiktionary.modules` runs Lua modules for content that is not in the dump (see the next section; needs the `lua` extra): `translit(code, text)` (`Module:<code>-translit`); `scribunto()` is the shared instance.

## Running wiki Lua modules (`mediawiki_tools.scribunto`)

Some content is generated by Scribunto Lua modules: pronunciations such as `{{sga-IPA}}`, automatic transliterations, and so on. A dump has only the wikitext, not the result. `mediawiki_tools.scribunto` runs the modules themselves, so they do not have to be ported.

The modules run in a minimal stand-in for MediaWiki (`harness.lua`), in the same process, using [lupa](https://pypi.org/project/lupa/) with its bundled Lua 5.1 (the Lua version of Scribunto). Install the `lua` extra (`mediawiki-tools[lua]`) for it.

```python
from mediawiki_tools.scribunto import Scribunto
lua = Scribunto("enwiktionary")                    # runtime="luajit21" for LuaJIT (2-3 times faster)
lua.call("hi-translit", "tr", "सपना")             # require("Module:hi-translit").tr("सपना") -> 'sapnā'
lua.invoke("sga-IPA", "show", "fer", "fi0nd")     # {{sga-IPA|fi0nd}} on the page "fer" -> wikitext
```

- **Modules**: `require("Module:…")` reads `<data>/cache/<wiki>-<date>/lua/<name>.lua`, extracting it from the DB on first use (`Module:foo/bar` → `lua/foo/bar.lua`). File names are escaped the same way on every OS so that they stay valid on Windows and distinct on case-insensitive file systems: an uppercase letter becomes `!` + lowercase (`Module:IPA` → `!i!p!a.lua`), and characters such as `:` become `%XX` (`Module:R:Bailly` → `!r%3A!bailly.lua`); see `module_file()`. Dependencies are picked up as they are required, so no module list is needed.
- **Scribunto's Lua library**: `mw.ustring`, `mw.text` and `mw.uri` come from Scribunto's `lualib`.
  - It is downloaded on first use into `<data>/scribunto/<version>/lualib/`.
  - The source is the `wmf/<version>` branch, where `<version>` is the MediaWiki version that generated the dump (`<generator>` in the siteinfo, e.g. `1.47.0-wmf.4`).
- **The environment**: `mw.*` covers only what the modules in use need.
  - `mw.title` resolves namespace prefixes with the dump's namespaces, but pages have no content (`getContent()` is nil).
  - `mw.language` only checks the shape of language codes; the content language (`mw.getContentLanguage()`) has the wiki's code and case functions (`lc`, `uc`, `lcfirst`, `ucfirst`) without language-specific rules.
  - Parser functions and templates called from Lua expand to `""`.
  - Modules that read the page name when they are loaded (`Module:headword/data`, `Module:headword/page`) are reloaded when the page changes (`per_page=`).
  - Extend `harness.lua` when a module needs more.
- **Licenses**: no wiki or Scribunto code is part of this repository; both are fetched at run time and remain under their own licenses (wiki content: CC BY-SA; Scribunto: GPL). `harness.lua` is written from the documented Scribunto API.

## Documents

- [CHANGELOG.md](CHANGELOG.md): changes since the import from wiktionary-tools
- [docs/research-workflow.md](docs/research-workflow.md): researching words interactively (with an AI assistant) using `wikt-entry`, `wikt-cites`, `wikt-reach`, `search-title` and `lua`, instead of a pipeline of scripts
- [docs/examples/albanian/](docs/examples/albanian/README.md): a worked example of that workflow (Albanian words inherited from Proto-Indo-European, with the research log)
- [docs/examples/modern-greek/](docs/examples/modern-greek/README.md): a second worked example (Modern Greek calques of French, English, German and Italian words beside the loanwords; with the research log and the plan)
- [docs/wiktionary.md](docs/wiktionary.md): investigation of Wiktionary language-heading resolution (frwiktionary's `{{langue|xx}}` and direct parsing of `Module:langues/data`)
- [src/mediawiki_tools/time.md](src/mediawiki_tools/time.md): processing-time records (from the wiktionary-tools era)

---

# Background

The sections below are carried over from wiktionary-tools and explain the design.

## 1. Common design and know-how for wiki dumps

Wikipedia and Wiktionary both run on the same engine, MediaWiki, so the specification of the distributed dump data and the basic parsing techniques are shared.

### ① How the multistream (bzip2) format works
Among the officially distributed dumps, `pages-articles-multistream.xml.bz2` is simply a concatenation of multiple "compressed blocks (streams)", each holding roughly 100 pages.
*   **Pinpoint decompression via seek:** 
    There is no need to decompress the whole file, which is several to tens of GB. By using the index to find "which block (at which byte offset) contains the target page", reading only that block (tens to hundreds of KB) with Python's `f.seek(offset)` and passing it to `bz2.decompress()`, pages can be retrieved very quickly with very little memory.
*   **Encapsulation in `mediawiki.py`:** 
    This common sequence of "index lookup → seek → partial decompression → XML parsing" is entirely hidden in the `DB` class of `mediawiki.py`. Users can load any page with a simple API like the following.
    ```python
    from mediawiki_tools.mediawiki import DB
    db = DB("enwiktionary.db")  # or jawiki.db
    page = db["Apple"]  # seek & decompression happen automatically
    print(page.text)
    ```

### ② Common XML tag structure
Both Wikipedia and Wiktionary XML have the same hierarchical structure shown below.
```xml
<mediawiki>
    <siteinfo> ... </siteinfo> <!-- site information and namespace definitions -->
    <page>
        <title>page name</title>
        <ns>namespace ID</ns>
        <id>page ID</id>
        <revision>
            <text>body (Wikitext)</text>
        </revision>
    </page>
</mediawiki>
```

---

## 2. Wiktionary-specific know-how

Because Wiktionary is a "multilingual dictionary", a single page mixes entries for several languages, which calls for a specific parsing approach.

### ① Splitting into sections by `==Language==`
Wiktionary entries are divided by language at the top-level headings (level-2 headings such as `==English==` or `==Japanese==`).
*   **Extracting a specific language's sections (`uv run mediawiki-tools collect-lang`):** 
    By extracting only the sections of a specific language (e.g. `English`) from the whole dump into a text file with boundary comments (`English.txt`), the data can be shrunk to 1/10 of the size or less.
*   **Heading-split API (`splittext`):** 
    Use `splittext` in `mediawiki_parse.py` to split an iterator of lines into per-language sections for processing.

### ② Headword templates and cleanup
Parts of speech and inflected forms are written in language-specific "headword templates" such as `{{en-verb}}` or `{{ja-noun}}`.
*   By parsing the template arguments, inflected forms (past tense, present participle, etc.) can be extracted.
*   `mediawiki_parse.replace()` recursively removes/expands wiki markup (comments, variable brackets, internal-link brackets, etc.), normalizing it to plain text and dropping noise.

### ③ Handling the Appendix / Reconstruction namespaces
Proto-languages (reconstructed words) and some constructed languages are placed not in ordinary pages but in special namespaces starting with `Appendix:` or `Reconstruction:`. These are extracted with `uv run mediawiki-tools collect-title`, which matches titles against a regular expression.

---

## 3. Wikipedia-specific know-how

Wikipedia is an "encyclopedia": it has far more entries than Wiktionary, and its page structure is different.

### ① One page, one topic (single language)
Unlike Wiktionary, a page name corresponds directly to one topic in that language (entries for multiple languages are never mixed on one page).
*   **Handling a huge number of entries:** 
    The Japanese Wikipedia alone has more than about 2.5 million entries, so lookup efficiency after building the index DB is critical. The `DB` class in `mediawiki.py` caches index lookups with `@functools.lru_cache` to handle large numbers of consecutive queries.

### ② Parsing category links and infoboxes
Wikipedia articles contain structured data (metadata) in `[[Category:name]]` at the bottom and in `{{Infobox ...}}` templates placed on the right side of the article.
*   Extracting these in combination with a template parser such as `mediawiki_parse.replace()` helps analyze not only individual articles but also the category structure and network (internal-link connections) between articles.

---

## 4. Module API quick reference

The main APIs for use as a library from programs.

### `mediawiki.py` (index & seek decompression)
```python
from mediawiki_tools.mediawiki import DB
db = DB("enwiktionary.db")  # specify the DB file

# Get a page object (by title or ID)
page = db["Apple"]  # or db[12345]

# Page properties
# page.title : title (str)
# page.text  : body Wikitext (str)
# page.ns    : namespace ID (int)
# page.namespace : namespace name (str) (e.g. 'Template')
```

### `mediawiki_parse.py` (parsing & cleanup)
```python
from mediawiki_tools import mediawiki_parse as mp

import html
templates = db.templates()             # template bodies from the DB ({} leaves templates unexpanded)
text = html.unescape(page.text)        # decode HTML entities (&amp; -> & etc.)

# 1. Resolve comments, templates and internal links
expanded = mp.replace(templates, text)

# 2. Plain text: also drops tables, references, categories, headings, bold/italic and list markers
plain = mp.strip(templates, text)

# 3. Split at | outside nested {{...}} / [[...]]
args = mp.split_toplevel("Foo|[[Page|Text]]|{{bar|baz}}")  # -> ['Foo', '[[Page|Text]]', '{{bar|baz}}']

# 4. Remove the namespace prefix (Template: etc.) from a title
title = mp.removens("Template:en-verb")  # -> "en-verb"
```
