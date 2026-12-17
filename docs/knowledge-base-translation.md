# Translating a knowledge-base batch

`scripts/knowledge_base_import.py batches` cuts the extracted knowledge base into
batch files of about a dozen knowledge points with their exercises, written in
Chinese. A translator - a person or a model - fills one batch at a time and writes
`<batch>.out.json` next to it; `merge` then checks every record and refuses what
breaks a rule below. The batches and their translations stay out of the repository
(the upstream licence is CC BY-NC 4.0).

## Output

```json
{
  "batch": "mathematics-001",
  "points": {
    "kb-m-p001": {
      "unit": "zahlen-u5",
      "de": {"name": "...", "description": "...", "mastery": ["...", "..."]},
      "en": {...}, "fr": {...}, "it": {...}
    }
  },
  "exercises": {
    "kb-m-p001-q1": {
      "de": {"prompt": "...", "answer": "4", "accepted": [], "explanation": "..."},
      "en": {...}, "fr": {...}, "it": {...}
    },
    "kb-m-p001-q4": {
      "de": {"prompt": "...", "choices": ["...", "...", "..."], "explanation": "..."},
      "en": {...}, "fr": {...}, "it": {...}
    },
    "kb-m-p001-q9": {"drop": "why this exercise cannot be carried over"}
  }
}
```

- Every point and every exercise of the batch gets an entry, in all four locales
  `de`, `en`, `fr`, `it`, or - exercises only - a `drop` with its reason.
- `unit`: the id of the star from the batch's `units` whose title and scope fit
  the knowledge point best. In a language subject the stars are situations of
  life and grammar: vocabulary, everyday expressions and reading or writing tasks
  go to the situation they are about (school vocabulary to the school star, a
  letter of invitation to celebrations); grammar, sounds and word formation go to
  the grammar star of the structure they practise, whatever the topic of the
  example sentences.
- `mastery`: as many criteria as the source has, in the same order.
- Choice exercises: `choices` in the source's order, one text per option and no
  letter in front; the right option stays the one at `answerIndex`. Options must
  stay distinct from one another.
- Answer exercises: `answer`, and `accepted` for other ways of writing the same
  answer. An answer that is a plain value (`4`, `-3, -1/2`, `x=2`, `3/4`) is
  copied exactly; an answer with words or units is translated (`12厘米` → `12 cm`).
  Answers in a list keep the comma: `3, -3`.

## Rules

- No Chinese characters anywhere in the output, including punctuation: use
  `,` `(` `)` `:` `?` and the quotation marks of the target language.
- **Leave the textbook behind.** Nothing may name or point at a textbook, an
  edition, a publisher, a curriculum standard, a unit or chapter number, a page,
  or "this map". A convention the source attributes to the textbook ("按教材约定")
  is stated as a convention: "By convention, ...". The knowledge point's name and
  description say what is learnt, never where it sits in a book.
- **Localise to Switzerland.** Money in 元/角/分 becomes francs and centimes with
  the same numbers (1 元 → 1 Fr., 1 角 → 10 Rp. / 10 ct.; in `en` francs are
  written `CHF`: 1 元 → 1 CHF, "7 CHF", "$45$ CHF"); Chinese personal names
  become names common in Switzerland; Chinese places, festivals and stories become
  neutral or Swiss ones when the mathematics does not depend on them. Metric units
  stay. Drop an exercise that only works with Chinese traditional units (斤, 亩,
  里), Chinese characters, Chinese idioms or poems, or facts about China.
- **Keep the mathematics exactly.** Numbers, formulas, variables, units and the
  order of options do not change. A letter that names something - a variable, a
  point, a line, a set, an event, a body - is a formula in every locale, as in
  `de`: "$a$, $b$ and $c$", "class $A$", "the $n$th term", "l'$n$-esimo", never
  "a, $b$ and $c$". Only the article "a", the French verb "a", a unit after a
  number (2 A, 18 J) and a label written plain in `de` too stay plain. Keep the source's decimal point in numbers.
  If the source answer is wrong or the prompt is ambiguous, drop the exercise and
  say why rather than repair it.
