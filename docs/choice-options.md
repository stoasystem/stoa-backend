# Writing the wrong options of a choice exercise

For mathematics exercises with one right option (`multiple_choice`) that are new, or
that are being changed for another reason. Exercises already live are not reworked just
to meet these rules. An exercise about a concept or a language follows rules 1, 4, 5, 6
and 7 only.

The rules come from the error-cause pilot on 19 fraction exercises (stoa-backend#798):
only 17 of its 51 wrong options could be traced to one clear error as they stood.

## The options

1. **Write the error first, then the option.** For every wrong option you can say which
   step the student got wrong to arrive at it. Leave out an option you cannot explain.
2. **Choose the numbers in the prompt first.** The right answer and the results of the
   common errors must all differ in value. Otherwise a student who made the error is
   judged right, or the option does not show which error it was.
3. **Keep the form the error produces.** If it gives 6/8, write 6/8, not 3/4.
4. **The right answer does not stand out.** Its length, form and complexity are like
   those of the other options.
5. **Fewer options rather than a filler.** Without a third common error, two wrong
   options are enough.

## The error causes

A wrong option may carry a cause in `option_error_causes`: a category and one sentence
for the teacher in `de`, `en`, `fr` and `it` (`src/stoa/services/error_causes.py`; the
term 错因 is defined in `CONTEXT.md`).

6. **One option, one error.** If two equally common errors lead to the same option,
   replace the option or leave it without a cause.
7. **The same error has the same sentence, word for word.** The teacher's preparation
   counts causes by category and exact sentence, so two wordings count as two errors.
   Look for an existing sentence before writing a new one. A sentence names no numbers
   from the exercise.
8. **Choose the category in this order:**
   1. misread the operation or left out a step: `deviation`;
   2. used a rule where it does not hold, though it holds elsewhere: `application`;
   3. the concept or the method itself is wrong: `structural`.

   `metacognitive` (does not know they do not know) cannot be told from one picked
   option, so do not use it here.

## Before it goes live

Someone who has not seen the written causes, a person or an AI, recalculates every
option and confirms that exactly one is right. The validation report does not do this:
it refuses options that read the same, but accepts options of equal value such as 1/2
and 2/4.

## Example

2/3 × 4/5 = **8/15**

| Wrong option | Error | Category | Sentence (`de`) |
|---|---|---|---|
| 6/8 | adds numerators and denominators: (2 + 4)/(3 + 5) | `structural` | Addiert die Zähler und die Nenner, statt sie zu multiplizieren. |
| 10/12 | multiplies crosswise: (2 · 5)/(3 · 4) | `application` | Multipliziert über Kreuz und wendet damit die Regel für die Division an. |
| 22/15 | adds instead of multiplying: 10/15 + 12/15 | `deviation` | Addiert die beiden Brüche, statt sie zu multiplizieren. |
