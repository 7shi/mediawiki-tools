# Example: Modern Greek calques of Western words and the loans beside them

A worked example of [researching interactively](../../research-workflow.md): which Modern Greek words does
the English Wiktionary record as calques or semantic loans of Western words, and which loans of the same
words stand beside them? The result is [report.md](report.md), with a [Japanese translation](report-ja.md).
This file records how it was made: the commands, what they showed, and the decisions taken along the way. [PLAN.md](PLAN.md) is the plan written
before the report, with the numbers found while planning.

The seed was an outline written from memory by an LLM: eight Greek words presented as calques of Western
words, three pairs said to coexist by register, and three old Latin loans. It was not a source. Each of its
claims was checked against the entries: a word counts as a calque only when its etymology carries a calque
template. The report was later rearranged around one question, whether Greek took Western words
systematically by translating them, and no longer refers to the outline.

Commands are run in this repository with `uv run mediawiki-tools …`; the English Wiktionary DB (dump of
2026-06-01) was built with `make db` beforehand.

## 1. The seed words, one by one

```
$ mediawiki-tools wikt-entry -e el επιρροή
<!-- επιρροή -->
{{lbor|el|grc|ἐπιρροή||inflow, influx}} with {{sl|el|fr|influence|nocap=1}}.<ref>{{R:DSMG}}</ref>
$ mediawiki-tools wikt-entry -e el τηλεόραση
<!-- τηλεόραση -->
From {{af|el|τηλε-|όραση|t1=far, tele-|t2=vision}}, a {{calque|el|fr|télévision|nocap=1}}.
$ mediawiki-tools wikt-entry -e el διαδίκτυο
<!-- διαδίκτυο -->
{{compound|el|διά|δίκτυο|t1=by|t2=network}}
$ mediawiki-tools wikt-entry -e el υπεραγορά
<!-- υπεραγορά -->
$ mediawiki-tools wikt-entry -e el 'σούπερ μάρκετ'
<!-- not found: σούπερ μάρκετ (Greek) -->
```

Eleven of the fourteen words fell into four classes, kept apart in the report:

- **Tagged**: επιρροή (a semantic loan of French influence); τηλεόραση, αυτοκίνητο and υπολογιστής
  (calques of French words).
- **An etymology without a tag**: εντύπωση, διαδίκτυο. Their parts are Greek, and no foreign model is
  named.