- **English as a subject.** English words, sentences and options that are the
  material being learnt stay exactly as they are in every locale; only the
  instructions, explanations and Chinese glosses are translated into the locale's
  language (in `en`, the instructions are in English too). A task that asks for the
  English of a Chinese phrase asks for the English of the same phrase in the
  locale's language. Drop a task that depends on Chinese pronunciation or Chinese
  grammar.
- **Register.** Address the student with du / tu / tu and you. German follows
  Swiss spelling: `ss`, never `ß`. Keep prompts as short as the source.
- Names of knowledge points: a short skill title (at most 80 characters) in the
  style "Brüche addieren", "Adding fractions", "Additionner des fractions",
  "Addizionare frazioni"; no grade, no numbering.

## Localising what is left of China

A second pass reads every translated batch of a subject and rewrites what still
carries a Chinese or China-specific context, in all four locales at once:

- **People**: Chinese names (Li Ming, Chen Jie, Zhang Peng, Wu Yifan ...) become names
  common in Switzerland or Europe (Lena, Noah, Luca, Mia, Elena, Jonas ...); famous
  Chinese people (Tu Youyou, Li Bai, Yuan Longping, Yang Liwei ...) become comparable
  European or Swiss figures (Marie Curie, Goethe, Albert Einstein, Claude Nicollier ...).
- **Places**: China, Chinese cities, provinces, rivers and sights become Swiss or
  European ones (Zürich, Genf, Lugano, the Rhine, the Matterhorn, the Eiffel Tower ...).
- **Festivals and customs**: Spring Festival, Mid-Autumn, Dragon Boat, Lantern Festival,
  National Day, red envelopes ... become Christmas, New Year, Easter, the Swiss
  National Day (1 August), Fasnacht, Sechseläuten, birthdays, Chalandamarz ...
- **Food and things**: dumplings, mooncakes, zongzi, chopsticks, kung fu, pandas,
  calligraphy, yuan ... become Swiss or European ones (Rösti, Fondue, Zopf, Grittibänz,
  Birchermüesli, cutlery, football, skiing, francs ...).
- **School and society**: the Gaokao, Chinese school terms, China's space missions or
  facts about China become their Swiss or European counterparts (Matura, Gymnasium,
  ESA, Swiss facts), or the exercise is dropped when the fact itself is the point.

In this pass the English material of an English exercise may change too, as long
as the grammar or vocabulary it tests stays exactly the same: the right option stays
the right option, at the same position, and every locale tells the same story.
Numbers and answers of mathematics and physics do not change.

## ZAP exercises

