# Plan: Modern Greek calques of Western words and the loans beside them

A worked example of [researching interactively](../../research-workflow.md), to be written as
[README.md](README.md) (how it was made) and [report.md](report.md) (the result), in the form of the
[Albanian example](../albanian/README.md). This file is the plan: the question, what the planning queries
have established, the planned sections and steps, the order of work and the decisions (section 7). Every
number comes from the English Wiktionary DB (dump of 2026-06-01, `==Greek==` entries) and is recomputed
when the report is written.

Commands are run in this repository with `uv run mediawiki-tools …`. Calques are read only with
`wikt-cites -c` and `families=CALQUE`, added for this investigation.

## 1. Question

Modern Greek has replaced much Western vocabulary with words built from Greek elements. As far as
Wiktionary answers it: which Greek words does it record as **calques** (`{{calque}}`, `{{cal}}`: a new word
translated from a foreign one) or **semantic loans** (`{{sl}}`: an existing word given a new sense after a
foreign one), from which languages, and which loans of the same foreign words stand beside them?

The seed is `greek.md` in the repository root, an outline written from memory by an LLM: eight words
presented as calques (επιρροή, εντύπωση, διαδίκτυο, υπεραγορά, τηλεόραση, αυτοκίνητο, υπολογιστής,
λογισμικό), three of them with a loanword said to coexist by register, and three old Latin loans (πόρτα,
σπίτι, κάστρο). It is what is checked, not a source. It is deleted once the report has taken its content,
and never committed.

## 2. Rules

- **The result is what Wiktionary records.** Each statement of the report names the entry it comes from.
  Facts from elsewhere (history, registers) are not added unless a source is named, and are kept to a
  minimum (decision 3).
- **Tagged and untagged words are kept apart.** A word is a calque or a semantic loan only when its
  etymology carries a calque-family template. A word whose etymology gives its parts without naming a
  foreign model (εντύπωση, διαδίκτυο) is "etymology, no tag"; a word without an etymology (υπεραγορά,
  λογισμικό, κομπιούτερ) is "no etymology". Neither is evidence of a calque, however plausible it looks.
- **Registers are not assigned.** Wiktionary puts no register label on the three loanwords of the seed, so
  the report does not say which word is formal and which colloquial. It quotes a register remark only
  where an entry makes one (μπαρδόν, in 3.3).
- **A semantic loan is reported as such**, not as a calque: it is one sense of an existing word (σειρά
  "TV series"), a different thing from a new coinage such as τηλεόραση.

## 3. Established by the planning queries

### 3.1 The 14 seed words (`wikt-entry -e el`)

| greek.md has | Wiktionary's etymology | Class |
|---|---|---|
| επιρροή | learned borrowing `{{lbor\|el\|grc\|ἐπιρροή}}` "inflow, influx", with `{{sl\|el\|fr\|influence}}` | semantic loan (tagged) |
| εντύπωση | from Hellenistic `{{inh\|el\|grc-koi\|ἐντύπωσις}}` + `-ση` | etymology, no tag |
| διαδίκτυο | `{{compound\|el\|διά\|δίκτυο}}`, "by" + "network" | etymology, no tag |
| υπεραγορά | none | no etymology |
| τηλεόραση | from `{{af\|el\|τηλε-\|όραση}}`, "far" + "vision", a `{{calque\|el\|fr\|télévision}}` | calque (tagged) |
| αυτοκίνητο | from `{{der\|el\|grc\|αὐτοκίνητος}}` "self-moved"; `{{cal\|el\|fr\|automobile}}` | calque (tagged) |
| υπολογιστής | `{{cal\|el\|fr\|calculateur}}` "calculating person", after English calculator, with `{{af\|el\|υπολογίζω\|-τής}}` | calque (tagged) |
| λογισμικό | none | no etymology |
| σούπερ μάρκετ | no page under this spelling; σουπερμάρκετ is "borrowed from `{{bor\|el\|en\|supermarket}}`" | loanword (tagged) |
| ίντερνετ | from `{{bor\|el\|en\|internet}}` | loanword (tagged) |
| κομπιούτερ | a page without etymology and without a register label | loanword, untagged |
| πόρτα | `{{inh\|el\|gkm\|-}}`, from late `{{inh\|el\|grc-koi\|πόρτα}}`, itself borrowed from `{{der\|el\|la\|porta}}` | inherited; the Latin origin is recorded |
| σπίτι | `{{inh\|el\|gkm\|σπίτιν}}`, from `{{inh\|el\|grc-koi\|ὁσπίτιον}}`, from `{{der\|el\|la\|hospitium}}` | inherited; the Latin origin is recorded |
| κάστρο | `{{inh\|el\|gkm\|κάστρον}}`, from `{{der\|el\|la\|castrum}}` | inherited; the Latin origin is recorded |

