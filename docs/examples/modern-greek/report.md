# Modern Greek calques of Western words and the loans beside them

Which Modern Greek words the English Wiktionary records as **calques** or **semantic loans** of Western
words, from which languages, and which loans of the same words stand beside them. The starting point was an
outline written from memory by an LLM, whose fourteen words are checked here one by one. How the lists were
made is described in [README.md](README.md); [PLAN.md](PLAN.md) is the plan written before them.

Source: English Wiktionary, dump of 2026-06-01 ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
Nothing is said here that an entry does not say.

## Legend

- **Calque**: a term that, in the words of Wiktionary's template documentation, "originated as a calque … of
  a term in another language": a new word translated from a foreign one. Templates: `{{calque}}`, `{{cal}}`,
  `{{clq}}`.
- **Semantic loan**: an existing word with a new sense after a foreign one. The same documentation says to
  use `{{sl}}` "if the word already existed in the borrowing language, and simply had a new meaning added
  to it". It is usually one sense of a word that has others.
- **Phono-semantic matching**: `{{phono-semantic matching}}`; one entry.
- **Counts.** An entry counts once per source language and kind. A template that names several languages
  (`{{sl|el|fr,en|projection}}`) counts for each.
- **Relation.** For the second table of the census, each entry citing a language gets one relation, the
  first that applies: inherited, borrowed, derived, then calque, semantic loan, phono-semantic matching.
  So an entry with both `{{bor}}` and `{{cal}}` from French is "borrowed", and "derived" means that only
  `{{der}}` links the entry to the language.
- **The mark is in the Greek entry.** The template stands in the etymology of the Greek word; the entry of
  the foreign word rarely returns it. Of the 344 French calques, ten are listed in the French entry under
  Descendants with a calque flag (télévision: `{{desc|el|τηλεόραση|clq=1}}`; also written `calq=1`, `calque=1`).
- **The template names the model, not the date.** άγγελος is tagged a semantic loan of Hebrew מַלְאָךְ in the
  Modern Greek entry, for the sense "angel", which the same etymology calls inherited from Hellenistic
  ἄγγελος "messenger".
- **Untagged words.** A word is a calque or a semantic loan only when its etymology carries one of these
  templates. "Etymology, no tag" and "no etymology" are kept apart from them: neither is evidence of a
  calque.
- **Codes.** gkm Byzantine Greek, grc-koi Koine Greek, grc Ancient Greek; la Latin, with la-lat Late Latin,
  la-med Medieval Latin, la-new New Latin, la-vul Vulgar Latin; mul Translingual (here scientific names,
  such as Arachnida); el-kth Katharevousa.

## 1. Census

The `==Greek==` entries of the dump with an Etymology section are 15,058. Of them, 1,188 carry a calque
template for Modern Greek, 1,316 templates in all.

**What the etymologies contain**

| Source language | Entries | Semantic loans | Calques | Phono-semantic matching |
|---|---|---|---|---|
| French | 800 | 457 | 344 | — |
| English | 289 | 102 | 187 | — |
| German | 94 | 34 | 60 | — |
| Translingual (scientific names) | 47 | 23 | 23 | 1 |
| Latin, with its varieties | 36 | 19 | 17 | — |
| Italian | 23 | 18 | 5 | — |
| Greek itself | 2 | 1 | 1 | — |
| Turkish | 2 | — | 2 | — |
| eight others | 11 | 1 | 10 | — |
| any language | 1,188 | 577 | 614 | 1 |

The eight others are Ottoman Turkish, Serbo-Croatian and Russian with two calques each, Hebrew with a
semantic loan, and Dutch, Ancient Greek, Spanish and Portuguese with a calque each. An entry with templates
from two languages stands in both rows (σύνθημα: French signal, Italian segnale, French mot d'ordre, English
slogan), and four entries have both a calque and a semantic-loan template.

**What stands beside them**

| Source language | Entries citing it | Borrowed | Semantic loan | Calque | Derived |
|---|---|---|---|---|---|
| French | 1,321 | 447 | 455 | 343 | 76 |
| English | 587 | 267 | 102 | 187 | 31 |
| German | 137 | 32 | 34 | 60 | 11 |
| Italian | 367 | 270 | 18 | 5 | 74 |
| Latin, with its varieties | 415 | 74 | 19 | 17 | 305 |