- **No etymology**: υπεραγορά, λογισμικό, κομπιούτερ.
- **Loans**: σουπερμάρκετ (the outline's σούπερ μάρκετ has no page) and ίντερνετ, both `{{bor|el|en|…}}`.

The three old words, πόρτα, σπίτι and κάστρο, are inherited from Koine and Byzantine Greek; their entries
link the older word to Latin with `{{der}}` (step 6). Two things seen here guided the rest. The Ancient
Greek pages ἐπιρροή and αὐτοκίνητος do not exist: the forms the entries of επιρροή and αυτοκίνητο name are
red links. And `{{sl}}` does not make a new word: επιρροή is a word learned from Ancient Greek that took a
sense after French influence.

Decision: a word without a tag is not called a calque in the report, however well its parts match the
foreign word.

## 2. The library did not read calques

`sources()`, `relation()`, `ReverseIndex` and `wikt-cites` read the inh/der/bor templates only, so none of
the calque templates of the Greek cache (1,316) was read. A census of the cache first showed that they take
the same arguments as `{{inh}}` (language, source language, source term) and that no source term is
missing; the library then gained the template family `CALQUE` (`{{calque}}`, `{{cal}}`, `{{clq}}`,
`{{sl}}`, `{{semantic loan}}`, `{{phono-semantic matching}}`, and `{{partial calque}}`, `{{pcal}}` and
`{{psm}}`, which no Greek entry uses), read only on request:

```
$ mediawiki-tools wikt-cites -c Greek fr television automobile influence calculateur
# television
τηλεόραση	calque	calque
# automobile
αυτοκίνητο	cal	calque
# influence
επιρροή	sl	semantic loan
# calculateur
υπολογιστής	cal	calque
```

Without `-c` the command prints nothing for these terms, as before. Two things were left out on purpose.
`{{pseudo-loan}}` marks pseudo-loans, another kind of etymology. The labels on definitions are not read by
the library; step 5 reads them with a loop.

## 3. The census

`wikt-cites -c` without a term lists every entry citing the language, with one relation for its whole
etymology:

```
$ mediawiki-tools wikt-cites -c Greek fr | cut -f3 | sort | uniq -c | sort -rn
    455 semantic loan
    447 borrowed
    343 calque
     76 derived
```

This is the view of what stands beside the calques: 447 French loans. For the view of what the
etymologies contain, a loop over the cache counts each entry once per source language and kind:

```python
pages = etymology_pages("Greek")
for title, text in pages.items():
    for name, code, term in T.sources(text, "el", families=T.CALQUE):
        ...   # T.kind(name): "calque", "semantic loan" or "phono-semantic matching"
```

It gave 1,188 entries. The entries with odd sources were then read: Greek itself (άλογο, whose sense
"horsepower" is a semantic loan of ίππος; εμβολιάζω, a calque of μπολιάζω), the one phono-semantic
matching (κήλεος, of Translingual Celosia), πλατίνα (`{{semantic loan|el|fr|-}} {{m|fr|vis}}
{{m|fr|platinées}}`: the French term stands outside the template, so no term lookup finds the entry), and
θρίαμβος (`{{sl|grc-koi|la|triumphus}}`, a semantic loan of Koine Greek: a template whose first argument is
not `el` is not counted).

Two more loops gave the references (the etymologies with a `<ref>` or an `{{R:…}}` template) and the
part-of-speech headings of the entries. A last one looked up the entries of the source words: few return
the mark (eleven French entries list the Greek word under Descendants with a calque flag, `clq=1`,
`calq=1` or `calque=1`: ten for a calque, and atomique for ατομικός, a semantic loan of it).

## 4. Calque and loan of one word

Two reverse indexes of the cache, one of the inh/der/bor templates and one of the calque templates, joined
on the normalized term and the source language:

```python
bor, cal = ReverseIndex(pages, "el"), ReverseIndex(pages, "el", families=T.CALQUE)
for key, hits in cal.terms.items():
    for title, code, _ in hits:
        for t2, c2, n2 in bor.terms.get(key, ()):
            if c2 == code and n2 in T.BORROWED and t2 != title: ...
```

```
en	serial	σειρά	σίριαλ
en	slogan	σύνθημα	σλόγκαν
fr	avant-garde	πρωτοπορία	αβανγκάρντ
fr	benin	καλοήθης	Μπενίν
fr	campagne	εκστρατεία	καμπάνια
fr	luxe	πολυτέλεια	λουξ
fr	pardon	συγγνώμη	μπαρδόν
it	carta	χάρτης	κάρτα
it	portafoglio	χαρτοφύλακας	πορτοφόλι
it	re	ρήγας	ρε
it	schizzo	σχέδιο	σκίτσο
la	a posteriori	εκ των υστέρων	α ποστεριόρι
la	a posteriori	εκ των υστέρων	αποστεριόρι
```

13 pairs. One was dropped by reading: French bénin "benign" and Bénin the country are homonyms that
`norm()` equates, and καλοήθης is a semantic loan of the first, Μπενίν a borrowing of the second. The other
twelve were read one by one; nine of the eleven foreign words have a semantic loan, not a calque.

## 5. Registers

The claim of the outline was one of register: the purified word in public use, the loanword in everyday
speech. The six entries were read (`wikt-entry el WORD`): none has a label of register on a definition,
the three pairs are cross-referenced as synonyms or related terms, and the `{{lb}}` labels on them are
topics (computing, technology).

To see whether Wiktionary says anything of the kind over whole groups, a loop collected the labels of the
definition lines (lines starting with `#`; the templates `{{lb}}`, `{{label}}`, `{{tlb}}`, `{{qualifier}}`
and `{{q}}`) in three groups of entries: the loanwords (relation "borrowed" from French, English,
German or Italian), the calques and the semantic loans. Labels of register are few, and they point the way
the outline says (the counts are in the report). The three pairs of the outline are not among the labelled
entries.

Decision: the report gives the labels as they are, and does not say which word of a pair is formal or
colloquial.

## 6. Words that go back to Latin through older stages of Greek

```
$ mediawiki-tools wikt-cites Greek la | wc -l
379
```

together with βούρτσα, πιάτο and πόθος, which cite a Latin variety without a term: 382 entries. A first
classification over each entry's whole etymology gave 102 entries inherited from Koine or Byzantine Greek
and linked to Latin, 73 borrowed from Latin and 207 with `{{der}}` only. Reading showed two faults in it:
`{{inh+}}` had not been counted as a Greek stage (γάτα, βάρκα, καρότο), and three entries (κάπα, κρουστός,
φόρα) have the Greek stage in one Etymology section and the Latin term in another. Classified per section:
143, 72 and 167.

For the table, the chain of each of the 143 was printed from `sources()` over the section that cites Latin,
and cut after the first Latin term. `Resolver.ancestors(target="la")` was tried as a check and was not
enough: it reaches Latin for 118 of the 143 (19 cite only Late, Medieval or Vulgar Latin, 4 have several
etymologies, 2 name no term). The wording of the 143 sections was read for "borrowed": 12 say it of Latin.

## 7. Katharevousa

A search of the cache for "Katharevousa" (case-insensitive) gives 67 etymologies; the code `el-kth` adds
17 that use it without the name. The 84 were read and sorted by hand into the four groups of the report;
the 17 dates were collected in a table. The first version of the search removed the references with a
pattern that took a self-closing `<ref/>` for an opening tag and dropped the text up to the next `</ref>`;
the pattern now tells the two apart.

## 8. Decisions

- Words without a tag are not called calques (step 1).
- French bénin was dropped from the pairs (step 4).
- Registers are reported only as Wiktionary's labels (step 5).
- No history from outside Wiktionary. The report points to the Wikipedia article on Katharevousa and takes
  nothing from it.
- No pronunciation column: of the 42 words in the report's small tables, 15 have no Pronunciation section,
  the five αλεξι- words among them, and Greek entries give no transliteration.
- The 143 words are given in full, as a table.
- The outline was deleted when the report had its claims; it is not part of the repository.

## What was scripted

Only the mechanical repetitions: counting entries by source language and kind, joining the two indexes,
classifying the entries that cite Latin and printing their chains, collecting labels and dates. Each was a
loop of a few lines over the library calls, like the snippets above. Reading the entries, sorting the
Katharevousa wordings and choosing the examples were done by reading.

## Reproducing

The numbers depend on the dump. With a newer one, re-run steps 3, 4, 6 and 7; entries that changed show up
as different counts or chains.