- Of the eight words presented as calques, four carry a tag (one as a semantic loan), two have an
  etymology without one and two have no etymology.
- The Ancient Greek pages ἐπιρροή and αὐτοκίνητος do not exist: the forms named for επιρροή and
  αυτοκίνητο are red links.
- Of the three pairs said to coexist, none is a tagged pair: υπεραγορά and κομπιούτερ have no etymology,
  and διαδίκτυο names no model.

The structure that greek.md describes, a prefix and a root replaced one by one, is tagged as such in the
words built with αλεξι- "protection, deflection" (all `{{calque|el|fr|…}}`):

| French | Greek | Wiktionary's etymology |
|---|---|---|
| parachute | αλεξίπτωτο | αλεξι- + πτώση "fall"; first attested 1874 |
| parapluie | αλεξιβρόχιο | αλεξι- + βροχή "rain"; attested since 1897 in Katharevousa as ἀλεξιβρόχιον |
| parafoudre | αλεξικέραυνο | αλεξι- + κεραυνός "thunderbolt"; first attested 1782 |
| pare-feu | αλεξίπυρος | αλεξι- + πυρ "fire"; first attested 1861 |
| parasol | αλεξήλιο | αλεξ- + ήλιος "sun" |

### 3.2 The field: 1,188 entries

The Greek etymology cache (`etymology_pages("Greek")`) has 15,058 entries; 1,188 of them carry a
calque-family template whose first argument is `el`. That is 1,316 templates: semantic loans 664 (`{{sl}}`,
`{{semantic loan}}`), calques 651 (`{{calque}}`, `{{cal}}`, `{{clq}}`) and one phono-semantic matching.
An entry counts once per source language and kind:

| Source language | Entries | Semantic loans | Calques | PSM |
|---|---|---|---|---|
| French | 800 | 465 | 346 | — |
| English | 289 | 103 | 187 | — |
| German | 94 | 34 | 60 | — |
| Translingual (scientific names: αραχνίδια ← Arachnida) | 47 | 23 | 23 | 1 |
| Italian | 23 | 18 | 5 | — |
| Latin, with New Latin and Medieval Latin | 36 | 19 | 17 | — |
| Greek itself (εμβολιάζω, calque of μπολιάζω) | 2 | 1 | 1 | — |

Eleven more templates come from eight other languages (Ottoman Turkish, Serbo-Croatian and Russian 2 each;
Hebrew, Dutch, Ancient Greek, Spanish and Portuguese 1 each).

`wikt-cites -c Greek LANG` gives a second view: for every entry citing the language, the relation of its
whole etymology to it, one per entry (inherited first, then borrowed, derived, then the calque kinds, so an
entry with both `{{bor}}` and `{{cal}}` from French is "borrowed"). The borrowed column is what stands
beside the calques:

| Source | Semantic loan | Calque | Borrowed | Derived |
|---|---|---|---|---|
| French | 455 | 343 | 447 | 76 |
| English | 102 | 187 | 267 | 31 |
| German | 34 | 60 | 32 | 11 |
| Italian | 18 | 5 | 270 | 74 |
| Latin | 19 | 17 | 74 | 305 |

(Latin with its varieties; its 305 "derived" are the two `{{der}}` classes of 3.4.)

730 of the 1,188 entries cite a reference in their etymology: `{{R:DSMG}}` in 659 (and `{{R:el:DSMG}}` in
37), `{{R:Babiniotis 2002}}` in 27, `{{R:Babiniotis 2010}}` in 25. In 553 of them the same etymology also
derives the word from an older stage of Greek (`{{lbor}}`, `{{inh}}` or `{{der}}` from grc, grc-koi or
gkm).

### 3.3 Calque and loan of one word: 12 pairs over 11 source words

Found mechanically: a `ReverseIndex` of the inh/der/bor templates and one of the calque templates, joined
on `norm(term)` and the source language, where the loan comes from a `{{bor}}`-type template and the two
entries differ. That gave 13 pairs. French bénin was dropped by reading: καλοήθης is a semantic loan of
bénin "benign" in the medical sense, Μπενίν is the country, and `norm()` equates the homonyms. The
remaining 12 pairs, over 11 source words, were read (sl = `{{sl}}`):

