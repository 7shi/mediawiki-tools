# Example: Albanian words inherited from Proto-Indo-European

A worked example of [researching interactively](../research-workflow.md): which basic Albanian words go
back to Proto-Indo-European, and what are their relatives in the better-known languages? The result is
[report.md](report.md), a table of 48 words, with a [Japanese translation](report-ja.md). This file records
how it was made: the commands, what they showed, and the decisions taken along the way.

Albanian makes a good test. It is a branch of its own, like Armenian or Greek, but most of its vocabulary
was borrowed (from Latin, Greek, Slavic and Turkish), so whether a word is inherited is a real question,
and the English Wiktionary marks it with `{{inh}}` and `{{bor}}`.

Commands are run in this repository with `uv run mediawiki-tools …`; the English Wiktionary DB (dump of
2026-06-01) was built with `make db` beforehand.

## 1. Candidates: every Albanian entry inherited from PIE

`wikt-cites` without a term lists the entries whose etymology cites any term of a language:

```
$ mediawiki-tools wikt-cites Albanian ine-pro > sq-ine.tsv
$ mediawiki-tools wikt-cites Albanian sqj-pro > sq-sqj.tsv
$ grep -P '\tinherited$' sq-ine.tsv | head -3
-a      *séh₂           inherited
aft     *h₂weh₁-        inherited
ah      *h₂ó/ásku-      inherited
```

The first run builds the cache of Albanian etymology sections (9,571 entries; a few minutes). The last
column is the relation of the whole etymology: 424 entries are inherited from PIE and 999 from
Proto-Albanian; together, 1,084 distinct entries. "derived" (`{{der}}` only) was left aside for now.

## 2. Basic vocabulary: the Swadesh list

"Basic" needs a criterion that is not a matter of taste, so the starting point was the Swadesh 100-word
list, with the usual Albanian word for each concept (unë "I", ujë "water", dorë "hand", …). Wiktionary's
Swadesh appendix pages are not in the dump (it holds the main and Reconstruction namespaces), so the
Albanian words were supplied from general knowledge and then checked against step 1: 61 of the 100 are in
the inherited list.

## 3. Following each word back to PIE

The inherited flag says nothing about how far back the etymology goes. A short script printed, for each
word, the relation and the ancestor chain (`Resolver.ancestors(..., target="ine-pro")`, the same chain
`wikt-reach` prints for ✗ words):

```
water   ujë     inherited  sqj-pro *udrjā > ine-pro *wed-
fish    peshk   -          la piscis > itc-pro *piskis > ine-pro *péysks
this    ky      inherited  sqj-pro *ka-ei
```

This separated three groups at a glance: words reaching PIE (ujë), loans (peshk "fish" from Latin
piscis; also qen "dog", kokë "head", kuq "red", rrugë "path") and words whose etymology stops at
Proto-Albanian (ky "this", grua "woman", mirë "good").

Then every etymology of the candidates was read (`wikt-entry -s Etymology sq ujë`), because the chain is a
mechanical reading. Decisions:

- **Left out as disputed**: Wiktionary itself marks zemër "heart", yll "star", diell "sun" and tym "smoke"
  as uncertain or disputed, and gjuhë "tongue" as unclear. ri "new" is derived from a Latin loan (hōra).
- **Left out for lack of comparison**: zog "bird", bark "belly" and bri "horn" have proposals whose only
  cognates are in Armenian, Messapic and the like; thua "claw" rests on a broad root "sharp".
- **Kept with a note**: gjak "blood" from \*sokʷos "sap"; gur "stone" from "mountain"; motër "sister",
  where Wiktionary prefers "having the same mother" to a change from "mother".
- **Several etymologies**: the chain of dhe followed its first etymology, the conjunction "and"; the noun
  "earth" is the second one (\*dzō < \*dʰéǵʰōm). With homographs, read the sections.

The Swadesh list alone left about 40 good words, so others were checked the same way: numbers (tre,
pesë, shtatë, dhjetë), kinship (dhëndër "son-in-law"), animals (ujk "wolf", ari "bear", dhi "goat") and a
few more (grurë "wheat", njoh "know", dimër "winter", bletë "bee", vit "year", det "sea", erë "wind").
Some candidates were then dropped because their PIE term has no page and no base page either (bardhë
"white", farë "seed", di "know", hi "ash", ditë "day"), and kush "who", whose \*kʷos page lists no
descendants; gjithë "all" shares \*sem- with një "one".

## 4. Cognates: candidates from the descendant lists

For each row, `wikt-reach` with a language alone lists what the PIE page reaches in that language:

```
$ mediawiki-tools wikt-reach ine-pro '*wĺ̥kʷos' la: grc: sa: en: ru:
✓  la   lupus
✓  la   lycos
...
✓  en   wolf
✓  ru   волк
```

The lists are breadth-first, so the inherited word tends to come first, but they also hold borrowings and
later derivatives (English lobo and loo under \*wĺ̥kʷos, and Russian set phrases). They are
candidates only. One cognate per language was chosen from them by meaning, preferring the everyday word.

## 5. Checking the chosen cognates

Each chosen word was checked against the row's PIE term:

```
$ mediawiki-tools wikt-reach ine-pro '*ǵn̥h₃sḱéti' la:nōscō grc:γιγνώσκω sa:जानाति en:know ru:знать
✓  la   nōscō
✓  grc  γιγνώσκω
✗  sa   जानाति   etymology: *ǵn̥néh₃ti
✗  en   know     etymology: *ǵneh₃-
✗  ru   знать    etymology: *ǵnéh₃t
```

✓ means the PIE page reaches the word through its descendant lists, or the word's own etymology names the
PIE term (a one-way link: `ὄσσε  etymology: *h₃ókʷih₁ (one-way link)`). ✗ shows what the word's own
etymology gives instead, which is usually another formation of the same root, as here. These are kept in
the table as ✗ with that reconstruction: they show how Wiktionary divides a root among pages, which a
reader comparing the words should know.

Two kinds of rows needed care:

- **The PIE form has no page.** The Albanian chain often ends in a specific formation (\*septḿ̥-t- "group
  of seven", \*druh₂-ó-m, \*wr̥h₂dnyo-) that Wiktionary does not give a page. `wikt-reach` then exits with
  `not found`; the row was checked from the base the same etymology names (\*septḿ̥, \*dóru, \*wréh₂ds),
  and the table shows both.
- **The page name differs from the cited form.** mish cites \*mems-; there is also a page \*mḗms. Both were
  tried; the table uses the cited one.

Remarks that came out of this step went into the notes under each table: Wiktionary's \*sekʷ- page joins
"follow" and "see"; Greek χειμών has no PIE in its etymology; English I is given as \*eǵh₂óm rather than
\*éǵh₂.

## 6. Pronunciation

The IPA column comes from each entry's Pronunciation section:

```
$ mediawiki-tools wikt-entry -s Pronunciation sq ujë
====Pronunciation====
* {{IPA|sq|/ˈujə/}}
```

Many entries list Tosk and Gheg (or finer dialect) forms; the standard (Tosk) one was taken. Four words
have no Pronunciation section (motër, dhëmb, vit, plot); their transcriptions were read off the spelling
and are set in italics.

## What was scripted

Only the mechanical repetitions: printing the ancestor chain of a word list (step 3) and running
`wikt-reach` over the rows (steps 4 and 5), each a loop of a few lines over the library calls. Choosing
the words, reading the etymologies, picking cognates and writing the notes were done by reading.

## Reproducing

The numbers depend on the dump. With a newer dump, re-run steps 1 and 5; entries that changed show up as
different chains or marks.
