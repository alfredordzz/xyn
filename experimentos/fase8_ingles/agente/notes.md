# Notes on learning Xyn from the guide

Marks: **[hit]** I ran into it while writing the tool. **[probe]** I found it afterwards, by breaking copies of the tool on purpose to read the messages and check that the properties catch errors.

## Guide: missing, late, confusing or wrong

1. **[hit] A test helper is not free to build records with a date, although the guide says so.** I wrote a helper used only by properties, `fn o_one(tolerance, e, calibrated, u) -> Instrument`, that builds an instrument from its parameters. The guide says «In the functions that only the properties use, the origin is not checked either» and «Properties, and the functions that only the tests use, can build records with any value». The compiler rejected it with XV02. Written straight inside a property, the same record compiles. I ended up writing `offset: e as measured` in the helper, which the guide describes as «a statement that someone signs», for a made-up test value. It needed no `effects: counts`. Either the check or both sentences should change.
2. **[probe] How many cases a property runs is said in two ways.** «Properties» says 1000 combinations; further down, the advice on unused variables says «the same thing would be checked 300 times».
3. **[probe] The "simplest" counterexample is not the simplest when a range has a negative end.** The guide promises smaller numbers. With `between -40 and 40` I got `e = -40.0` where the failure did not depend on that value; with `between -5 and 5` and an always false property, `e = -5.0`. It moves to the lower end, not to 0, and that makes the counterexample look as if the sign or the size mattered.
4. **[hit] The size of the screen is never given.** «Programs with an interface» lists the figures but not the width and height of the canvas, whether it scrolls, whether `y` of a `Label` or `Sign` is the baseline, or how wide a text is. I assumed the baseline and an area of 1005 by 650, and wrote a property for zones only. I cannot know that the texts fit.
5. **[hit] What happens when two zones overlap is not said** (the top one, the first one, both?). I avoided it with a property that no two zones overlap.
6. **[hit] Fixed decimals: the guide says there are none, and gives no way out.** The specification asks for «0.020 mm». The guide only says that `text(0.020)` gives «0.02», near the end in «What there is not». There is no text length or padding either, so I wrote `three_decimals` with `floor` and hand-made zeros. A short recipe would help, since any tool with measurements needs it.
7. **[hit] `is` is not in «What is evaluated first».** I needed `not (ev is Calibrate | Undo | Restart)` and could not tell from the table whether the parentheses were needed or how far the `|` reaches. I kept the parentheses. «It goes where a comparison would go» only hints at it.
8. **[hit] The permission rules are spread out.** To write Calibrate I had to put together «Three ideas», «Counting and going back a day» and «Programs with an interface». There is no complete example of the most common case: an event that measures one record in a list and stores it with today's date. The only full `with` examples change a field of the model itself.
9. **[hit] `with` with a known value on an `or missing` field is not shown.** `i with { uncertainty: u }` works. The guide shows a plain value only when building a record, and speaks of `Missing` in a `with`.
10. **[hit] The header `# tests:` is not said to be optional or required**, nor whether something checks it. I declared six functions and never got any sign that the line was read.
11. **[hit] Random numbers with fractions are a nuisance for whole units.** I wanted whole microns. There is no range of integers, so I put `floor(...)` on every variable. The guide says the range gives «almost always the ends and the integers», and that "almost" forces the `floor`.
12. **[hit] The guide is long and the start has no whole program.** I read 640 lines before writing one. There is no small complete tool with a host to copy the order from (units, constants, types, data, rules, `update`, `draw`, `host`, properties). `host` itself comes almost at the end.

## Compiler messages

13. **[probe] Spanish in the output of an English program.** When a click breaks a contract: `path = [] · contrato roto: «days_left» requires m.today - i.calibrated <= 90`. It should be "broken contract". The variable is also called `path` there, although mine was `r`.
14. **[probe] A property without variables that breaks a contract fails without a reason.** In the same run, `FAILS «days left by hand...»` came out with nothing below it, while the properties with a path did name the contract.
15. **[probe] A fixed property that fails does not show the two sides.** For `[...] == [...]` with 8 elements it only says `FAILS «...»`, so you have to find out by hand which element is different.
16. **[hit] XV02 in a test helper gives the wrong advice.** It says to count the value or to mark the field `assumed` in the type. Neither is right for test data, and it does not say that the same record is allowed inside a property. `explain XV02` adds nothing: two lines and no example.
17. **[probe] XE01 and XE02 point at `fn update`, not at the branch.** «the event «Calibrate» reaches «counts»» marks the `fn` of the header line. The guide says the mark goes under what the message points at.
18. **[probe] No suggestion for a near miss.** `almost_equals(...)` gives only «unknown function «almost_equals»». `null`, `True` and `return` give «unknown name» or «expected the end of the line and got 'LIFETIME'», without naming `Missing`, `true` or "the last line is the value". The guide's own examples of messages («Xyn has no list indexes...») led me to expect more.
19. **[probe] One mistake gives two errors.** A call with one argument too few gives «takes 2 arguments and was given 1» and also «argument 1: expected World and got Instrument». `"Day " ++ (m.today - FIRST_DAY)` gives an XT01 and also an XU02 about the size of a `Label`, which is misleading: the number was meant for the text.
20. **[probe] Odd English.** «the constant «GREEN» declares Text and is worth Float»; «the case Missing is missing»; «the operation + needs a number and got Text» (it could say to use `++`); «adds µm with mm: the units do not match».
21. **[probe] Numbers are written in two ways in counterexamples**: `e = -40.0` for a variable, `offset: 0` inside a record. The guide says it is written as a Xyn value.
22. **[probe] `explain` for syntax errors points to «Expressions over several lines»**, whatever the error was (for example `match x:` or `%`).

## Words

23. **[hit] The commands stay in Spanish**: the guide and every error message tell an English reader to run `xync revisar`, `xync explicar`, `xync palabras`, `xync traducir`. This is the least English part of the whole experience.
24. **[hit] `Expired` cannot comfortably be my own state.** The specification calls the state EXPIRED, and the language uses `Expired` for `match ... at`. The guide advises `Lapsed`, so the code says one word and the screen another.
25. **[hit] `error` is a reserved word**, and "measured error" is the main value of this tool. A field may be called `error`, but a variable or parameter may not, so I called the field `offset` and the variable `e`. It reads worse than the specification.
26. **[hit] `though expired`** is understandable but not natural; "even if expired" is what I would have written. `as rewind` is also odd (a noun after `as`, where the others are units or `measured`). `at` with `Current`/`Expired`, `or missing`, `valid N days since` and `when` read naturally.

Times I ran check.sh before it first compiled: 1 (one failed run, with a single XV02 error; the second run compiled, with 35 of 35 properties passing).