| Source word | Calque or semantic loan | Loan |
|---|---|---|
| English serial | σειρά, in the sense "TV series" (sl; or of French série) | σίριαλ |
| English slogan | σύνθημα, in the sense "watchword, motto" (sl) | σλόγκαν |
| French avant-garde | πρωτοπορία (calque) | αβανγκάρντ |
| French campagne | εκστρατεία, in the figurative sense (sl, "partially") | καμπάνια |
| French luxe | πολυτέλεια (sl) | λουξ |
| French pardon | συγγνώμη (sl) | μπαρδόν |
| Italian carta | χάρτης (sl; or of English chart) | κάρτα |
| Italian portafoglio | χαρτοφύλακας (sl; or of French portefeuille) | πορτοφόλι |
| Italian re | ρήγας, second meaning (sl) | ρε |
| Italian schizzo | σχέδιο, in the sense "design, draft" (sl) | σκίτσο |
| Latin a posteriori | εκ των υστέρων (calque) | α ποστεριόρι, αποστεριόρι |

- Nine of the eleven are semantic loans: an older Greek word with one sense after the foreign word, often
  one sense among several (ρήγας "king", whose second meaning is the loan). Two are tagged calques of new
  formations (πρωτοπορία, εκ των υστέρων).
- Wiktionary marks χάρτης and κάρτα as doublets (`{{doublet}}`) in both entries.
- One register remark in the lot: μπαρδόν is "an attempt to make it sound more formal".

### 3.4 Old Latin loans

382 entries cite Latin or one of its varieties with an inh/der/bor template: the 379 that `wikt-cites
Greek la` lists, and βούρτσα, πιάτο and πόθος, which name no Latin term (`{{der|el|la-vul|-}}`). A first
classification of their etymologies:

| Class | Entries |
|---|---|
| Through a Greek stage: `{{inh}}` from gkm or grc-koi, then `{{der}}` from Latin (πόρτα, σπίτι, κάστρο) | 102 |
| Direct `{{bor}}` from Latin or a variety | 73 |
| `{{der}}` only | 207 |

The classification is mechanical and is checked in step 2 of the work: two of the 102 also have a
`{{bor}}` from a Latin variety, which the relation of 3.2 reports as "borrowed". The first class holds άσπρο,
γάτος, διαμάντι, δούκας, κάδρο, κάμπος and the month names (Γενάρης, Απρίλιος, …).

Wiktionary records the Latin origin of the three words of greek.md, through Koine and Byzantine Greek
(3.1). That they were "not subject to purification" is not something it says.

### 3.5 Katharevousa

