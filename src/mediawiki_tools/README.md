# Wiktionary & Wikipedia Tools (practical toolset)

This directory contains practical scripts for efficiently parsing, extracting, and investigating Wikipedia and Wiktionary dump data (multistream-compressed XML files), together with a library (modules) for using them from programs.

---

## 1. Common design and know-how for wiki dumps

Wikipedia and Wiktionary both run on the same engine, MediaWiki, so the specification of the distributed dump data and the basic parsing techniques are shared.

### ① How the multistream (bzip2) format works
Among the officially distributed dumps, `pages-articles-multistream.xml.bz2` is simply a concatenation of multiple "compressed blocks (streams)", each holding roughly 100 pages.
*   **Pinpoint decompression via seek:** 
    There is no need to decompress the whole file, which is several to tens of GB. By using the index to find "which block (at which byte offset) contains the target page", reading only that block (tens to hundreds of KB) with Python's `f.seek(offset)` and passing it to `bz2.decompress()`, pages can be retrieved very quickly with very little memory.
*   **Encapsulation in `mediawiki.py`:** 
    This common sequence of "index lookup → seek → partial decompression → XML parsing" is entirely hidden in the `DB` class of `mediawiki.py`. Users can load any page with a simple API like the following.
    ```python
    from mediawiki import DB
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
from mediawiki import DB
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
import mediawiki_parse as mp

# 1. Recursively remove wiki markup and templates
clean_text = mp.replace(templates={}, s=raw_text)

# 2. Decode HTML entities (&amp; -> & etc.)
decoded = mp.entity(raw_text)

# 3. Remove the namespace prefix (Template: etc.) from a title
title = mp.removens("Template:en-verb")  # -> "en-verb"
```
