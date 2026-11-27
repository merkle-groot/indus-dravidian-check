# Checking "Indus Script Read as Early Dravidian" (Raj 2026, v0.7)

Siva Raj's preprint ([Zenodo 10.5281/zenodo.24383779](https://doi.org/10.5281/zenodo.24383779),
[thread](https://x.com/jaravis/status/2125302028062822491)) says the Indus script writes an early
Dravidian language, that Tamil fits the seals and Sanskrit doesn't, and that signs read as "armlet",
"copper" and "smith" turn up on bangles and copper tablets, the objects they name.

The deposit is unusually open: it ships the test code, the inputs and a register of 494 tests. That
makes it possible to rerun the main tests with the author's own code and see what they respond to.
This repo does that in four small scripts. They download the deposit's files and the pinned corpus
at run time, so nothing of theirs is copied here.

## Run it

Python 3 and git, nothing else. The language test takes about a minute on eight cores.

```
python3 fetch.py          # Zenodo files (md5 checked) + the corpus at the pinned commit (sha256 checked)
python3 language_test.py  # the Tamil vs Sanskrit contest, as published and with controls
python3 object_marks.py   # armlet / copper / smith, counting copies vs inscriptions
python3 coverage.py       # what "86% of sign uses" measures
python3 register.py       # the register entries quoted below
```

## 1. The language test doesn't depend on the pictures or the sign order

The contest (paper section 6, register M1, archive folder `REP-1`) gives each of 69 common signs a
few candidate name parts that translate its picture or sound close to a translation, picks readings
on half the seals, and scores the other half against a model of real names. The score is the fit
with real names minus the fit with the same names scrambled. `language_test.py` runs the archived
`contest.py` unchanged for the baseline (all 40 runs come out identical to the deposit's own
outputs), then with one thing broken:

| What was changed | Tamil | Sanskrit |
|---|---|---|
| Nothing (the published run) | +223, 10 of 10 seeds above 0 | −13, 4 of 10 |
| Each sign given another sign's picture words (5 different shuffles) | +196 to +279, 9–10 of 10 | −14 to +24, 4–6 of 10 |
| Signs swapped between seals of the same length, each keeping its position | +252, 10 of 10 | +6, 6 of 10 |
| Every seal read in the wrong direction | +307, 10 of 10 | −97, 0 of 10 |
| Sign order shuffled inside each seal | −18, 4 of 10 | −105, 0 of 10 |

Tamil keeps its score when every sign carries the wrong picture, and scores higher when the seals
are read backwards. The only change that removes it is the one that destroys the first and last
positions. So the test is picking up one thing: Indus seal texts have a fixed opening and a fixed
ending, and Old Tamil names have parts that keep to the start or the end (place, given name,
honorific). It isn't evidence that the signs mean the Tamil words.

Sanskrit couldn't match that pattern on these inputs. The deposit's own `REP-1/RESULT.md` gives the
reasons: 57% of the Vedic names are a single unsplit word (Tamil 20%), so scrambling them changes
little, and Sanskrit got 1.1 candidate words per sign against Tamil's 2.5.

## 2. The object marks come from counting copies

The paper (section 11.1) counts every inscribed face. Everywhere else it counts each distinct text
once, because tablets were made in sets ("we count each distinct text once", section 5.2).
`object_marks.py` reproduces the deposit's counts and then counts each inscription once per object
type:

| Sign, object | Every copy (as published) | Each inscription once |
|---|---|---|
| 840 "armlet", bangles | 10 of 50 vs 122 of 5,630, p = 1.5e-7 | 4 of 39 vs 101 of 3,875, p = 0.02 |
| 061 "copper", copper tablets | 21 of 230 vs 72 of 5,450, p = 6.4e-11 | 3 of 98 vs 57 of 3,816, p = 0.19 |
| 705/706 "smith", copper tablets | 34 of 230 vs 286 of 5,450, p = 1.4e-7 | 7 of 98 vs 247 of 3,816, p = 0.45 |
| 790 "light, luster", bangles (left out of the paper) | 7 of 50 vs 47 of 5,630, p = 3.4e-7 | 5 of 39 vs 40 of 3,875, p = 6.9e-5 |

The deposit's multiple-testing line is p < 1.9e-5. The copper sign's 21 tablets carry three
inscriptions, and one of them accounts for 14 tablets; the smith sign's 34 tablets carry seven.

The armlet case is fairer to count bangle by bangle, since each bangle was inscribed on its own.
But sign 840 looks like two rings, and the paper itself says the match "does not by itself confirm
the language: a sign that looks like two rings would mean 'ring' in any language." The thread's
final slide says the opposite ("the Indus script is confirmed as Dravidian"). On the paper's own
count, sign 790 is tied to bangles about as strongly, and its reading doesn't name a bangle; the
register (OM1) notes it passed and was left out.

The thread compares this to how Linear B was confirmed, which the paper (section 2) describes as the
Pylos tripod tablet: a new tablet, read correctly with values Ventris had already fixed. These
checks ran on the same corpus the readings came from, and the first one was, in the register's
words, "noticed while browsing the cards" (EX18).

## 3. "86% of sign uses" measures sign frequency

| | Sign uses | Complete faces fully read | Distinct complete texts fully read |
|---|---|---|---|
| Their 150 read signs | 86.2% | 62.6% | 51.4% |
| The 150 commonest signs, with any values at all | 89.5% | 68.6% | 56.0% |

The coverage figures reproduce, but a set of 150 guesses for the commonest signs covers more.
Coverage says how common the read signs are, not whether the readings are right.

## 4. What the deposit's register records

`register.py` prints these entries in full.

- Five findspot tests planned in advance (G63, G64, G67, G69, G81) checked whether readings match
  where seals were found or where crafts were practised. All five came back "not supported". The
  v0.7 paper doesn't mention them; its archaeology section says "No area contradicts the readings",
  and the thread shows single seals.
- The "copper" reading for 061: 0 of 3 picture judges (E8); its name-list score halves without the
  Chola royal name *Cempiyaṉ* (D64); in the meaning test all six judges passed "gold" and three
  passed "copper" (X4b).
- The picture pass bands were reset after one round's results (V2-P-C, recorded as "CHANGE AFTER
  RESULTS"), and the author's own judgment stands in for the picture test on four signs, including
  176 *iruppu* "storehouse" (V3-224-S, M6).

These are all disclosed in the register, which is to the author's credit.

## What holds up, and what this doesn't check

The structural findings (a word-sign script, an opener / middle / number / ending frame, one system
across the cities) agree with long-published work by Mahadevan, Parpola and others. They don't
point to any language.

Not checked here: the Tamil vs Munda village-name contest (same scorer, not rerun), the Rigvedic
loanword argument, and the Tamil behind individual readings.

## Sources

- Raj, S., with Claude (Anthropic). 2026. *Indus Script Read as Early Dravidian, with AI
  Assistance*, v0.7. Zenodo. https://doi.org/10.5281/zenodo.24383779. CC BY 4.0. Files are
  downloaded at run time; `language_test.py` adds two control hooks to the archived `contest.py`
  in a local working copy.
- Corpus: ICIT (Wells and Fuls), as copied in
  [yajnadevam/lipi](https://github.com/yajnadevam/lipi) at commit `fc8813a5`, the file the deposit
  names (sha256 `b8dcb325…`). Not redistributed.