For scale: 7,546 entries cite Ancient Greek or one of its stages (4,472 inherited, 1,825 borrowed, 1,248
derived, 1 calque), and 303 cite Ottoman Turkish (266 borrowed, 35 derived, 2 calques).

**Examples** (the template of each entry, read one by one; Greek ← foreign word)

- French calques: θερμοκήπιο ← serre chaude, δειγματοληψία ← prise d'échantillons, οπλοκατοχή ← détention
  d'armes, αντικαταβολή ← contre-remboursement, πρωτοβάθμιος ← de premier degré, εικοσιτετράωρος ←
  vingt-quatre heures, Μεσαίωνας ← Moyen Âge, ανώνυμη εταιρεία ← Société Anonyme, Ακτή Ελεφαντοστού ← Côte
  d'Ivoire.
- French semantic loans: επιρροή ← influence, Ακαδημία ← académie, άβυσσος ← abysse, άκανθα ← acanthe,
  καταρρίπτω ← abattre, απορροφώ ← absorber, καταβάλλω ← accabler, καθομιλουμένη ← langue commune,
  υψίπεδο ← haut plateau.
- English calques: Ηνωμένες Πολιτείες ← United States, Νέα Υόρκη ← New York, Μέση Ανατολή ← Middle East,
  Λευκός Οίκος ← White House, Βραχώδη Όρη ← Rocky Mountains, ελληνορωμαϊκός ← Graeco-Roman, Παγκόσμιος
  Ιστός ← World Wide Web, αεροπλανοφόρο ← aircraft carrier. Proper names are 28 of the 1,188 entries, and
  11 of them are English calques.
- English semantic loans: Υψηλότατος ← Highness, Μεγαλειότατος ← Majesty, νεογενής ← Neogene, θύρα ←
  Universal Serial Bus.
- German calques: διαφωτισμός ← Aufklärung, αρχαιογνωσία ← Altertumskunde, υπαρξισμός ← Existentialismus,
  ιδιοκτησία ← Eigenbesitz, πεζοδρόμιο ← Fußgängerweg, σιδηροτροχιά ← Eisenbahn, Σταχτοπούτα ←
  Aschenputtel.
- German semantic loans: εργοδότης ← Arbeitgeber, εύρημα ← Befund, διδακτική ← Didaktik.
- Italian: 18 semantic loans (κιθάρα ← chitarra, υπουργός ← ministro, τοπίο ← paesaggio, πεντάγραμμο ←
  pentagramma) and 5 calques (υφαλοκρηπίδα ← zoccolo continentale, ρατσιστής ← razzista).
- Latin: 17 calques (εκ των υστέρων ← a posteriori, φαύλος κύκλος ← circulus vitiōsus, αιτιοκρατία ←
  determinismus, υστερόγραφο ← postscriptum) and 19 semantic loans (άλλοθι ← alibi, συμβούλιο ← consilium,
  τόπος ← locus, σκλάβος ← sclavus).