67 etymologies mention Katharevousa: as the language a word comes from (Σταμάτης, Μεσαίωνας: "From
Katharevousa …"), as the language of an early attestation (αλεξιβρόχιο, in 3.1), or beside a learned
borrowing (Λεϊβνίτιος: "{{lbor|el|la-new|Leibnitius}} to Katharevousa", an entry tagged
`{{attention|el}}`). The wordings are sorted in step 2 of the work and reported as they are; the report
gives no history of the language beyond that (decision 3).

## 4. report.md: planned sections

Source line as in the Albanian report: English Wiktionary, dump of 2026-06-01 (CC BY-SA 4.0).

1. **Scope and legend.** The dump and the heading; the tags as the template documentation in the dump
   defines them (a calque: a term that "originated as a calque … of a term in another language"; the
   semantic loan is used "if the word already existed in the borrowing language, and simply had a new
   meaning added to it"); the three classes of untagged words.
2. **Census.** Entries by source language and kind, then what stands beside them: the relation table (3.2).
3. **The seed words.** The 14 words with Wiktionary's record (3.1), and the αλεξι- series as tagged
   examples of the structure greek.md describes.
4. **Calque and loan side by side.** The 12 pairs (3.3); the three pairs of greek.md; registers: what
   Wiktionary says and what it does not.
5. **Old Latin loans.** πόρτα, σπίτι, κάστρο with their chains; the 382 entries by class; the 102 words
   (decision 2).
6. **Katharevousa.** The 67 etymologies and how they mention it (3.5).
7. **Summary.** The claims of greek.md against Wiktionary:
   - confirmed: τηλεόραση, αυτοκίνητο and υπολογιστής are calques; πόρτα, σπίτι and κάστρο go back to the
     Latin words given;
   - stated differently: επιρροή is a semantic loan of a word learned from Ancient Greek, not a formation
     from επί and ροή; υπολογιστής is calqued on French calculateur after English calculator, not on
     computer; διαδίκτυο is διά "by" + δίκτυο;
   - not recorded: εντύπωση and διαδίκτυο as calques; υπεραγορά and λογισμικό at all; the registers.

## 5. README.md: planned steps

1. **The cache.** `etymology_pages("Greek")`: 15,058 entries (built on 2026-11-29).
2. **The seed words, one by one.** `wikt-entry -e el WORD`: the table of 3.1, with the missing page
   (σούπερ μάρκετ; the entry is σουπερμάρκετ) and the red links.
3. **The gap in the library.** The calque templates were read by none of `sources()`, `relation()`,
   `ReverseIndex` and `wikt-cites`. What was added, and why nothing else was needed
   (`pseudo-loan` is another phenomenon; definition labels are not read, and no register was to be
   reported).
4. **The census.** `wikt-cites -c Greek fr` (then en, de, it, la) and its relation column; a short script
   over the cache for entries by source language and kind.
5. **The pairs.** Two indexes joined (3.3): 13 pairs by machine, 12 after reading.
6. **Old Latin loans.** `wikt-cites Greek la` (379 entries) and the three entries that name no term; the
   three classes; `Resolver.ancestors(target="la")` for the chains of πόρτα, σπίτι, κάστρο and of the 102
   words.
7. **Katharevousa.** A text search of the cache, then reading the wordings.
8. **Decisions.** Untagged words, the dropped pair, registers, what is not from Wiktionary.
9. **What was scripted; reproducing.** As in the Albanian README.

## 6. Order of work

1. **Final numbers.** Re-run the aggregation of 3.2, the pair join of 3.3 and the classification of 3.4;
   print the 102 words with their Latin terms. Read the oddities: the two entries with Greek as their own
   source, the one phono-semantic matching, πλατίνα (section 8).
2. **Read by eye.** The chains of the 102 words; the 67 Katharevousa etymologies. The 12 pairs are read
   (3.3).
3. **Write report.md** (section 4).
4. **Write README.md** (section 5).
5. **Link the example.** A bullet in the Documents list of README.md, and the Example section of
   [research-workflow.md](../../research-workflow.md), which now names the Albanian example only.
6. **Delete greek.md.**
7. **Commit** the new and modified files with a one-line English imperative, as the other commits:
   `Add the Modern Greek calques worked example; link it from the README and the workflow`.

## 7. Decisions

1. **Language of README.md and report.md.** English, like the other documents and this file.
2. **The 102 words that reach Latin through a Greek stage.** All of them, as a table of section 5.
3. **History outside Wiktionary** (the Katharevousa movement, Dimotikí becoming the official language).
   Nothing but what the entries say, with a pointer to the Wikipedia article and no facts taken from it.
4. **Pronunciation column.** None. Only 27 of the 42 words of the planned tables have IPA
   (`{{IPA\|el\|/ˈpor.ta/}}`); the other 15 have no Pronunciation section, the five αλεξι- words among
   them. Greek entries give IPA and hyphenation, no transliteration, so a romanization column would not
   have come from Wiktionary either.
5. **This file.** Committed with the example.

## 8. Found on the way

- 90 source terms of the inh/der/bor and calque templates contain link or template markup (`[[faire]]
  [[injustice]]` in αδικώ). `sources()` returns them as written, so a term lookup (`wikt-cites Greek fr
  TERM`) does not find them. This is older than the calque support and does not affect this example;
  stripping the links in `sources()` would be a separate commit.
- πλατίνα: `{{semantic loan|el|fr|-}}` names no French term, so the entry is among the 1,188 but no term
  lookup finds it.
- θρίαμβος: its etymology has `{{sl|grc-koi|la|triumphus}}`, a semantic loan in Koine Greek. Templates
  whose first argument is not `el` are not counted.

## 9. Outcome, added after the work

The report keeps to the sections and rules above. Where it departs from the numbers of this file, the work
found the reason:

- **Section 3.4, the class of 102.** The mechanical count read `{{inh}}` only and the entry's whole
  etymology. Classified per Etymology section, with `{{inh+}}` as a Greek stage too, the class has 143
  entries: 44 of them are written with `{{inh+}}` only (γάτα, βάρκα, καρότο among them), and κάπα, κρουστός
  and φόρα have the Greek stage in one Etymology section and the Latin term in another. The borrowed and
  `{{der}}` classes are 72 and 167.
- **Section 3.2, the kind columns.** The figures of the French and English rows counted templates, not
  entries: by entries French has 457 and 344 (465 and 346 templates), English 102 and 187 (103 and 187
  templates).
- **Section 3.5, Katharevousa.** 84 etymologies mention it: the 67 by name, and 17 more only through the
  code `el-kth`.
- **Added on the way.** A count of the labels of register on the definition lines (report, section 3), the
  parts of speech of the 1,188 entries, and the references they cite (report, section 1).