The exercises adapted from ZAP papers (#106) - new numbers and a new story for
every original task - join the knowledge base. Each one is filed under the
mathematics knowledge-point star it practises and tagged with its question type,
and translated from German into English, French and Italian:

- The German text stays as written; fix only `ß` (→ `ss`) or an obvious slip.
- Formulas are LaTeX between `$...$`: keep every formula exactly, in every locale,
  and a letter the German writes as a formula (`$a$`, `$A$`, `$n$`) stays one.
- Numbers, answers and accepted answers keep their values. A unit or word in an
  answer is translated (`Fr.` stays `Fr.` in `fr` and `it` and is `CHF` in `en`;
  `Minuten` → `minutes`).
- The context is already Swiss; keep it (names, places, francs) in every locale.
- `star`: the knowledge-point star whose title and scope fit the task best - judge
  from the task, not from the ZAP knowledge card it was filed under before.
- Drop a task (`{"drop": "<reason>"}`) whose answer is wrong or ambiguous, or that
  needs a figure to be solved.

A task already published in a `zap1-*` lesson on the ZAP stars (#423) is left out
of the `--zap` sets: `scripts/knowledge_base_zap_line.json` lists those exercise ids,
and `manifest --zap` drops them, so the same task is not live twice (#742). The
tasks it keeps take the `kb-` prefix of the published sets (`kb-zap-stoa-…`), so a
manifest made again updates them instead of adding them under a second id.

## Exercises with a figure

An exercise may show a figure: an SVG drawing, in the prompt or in an option. The
platform shows it as written, so it is held to an allowlist of shapes, text and
arrow markers (`stoa.services.figure_svg`). When translating one:

- The drawing stays exactly as it is - every element and every attribute. Only the
  words inside `<text>` and `<tspan>` change, into the locale's language.
- A figure whose labels are numbers, letters or units only is not repeated per
  locale: leave `figure` (or `choiceFigures`) out and the source figure is shown.
- A figure with Chinese labels needs a translated `figure` in every locale, and an
  option figure a translated entry in `choiceFigures` (one per option, `""` where
  an option has none).
- Everything else above still applies: no Chinese left, Swiss context, numbers and
  answers unchanged, and a question type from the batch's `questionTypes`.

A choice exercise whose options are pictures was translated once without them; its
figure version replaces it in the manifests (`with_figures`).

## ZAP tasks with a figure

A ZAP task the student solves by looking at a figure - and answers with one typed
value - is adapted like every other ZAP task (new numbers, new story, same
structure, difficulty and kind of answer) and gets a figure drawn for the adapted
numbers:

- The figure is SVG within the allowlist of `stoa.services.figure_svg`: lines,
  rectangles, circles, ellipses, polygons, polylines, paths, text and arrow
  markers; `fill`/`stroke` with `currentColor` or plain colours. Dimensions in the
  figure must agree with the prompt - the figure is part of the task.
- Labels are German in `de`. When the figure carries words, every other locale gets
  the same drawing with its words translated; labels of numbers, letters and units
  only are drawn once.
- `check` is a Python expression recomputing the answer from the adapted numbers
  (`F` = Fraction, `gcd`, `lcm`, `math`); the check refuses a task whose expression
  does not give the German answer.

## German as a subject

German as a first language (#498) has no upstream: its exercises are written for
STOA in German, already Swiss, and the batches of `.scratch/kb-german/` are
translated from German into English, French and Italian.

- **The German material stays German in every locale**: the words, sentences, texts
  and options the exercise is about, and the answer with its accepted answers, are
  the same in `en`, `fr` and `it` as in `de`. Only the instructions and the
  explanation are translated. Grammatical terms that are the material - `Nomen`,
  `Akkusativ`, `Präteritum`, `Regieanweisung` - stay German, with the locale's word
  in brackets where the student first meets the term: "Genitiv (genitive)", "the
  Regieanweisungen (stage directions)", "Verbzusatz (particule séparable)". Where
  that gloss would give the answer away ("What is a Verbzusatz?"), it goes in the
  explanation.
- **A statement about the material is an instruction.** An option that says
  something about a word, a text, a narrator or a term - «Er ist genauer als sein
  Oberbegriff.», «Er erzählt in der Ich-Form.», a definition of a Verbzusatz - is
  translated like the prompt, its German terms and quoted examples kept: "It is
  more precise than its Oberbegriff (generic term).". Only the material itself -
  German words, sentences, excerpts, word forms, the term names a task asks to
  choose between - stays German.
- `de` is the source as written; fix only an obvious slip.
- Swiss spelling throughout: `ss`, never `ß`. An answer a student may type with `ß`
  lists that spelling in `accepted` - except in a spelling exercise, where the
  spelling is what is asked.
- The judge compares an answer - a typed one or the chosen option - after
  lower-casing it, collapsing spaces and dropping a final full stop, and `merge`
  refuses options that read the same that way. So capitals are never asked by
  options that differ only in case: print the sentence in small letters and ask
  which word is written with a capital, or how many are (a number). Punctuation
  is a choice of fully written sentences that differ in the mark being tested
  (never only in a final full stop), or a number ("How many commas are missing?").
- Swiss words in the prompts (`Velo`, `Trottoir`); a typed answer accepts the
  German one as well (`Fahrrad`, `Gehsteig`).
- `unit`: the point's star as written in the source; a German point is filed under
  its final star, not a coarse one.