- Translingual: names of taxa calqued (αραχνίδια ← Arachnida, μυρμηγκίδες ← Formicidae, κιχλίδες ←
  Cichlidae), and plant names that are semantic loans of their genus name (αδίαντο ← Adiantum, "for the
  second sense"; αναγαλλίδα ← Anagallis, ασκληπιάδα ← Asclepias).
- The rest: place names (Γη του Πυρός ← Tierra del Fuego, Πράσινο Ακρωτήριο ← Cabo Verde, Λευκορωσία ←
  Белору́ссия, Κόκκινος Στρατός ← Кра́сная а́рмия), γύρος ← döner, and two with Greek itself as the source:
  άλογο, whose sense "horsepower" is a semantic loan of ίππος, and εμβολιάζω, a calque of μπολιάζω.

**Sources.** 730 of the 1,188 entries cite a reference in their etymology, the Dictionary of Standard Modern
Greek (`{{R:DSMG}}`) in 659. Semantic loans are better sourced than calques: 443 of the 577 entries with a
semantic-loan template cite a reference, 290 of the 614 with a calque template.

**Parts of speech.** By the part-of-speech headings (an entry may have several, one per Etymology section):
702 noun headings, 242 adjective, 209 verb, 28 proper noun, 23 participle, 41 others (adverbs, phrases,
suffixes, …).

## 2. The fourteen words of the outline

| The outline has | Wiktionary's etymology | Class |
|---|---|---|
| επιρροή "influence" | learned borrowing `{{lbor\|el\|grc\|ἐπιρροή}}` "inflow, influx", with `{{sl\|el\|fr\|influence}}` | semantic loan (tagged) |
| εντύπωση "impression" | from Hellenistic `{{inh\|el\|grc-koi\|ἐντύπωσις}}` + `-ση` | etymology, no tag |
| διαδίκτυο "internet" | `{{compound\|el\|διά\|δίκτυο}}`, "by" + "network" | etymology, no tag |
| υπεραγορά "supermarket" | none | no etymology |
| τηλεόραση "television" | from `{{af\|el\|τηλε-\|όραση}}`, "far" + "vision", a `{{calque\|el\|fr\|télévision}}` | calque (tagged) |
| αυτοκίνητο "car" | from `{{der\|el\|grc\|αὐτοκίνητος}}` "self-moved"; `{{cal\|el\|fr\|automobile}}` | calque (tagged) |
| υπολογιστής "computer" | `{{cal\|el\|fr\|calculateur}}` "calculating person", after English calculator, with `{{af\|el\|υπολογίζω\|-τής}}` | calque (tagged) |
| λογισμικό "software" | none | no etymology |
| σούπερ μάρκετ "supermarket" | no page under this spelling; σουπερμάρκετ is "borrowed from `{{bor\|el\|en\|supermarket}}`" | loanword (tagged) |
| ίντερνετ "internet" | from `{{bor\|el\|en\|internet}}` | loanword (tagged) |
| κομπιούτερ "computer" | a page without etymology and without a label | loanword, untagged |
| πόρτα "door" | `{{inh\|el\|gkm\|-}}`, from late `{{inh\|el\|grc-koi\|πόρτα}}`, itself borrowed from `{{der\|el\|la\|porta}}` "gate, entrance" | inherited; the Latin origin is recorded |
| σπίτι "house" | `{{inh\|el\|gkm\|σπίτιν}}`, from earlier or `{{inh\|el\|grc-koi\|ὁσπίτιον}}`, from `{{der\|el\|la\|hospitium}}` "lodgings" | inherited; the Latin origin is recorded |
| κάστρο "castle" | `{{inh\|el\|gkm\|κάστρον}}`, from `{{der\|el\|la\|castrum}}`, from `{{der\|el\|itc-pro\|*kastrom}}` | inherited; the Latin origin is recorded |

- Of the eight words presented as calques, four carry a tag (one as a semantic loan), two have an etymology
  without one, and two have no etymology.
- The Ancient Greek pages ἐπιρροή and αὐτοκίνητος do not exist: the forms named for επιρροή and αυτοκίνητο
  are red links.
- Of the three pairs said to coexist, none is a tagged pair: υπεραγορά and κομπιούτερ have no etymology, and
  διαδίκτυο names no model.
- τηλεόραση is marked from both sides: its own entry has the calque template, and the entry of French
  télévision lists it under Descendants with `clq=1`.

The structure that the outline describes, a prefix and a root replaced one by one, is tagged as such in
the words built with αλεξι- "protection, deflection" (all `{{calque|el|fr|…}}`):

| French | Greek | Wiktionary's etymology |
|---|---|---|
| parachute | αλεξίπτωτο | αλεξι- + πτώση "fall"; first attested 1874 |
| parapluie | αλεξιβρόχιο | αλεξι- + βροχή "rain"; attested since 1897 in Katharevousa as ἀλεξιβρόχιον |
| parafoudre | αλεξικέραυνο | αλεξι- + κεραυνός "thunderbolt"; first attested 1782 |
| pare-feu | αλεξίπυρος | αλεξι- + πυρ "fire"; first attested 1861 |
| parasol | αλεξήλιο | αλεξ- + ήλιος "sun" |

## 3. Calque and loan of one word

Eleven foreign words have both a tagged calque or semantic loan and a tagged loan in Greek (sl = `{{sl}}`;
a loan without an etymology, such as κομπιούτερ, cannot be found this way):

| Foreign word | Calque or semantic loan | Loan |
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
  one sense among several (ρήγας "king", whose second meaning is the loan). Two are calques of new
  formations (πρωτοπορία, εκ των υστέρων).
- Wiktionary marks χάρτης and κάρτα as doublets (`{{doublet}}`) in both entries.
- One remark on register in the lot: μπαρδόν is a phonetic transfer of pardon "in an attempt to make it
  sound more formal".

**Registers.** The outline says that the purified word is used in public, in the press and in writing, and
the loanword in everyday conversation. Wiktionary records that its three pairs coexist, and says nothing
of their register:

- ίντερνετ gives διαδίκτυο as its synonym.
- κομπιούτερ and υπολογιστής give each other as synonyms ("electronic computer").
- σουπερμάρκετ gives υπεραγορά as its synonym; υπεραγορά ("hypermarket, supermarket") lists σουπερμάρκετ
  among its related terms.

No definition of these six words carries a label of register. The `{{lb}}` labels on them and on the other
seed words are topics and the like: computing (διαδίκτυο, ίντερνετ, λογισμικό), technology (υπολογιστής),
loosely (the "bus, truck" sense of αυτοκίνητο).

Over whole groups, the labels show the contrast, thinly. An entry counts when one of its definition lines
carries the label:

| Entries | colloquial, informal, slang, vulgar, Kaliarda | formal, learned, literary |
|---|---|---|
| Loanwords from French, English, German or Italian (994) | 52 | 1 |
| Calques (614) | 3 | 9 |
| Semantic loans (577) | 2 | 24 |
| Calques and semantic loans together (1,187) | 5 | 33 |

A loanword here is an entry whose relation to one of the four languages is "borrowed" (see "Relation" in
the legend). Kaliarda is, in Wiktionary's entry, a cant of Greece.

## 4. Words that go back to Latin through older stages of Greek

The third group of the outline is three old words said to lie outside the purification. Wiktionary records
the Latin words the outline gives, through Koine and Byzantine Greek:

| Word | Wiktionary's etymology |
|---|---|
| πόρτα "door" | `{{inh\|el\|gkm\|-}}`, from late `{{inh\|el\|grc-koi\|πόρτα}}`, itself borrowed from `{{der\|el\|la\|porta}}` "gate, entrance" |
| σπίτι "house, home" | `{{inh\|el\|gkm\|σπίτιν}}`, from earlier or `{{inh\|el\|grc-koi\|ὁσπίτιον}}`, from `{{der\|el\|la\|hospitium}}` "lodgings" |
| κάστρο "castle" | `{{inh\|el\|gkm\|κάστρον}}`, from `{{der\|el\|la\|castrum}}`, from `{{der\|el\|itc-pro\|*kastrom}}` |

They belong to a larger class. 382 entries cite a Latin term or a variety of Latin with an inh/der/bor
template: the 379 that `wikt-cites Greek la` lists, and βούρτσα, πιάτο and πόθος, which name none
(`{{der|el|la-vul|-}}` in βούρτσα and πιάτο, `{{lbor|el|la-new|-}}` in πόθος). Sorted by the Etymology
section that cites Latin:

| Class | Entries |
|---|---|
| Inherited (`{{inh}}`, `{{inh+}}`) from Koine, Byzantine or Ancient Greek, with the Latin term cited in the same section | 143 |
| Borrowed from Latin or a variety (`{{bor}}`, `{{bor+}}`, `{{lbor}}`) | 72 |
| `{{der}}` only | 167 |

`{{der}}` is Wiktionary's catch-all for a link that is neither inheritance nor borrowing. Its documentation
names among its cases "a term was inherited from another language, and that term was borrowed from a third
language", which is the case of πόρτα. Of the 143, 12 say in words that the older word was borrowed from
Latin (πόρτα: "itself borrowed from"; σούβλα: "borrowed from `{{bor|el|la|sūbula}}`"; for κουτσός and νονός
only as a possibility), 2 say it of Italian or Venetan (νούμερο, φουρτούνα), and the rest leave it to
`{{der}}`.

In the 143, the Greek stages are linked with `{{inh}}` in 99 entries and `{{inh+}}` in 56 (both in 12), the
Latin term with `{{der}}` in 140 and `{{bor}}` in 3. 124 go from a Greek stage straight to the Latin
term, and 14 reach it through a third language (Italian: διαμάντι, νούμερο, σκούρος; Venetan: βέρα, κάδρο,
μπουκάλι, φουρτούνα; among others). κούνια and πλάνη name a Byzantine stage without a term first
(`{{inh|el|gkm|-}}`), παρόλα gives its Greek stage as an alternative after the Latin term, and βούρτσα and
πιάτο name no Latin term.
The first stage named is Byzantine Greek in 97, Koine Greek in 25 and Ancient Greek in 21. The class holds
everyday words (γάτος "tomcat", άσπρο "white", σκούπα "broom", σαπούνι "soap", σπίτι "house"), the months
(Μάρτης, Απρίλιος, …) and personal names (Αντώνιος, Κάρολος, …).

The 143, with the chain as the etymology gives it, cut after the first Latin term. "—" is a stage named
without a term, and a leading hyphen a suffix (-άρης).

| Word | Chain |
|---|---|
| -άρης | gkm -ᾱ́ρης > grc-koi -ᾱ́ρῐος > la -ārius |
| Αγρίππας | grc Ᾰ̓γρῐ́ππᾱς > la Agrippa |
| Αδόλφος | grc Αδόλφος > la Adolphus |
| Αδριανός | grc Ἁδρῐᾱνός > la Hadriānus |
| ακουμπάω | gkm ἀκ(κ)ουμπῶ > la accumbō |
| άμπακας | gkm ἄμπακος > it abaco > la abacus |
| Αντώνιος | grc-koi Ᾰ̓ντώνῐος > la Antōnius |
| Απρίλιος | grc-koi Ἀπρίλιος > la Aprīlis |
| Αρθούρος | grc Αρθούρος > la Arthurus |
| άρμα | gkm ἄρμα > la arma |
| άσπρο | gkm ἄσπρον > la asprum |
| άσπρος | grc-koi ἄσπρος > la asper |
| Αυγούστα | grc Ἀυγούστα > la Augusta |
| Αυγουστίνος | grc Αὐγουστῖνος > la Augustīnus |
| Αύγουστος | grc-koi Αὔγουστος > la augustus |
| Βάραγγος | gkm Βάραγγος > la-med Varingus |
| βαρβάτος | grc βαρβᾶτος > la barbatus |
| βάρκα | gkm βάρκα > la-lat barca |
| βενετικός | gkm Βενετικός > la veneticus |
| βέρα | gkm βέρα > vec vera > la viria |
| βότσαλο | gkm βήσσαλον > la-lat bessalis |
| βούλα | gkm βούλλα > la bulla |
| βούρτσα | gkm βρούτζα > la-vul — > gem-pro *burstiz |
| βράκα | gkm βράκα > grc-koi βράκες > la bracae |
| Γάιος | grc Γάϊος > la Gāius |
| Γαλλία | grc Γαλλία > la Gallia |
| γαρδούμπα | gkm γαρδούμιον > la caldūmen |
| γάτα | gkm γάτα > la-med gatta |
| γάτος | gkm γάτος > grc-koi κάτος > la cattus |
| Γενάρης | gkm Γεννάριος > la Iānuārius |
| γκαρίζω | gkm γκαρίζω > grc-koi ὀγκαρίζω > la oncare |
| γκουβέρνο | gkm γκουβέρνο > la gubernum |
| γούβα | gkm γουβάς > la cavea |
| Δεκέμβριος | grc-koi Δεκέμβριος > la Decembrius |
| διαμάντι | gkm διαμάντιν > it diamante > la-lat diamas |
| Δόμνα | grc Δόμνα > la domna |
| δούκας | gkm δούκας > grc-koi δούξ > la dux |
| Εδουάρδος | grc Εδουάρδος > la Edwardus |
| Θευδέριχος | gkm Θευδέριχος > la-lat Theodericus |
| Ιανουάριος | grc-koi Ἰανουάριος > la Iānuārius |
| Ιγνάτιος | grc Ἰγνάτιος > la Ignātius |
| Ιούλιος | grc-koi Ἰούλιος > la iūlius |
| Ιούνιος | grc-koi Ἰούνιος > la iūnius |
| καβάλα | gkm καβάλα > vec cavala > la-lat caballa |
| κάγκελο | gkm κάγκελον > la cancellus |
| κάδρο | gkm κάδρον > vec quadro > la quadrum |
| καλαμάρι | gkm καλαμάριον > la calamārius |
| κάμαρα | gkm κάμαρα > la-vul camara |
| καμπάνα | gkm καμπάνα > la-lat campāna |
| καμπαναριό | gkm καμπαναρειόν > la-lat campāna |
| κάμπος | gkm κάμπος > la campus |
| καντάρι | gkm καντάρι > ota قنطار > ar قِنْطَار > gkm κεντηνάριον > la centēnārium |
| καντήλα | gkm καντήλα,κανδήλα > grc-koi κανδήλα,κανδήλη > la candela |
| Κάρολος | grc Κάρολος > la Carolus |
| καρότο | grc-koi καρῶτα > la carota |
| Καστάνιτσα | gkm Κωστάντζα > la cōnstantia |
| κάστρο | gkm κάστρον > la castrum |
| κελί | gkm κελλίν > grc-koi κελλίον > grc κέλλα > la cella |
| κίτρινος | grc-koi κίτρινος > la citrus |
| κίτρο | grc-koi κίτρον > la citrum |
| κλεισούρα | gkm κλεισούρα > la-lat clausūra |
| κλότσος | gkm κλότσος > la-med calcio |
| κόθρος | gkm κόδρα > la quadra |
| κόμης | grc-koi κόμης > la comes |
| κουβέντα | gkm κομβέντον > la conventus |
| κουμάρι | gkm κουκουμάριον > grc-koi κούκουμα > la cucuma |
| κούνια | gkm — > la cunae |
| κούπα | gkm κοῦπα > grc κοῦπα > la-lat cuppa |
| κουτσός | gkm κουτσός > cu-bgm коуцъ > sla-pro *kucъ > grc-koi κοξός > la-lat coxus |
| Κωνσταντίνος | grc-koi Κωνστᾰντῖνος > la Cōnstantīnus |
| Κωνσταντῖνος | grc-koi Κωνστᾰντῖνος > la Cōnstantīnus |
| λαρδί | gkm λαρδίον > grc-koi λάρδος > la lārdum |
| λουκάνικο | gkm λουκάνικον > la lūcānica |
| λουλούδι | sq lule > grc-koi λειρίον > grc λείριον > grc *λίλιον > la lilium |
| μα | gkm μά > it ma > la magis |
| μάγουλο | gkm — > grc-koi μάγουλον > la-lat magulum |
| Μάιος | grc-koi Μάϊος > la Māius |
| μαντήλα | gkm μαντήλη > la mantēle |
| μαξιλάρι | gkm μαξιλάριν > la māxillāris |
| Μαρκίων | grc-koi Μᾱρκῑ́ων > la Mārcus |
| Μάρτης | gkm Μάρτης > grc-koi Μάρτιος > la Martius |
| μάστορας | gkm μάστορας > gkm μαΐστωρ > la magister |
| μεδούλι | gkm μεδούλιον > la medulla |
| μίλι | gkm μίλι > grc-koi μίλιον > la mīlia |
| μουλιάζω | gkm *μουλιάζω > la-lat — > la-vul *mollio |
| μούρη | gkm μούρη > it murri > la-vul *murrum |
| μούστος | grc μοῦστος > la mustum |
| μπισκότο | gkm μπισκόττιν > it biscotto > la bis- |
| μπουγάτσα | gkm πογάτσα > la-lat focācium |
| μπουκάλι | gkm μπουκάλιν > vec bocal > it boccale > scn buccali > la baucalus |
| μπούφος | gkm μποῦφος > la-lat būfus |
| Νοέμβρης | gkm Νοέμβρης > la november |
| Νοέμβριος | grc-koi Νοέμβριος > la Novembrius |
| νονός | gkm νονός > grc-koi νόννος > la-lat nonnus |
| νούμερο | gkm νούμερος > it numero > la numerus |
| ξινάρι | grc ἀξίνη > la ascia |
| Οκτώβρης | gkm Ὀκτώβρης > grc-koi Ὀκτώβριος > la Octōber |
| Οκτώβριος | grc-koi Ὀκτώβριος > la Octōber |
| παλαμάρι | gkm παλαμάριον > it palamara > la-med palamarius |
| πάπας | gkm πάπας > la-med papa |
| παρόλα | it parola > fr parole > la-lat parabola |
| Παύλος | gkm — > grc Παῦλος > la Paulus |
| πιάτο | gkm — > it piatto > la-vul — > grc πλατύς |
| πλάνη | gkm — > la-lat plāna |
| πόρτα | gkm — > grc-koi πόρτα > la porta |
| πουκάμισο | gkm πουκάμισον > la-med — > la-lat camisia |
| πουλί | gkm πουλλίν > la pullus |
| πουλλίν | gkm πουλλίν > la pullus |
| πουτάνα | gkm πουτάνα > it puttana > fro putain > la puta |
| ρήγας | grc-koi ῥήξ > la rēx |
| Ροβέρτος | grc Ροβέρτος > la Rōbertus |
| ροδάκινο | gkm ῥοδάκινον > grc-koi — > la duracinum |
| Ρώμη | grc Ῥώμη > la Rōma |
| σαβούρα | gkm σαβούρα > la-lat saburra |
| σαΐτα | gkm σαγίτα > grc-koi σαγίττα > la sagitta |
| σαπούνι | gkm σαπούνιν > grc-koi σᾱπώνιον > la sāpō |
| Σεπτέμβριος | grc-koi Σεπτέμβριος > la Septembrius |
| σίκαλη | gkm σίκαλη > la sēcale |
| Σιλουανός | grc Σῐλουᾱνός > la Silvānus |
| σκάλα | gkm σκάλα > la scāla |
| σκαμνί | gkm σκαμνί > grc-koi σκάμνον > la scamnum |
| σκούπα | gkm σκοῦπᾰ > la scōpa |
| σκούρος | gkm σκοῦρος > vec — > it scuro > la obscūrus |
| σούβλα | gkm σούβλα > la sūbula |
| σουβλί | gkm σουβλί > la sūbula |
| σούρβο | gkm σοῦρβον > la sorbum |
| σπίτι | gkm σπίτιν > grc-koi ὁσπίτιον > la hospitium |
| στάβλος | grc-koi στάβλος > la stabulum |
| στρίγκλα | gkm στρίγκλα > la strigula |
| τάβλι | gkm τάβλι > grc-koi τάβλα > la tabula |
| Τιτάνας | grc Τιτάν > la Titan |
| τούρτα | grc τούρτα > la turta |
| τρούλος | gkm τροῦλλος > la trulla |
| φασκιά | grc-koi φασκία > la fascia |
| φασκιώνω | gkm φασκιώνω > grc-koi φασκιῶ > la fascia |
| φασόλι | gkm φασόλιν > grc-koi φασίολος > la phaseolus |
| φασούλι | gkm φασούλιν > grc-koi φάσουλος > la phaseolus |
| Φλεβάρης | gkm Φλεβάρης > grc-koi Φεβρουάριος > la Februārius |
| φούντα | grc-koi φοῦνδα > la funda |
| φούρναρης | gkm φουρνάρης > la-lat furnārius |
| φουρτούνα | gkm φορτούνα > vec fortuna > la fortūna |
| Φραγκίσκος | grc Φραγκίσκος > la Franciscus |
| φράουλα | gkm φράγουλα > la-vul *frāgula |

Other codes in the table: ar Arabic, cu-bgm Middle Bulgarian, fr French, fro Old French, gem-pro
Proto-Germanic, it Italian, ota Ottoman Turkish, scn Sicilian, sla-pro Proto-Slavic, sq Albanian, vec
Venetan.

## 5. Katharevousa

84 etymologies mention Katharevousa: 67 by name, and 17 more only through `el-kth`, the code Wiktionary
gives the variety, used as a language in templates (`{{lbor|el|el-kth|ἀγαπόρνις}}`,
`{{bor+|el|el-kth|αποσύνδεσις}}`). Read one by one, they fall into four groups.

**A word dated in Katharevousa (17).** "Attested since 1856 in Katharevousa as θερμοκήπιον":

| Year | Word | Form in Katharevousa |
|---|---|---|
| 1728 | αρχιπέλαγος | ἀρχιπέλαγος |
| 1766 | θερμόμετρο (first attested by Nikephoros Theotokis) | θερμόμετρον |
| 1833 | αυτοδικία | αὐτοδικία |
| 1833 | συνταξιούχος | συνταξιοῦχος |
| 1835 | χειροκρότημα (in the plural) | χειροκροτήματα |
| 1838 | ψηφοδέλτιο | ψηφοδέλτιον |
| 1856 | θερμοκήπιο | θερμοκήπιον |
| 1871 | μετάλλιο | μετάλλιον |
| 1873 | απέταλος | ἀπέταλος |
| 1881 | ωρίμανση | ὡρίμανσις |
| 1886 | χαρτομάντης | χαρτομάντις |
| 1887 | άσφαιρος | ἄσφαιρος |
| 1887 | διαφήμιση (with its modern sense) | διαφήμισις |
| 1888 | αποχωρητήριο | ἀποχωρητήριον |
| 1888 | ψευδαίσθηση | ψευδαίσθησις |
| 1891 | σφυγμομέτρηση | σφυγμομέτρησις |
| 1897 | αλεξιβρόχιο | ἀλεξιβρόχιον |

**Katharevousa as the source of the word or of its base (39).** "From Katharevousa καθυστέρησις", "Via
Katharevousa" (κοιτίδα), "Inherited from Katharevousa ἀναφυτεύω", "Probably from Katharevousa σαγόνιον"
(σαγόνι), and the borrowings from `el-kth` (αγαπόρνις, αποσύνδεση, σημειωματάριο, ταχυδρομείο, …).

**Set phrases and stereotyped expressions (7).** κατά πάσα πιθανότητα and εν πάση περιπτώσει, "Katharevousa
set phrase"; εν τη γενέσει and εν τω γίγνεσθαι, "Learned stereotypical Katharevousa expression"; εις
μνήμην, τι δέον γενέσθαι and το δέον γενέσθαι, a learned "stereotype expression from Katharevousa".

**Other mentions (21).** A form "found in Katharevousa" (κόπτω), an infinitive "used in Katharevousa"
(γενέσθαι), a calque made "via Katharevousa" (αεροπλανοφόρο), a word with a "formal Katharevousa ending
-ον" called a misconstruction (αεροδρόμιον), "Formal syntax as in Katharevousa" (εκ των υστέρων);
δωδεκαθεϊσμός and τοπωνυμία name it only inside a reference.

15 of the calque and semantic-loan entries of the census are among the 84 (θερμοκήπιο, Μεσαίωνας,
μειονότητα, τις προάλλες, …). The history of Katharevousa itself is not told here; see
[Wikipedia](https://en.wikipedia.org/wiki/Katharevousa).

## 6. The claims of the outline against Wiktionary

| The outline says | Wiktionary records |
|---|---|
| **Word for word.** influence (in- + fluere) → επιρροή (επί- + ροή); impression (in- + premere) → εντύπωση (εν- + τύπωση); internet (inter- + net) → διαδίκτυο (δια- "between" + δίκτυο); supermarket (super- + market) → υπεραγορά (υπερ- + αγορά). | Recorded for one word, and otherwise: επιρροή is a semantic loan of French influence, in a word learned from Ancient Greek ἐπιρροή. For εντύπωση and διαδίκτυο the etymology gives the Greek parts and names no model (and glosses διά "by"). υπεραγορά has no etymology. |
| **The Latin part of a hybrid replaced.** television → τηλεόραση, automobile → αυτοκίνητο. | Both are calques, of the French words télévision and automobile. |
| **Free translation or coinage.** computer → υπολογιστής, software → λογισμικό. | υπολογιστής is a calque, of French calculateur "calculating person", after English calculator. λογισμικό has no etymology. |
| **History.** The Katharevousa movement, promoted as state policy after the independence of the 19th century, drove out Turkish, Italian and French words; Dimotiki became the official language in 1976. | Not in Wiktionary. It mentions Katharevousa in 84 etymologies and dates 17 words in it, from 1728 to 1897 (section 5). |
| **Register.** The purified word in public use and in writing, the loanword in everyday conversation: υπεραγορά / σούπερ μάρκετ, διαδίκτυο / ίντερνετ, υπολογιστής / κομπιούτερ. | The three pairs are recorded as synonyms or related terms, without a label of register. Over whole groups, "colloquial", "informal", "slang" and the like stand on 52 of 994 loanwords and 5 of 1,187 calques and semantic loans; "formal", "learned" and "literary" on 33 of the latter and 1 of the loanwords (section 3). |
| **Old loans.** πόρτα < porta, σπίτι < hospitium, κάστρο < castrum came in under Rome and Byzantium, are assimilated basic words, and were hardly objects of the purification. | The Latin words are those, through Koine and Byzantine Greek; only πόρτα's entry says "borrowed". That they lay outside the purification is not said. They are three of the 143 words whose etymology goes back to Latin that way (section 4). |
