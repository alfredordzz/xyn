# Xyn guide · stable form · edition 9.62

Xyn is an experimental language. Its programs are checked before they run: the checker verifies types, effects, complete cases and contracts, units, the origin of each value and how long it stays valid, and it tests properties with thousands of random cases. This guide describes the **stable form** of the language: everything you need to write a tool, and nothing that may change without notice.

A form is stable when it meets five conditions: it has its section in this guide, an error code, traps kept in the compiler's tests, it survived an agent that tried to get around it with nothing harmful passing, and it is used in at least two tools. What does not meet them yet is at the end, in the appendix «Forms on trial»: you can use it, but it may change.

Xyn can be written in Spanish, German or English: the words change and the program is the same. This guide is the English one. A program in English goes in a file whose name ends in `_en.xyn`, such as `planner_en.xyn`; that is how the compiler knows its language. Check it with `xync check planner_en.xyn`.

The commands: `xync check` compiles a program and tests its properties, `xync explain XU01` says what an error code means, `xync translate --to es` writes the program in another language, and `xync words` lists the words. There is a whole small tool to copy from at the end of «Programs with an interface».

## File and register

The first line of a program declares its register. In the production register, each function must declare the type of each parameter, the type it returns and its effects.

    # register: production

Lines that start with `#` are comments. Indentation is 4 spaces and marks the blocks, as in Python. There are no braces or semicolons for blocks.

## Basic types

- `Decimal`: exact decimal numbers. Literals such as `12`, `0.95`, `-3.5`. It is the default number type.
- `Float`: floating point numbers, like those of JavaScript. A module that uses them says so on its second line with `# numbers: float`, and then all its numbers are `Float`. It is for programs with an interface, which are translated to JavaScript; for money and exact quantities, use `Decimal`. Mixing the two types does not compile without a written conversion.
- `Text`: between double quotes, `"Saltillo"`. Texts are joined with `++`. `text(n)` turns a number into a text. To search inside a text: `contains(t, part)`, `starts_with(t, part)` and `ends_with(t, part)` give a `Bool`. To compare texts written in different ways: `uppercase(t)` turns every letter into a capital, with its accent if it has one (`"epóxica"` gives `"EPÓXICA"`); `words(t)` splits a text at its spaces and drops the empty ones (`words("  Arrow  seal ")` gives `["Arrow", "seal"]`); and `join(xs, separator)` joins a list of texts with the separator between them. Together they normalize a text: `join(words(uppercase(t)), " ")`.
- `++` also joins two lists of the same type: `[a, b] ++ [c]` gives `[a, b, c]`.
- `Bool`: `true` and `false`. Operators `and`, `or`, `not`.
- `Nothing`: what a function that returns nothing returns.
- `List[T]`: a list of values of the same type.
- `Result[T, E]`: a value of type T or an error of type E.

Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`. Arithmetic: `+`, `-`, `*`, `/`. `==` and `!=` compare any pair of values of the same type: numbers, texts, `Bool`, cases, records and lists. `<`, `<=`, `>` and `>=` compare two numbers or two texts. Texts go in the order of the codes of their characters, the same as `by`: digits before capitals, capitals before lowercase, and accented letters after z. So `"MAT-1001" < "MAT-1010"`, but `"Z" < "a"`; to compare without regard to capitals, compare `uppercase(a) < uppercase(b)`.

## Functions

    fn name(a: Decimal, b: Decimal) -> Decimal
        effects: none
        requires: b > 0
        ensures: result >= 0
    =
        body

- `effects:` is mandatory in production. `none` if the function does not write to the screen or touch the outside.
- `requires:` (optional) is the entry condition. If someone calls the function without meeting it, the program stops with a contract error that says who called it and with which values.
- `ensures:` (optional) is the exit condition; the word `result` names what the function returns. If the function returns a `Result`, `result` refers to the value inside `ok`, and the condition is only checked when the function returns `ok`; an `error` does not break it.
- A function can call itself. Take care that the recursion ends; a `requires` helps to make it plain.
- The `=` sign goes alone on its line, with no indentation, and the body goes indented below it.
- The body is a series of lines; the last one is the value it returns. Intermediate values can be named with `name = expression`. To the right of `=` there can also be a whole decision, with an `if` that has its `else` or a `match`; each branch ends with the value:

        color = if over
            RED
        else
            GREEN
        tag = match o.mode
            Road -> "Road"
            Air -> "Air"
            Sea -> "Sea"

  An `if` without `else` cannot go there, because the name would have no value when the condition does not hold.

## Decisions

    if x > 10
        "high"
    else if x > 5
        "medium"
    else
        "low"

Each branch is an indented block. Branches can have several lines; the last one is the value.

When both branches are a short value, the decision fits on one line and can be used inside any expression: `if c then a else b`. The `else` is mandatory and both branches must give the same type:

    color = if over then RED else GREEN
    [Rect(x, y, 10, 10, if o.urgent then RED else GRAY) for o in orders]
    level = if x > 10 then "high" else if x > 5 then "medium" else "low"

The `else` takes everything that follows on the line: `if c then 1 else 2 + 3` gives 5 when c does not hold. To add to the result of the decision, put it in parentheses: `(if c then 1 else 2) + 3`. If a branch needs several lines, use the form with blocks.

## Your own types

A type with cases is written over several lines, one case per line, each with `|`. A case can carry data:

    type Transport =
        | Road
        | Air
        | Parcel(Decimal)

Cases are used by their name: `Road`, `Parcel(12.5)`. They are compared with `==`.

A record type is declared with its fields in braces (on one line, or over several while the brace is open):

    type Shipment = { waybill: Text, kilos: Decimal, transport: Transport }

It is built with the name of the type and all its fields: `Shipment { waybill: "G1", kilos: 30, transport: Air }`. A field is read with a dot, `s.kilos`, and a copy with changes is made with `with`: `s with { kilos: 40 }`. `with` goes after any expression that gives a record, also after a call: `base_shipment() with { kilos: 40 }`.

## Match: complete cases

    match t
        Road -> 4.5
        Air -> 18
        Parcel(rate) -> rate

A short branch goes on the same line, after `->`. A long branch goes below, indented: it can name intermediate values and ends with the value of the branch.

        Short(part, n) ->
            base = "short of " ++ text(n) ++ " of " ++ part
            if ends_with(folio, "-R")
                base ++ " (pending)"
            else
                base

The checker rejects a `match` that forgets a case. On a type with cases there is no catch-all case: you have to name each case, so that adding a new one forces you to review each `match` that handles it. Cases are tried in order and the first that fits wins. Only a `match` on a list, a number or a text can end with a name that takes everything else, and that name goes last.

Several cases that give the same are joined with `|`: `DayLess | DayMore -> move(o, a)`. A joined case cannot take data with names, because it would not be clear which case they come from; it can ignore them with `_`: `A(_) | B(_) -> 1`. When a case carries data the branch does not use, write `_` in its place: `Short(_, n) -> n`.

### Match on numbers and texts

A `match` can also split a number or a text by its value. Since there are infinitely many values, the last case is a name that takes any other, and the checker demands it:

    match d
        1 -> "Monday"
        2 -> "Tuesday"
        other -> "Day " ++ text(other)

    match key
        "MT-40" | "MT-41" -> SMALL_PALLET
        "BR-10" -> LARGE_PALLET
        _ -> SMALL_PALLET

Each value can appear only once, and a case after the final name is an error, because it would never be used. The final name (`_` or `other`) only works with written values: a `match` on a type with cases names all its cases, with `_` for the data it does not use, so that adding a new case forces you to decide what to do with it in each place. For ranges, like `d > 3`, keep using `if`.

A table by key (`match key` with texts) also ends with a name that takes any other key. If a key that does not exist should never arrive, return something that stands out (an empty list, or a case of your own) and make the events ignore keys that do not exist; a property can check it. Do not return a silent zero: a zero is also a value.

A case of your own can have the same name as the cases of `match ... at` (`Current`, `Expired`), but it is confusing to read; use another name (`Lapsed`).

### Case(..) and «is»

`Case(..)` is the case with whatever data it carries, without naming or counting them: `Line(..) -> []` instead of `Line(a, b, c, d, e, g) -> []`. It works in a `match` and in a joined case.

To ask whether a value is of a case, without writing a whole `match`, use `is`. It gives a `Bool` and goes where a comparison would go:

    e.state is Stopped                      # Stopped for any reason
    e.state is Stopped(Breakdown)           # only that reason
    e.state is Stopped | Maintenance        # either of the two
    [x for x in m.machines if x.state is Maintenance(Preventive)]
    d is 6 | 7                              # also with literal values

A case without parentheses counts whether or not it carries data. `is` only asks: it cannot take data with names (use `_` or `(..)`), and to use the data of a case you need a `match`. When the decision has more than two outcomes a `match` is also better, because the checker makes sure they are all there.

## Results and errors

A function that can fail returns `Result[T, E]`, where E is a type with the error cases. It is built with `ok(value)` or `error(Case)`.

- `match` with the patterns `ok(v)` and `error(Case)` handles each possibility.
- The `?` sign after an expression that gives a Result takes out the value if it is `ok`, and if it is an error it returns that error at once from the current function. It can only be used inside a function that also returns a Result with the same error type.
- A Result cannot be used as a number: it has to be handled with `match` or with `?`.

## Lists

- Literal: `[1, 2, 3]`, or `[]` for the empty one.
- Comprehension: `[s.kilos for s in shipments]` produces a new list.
- Comprehension with a filter: `[s.waybill for s in shipments if s.kilos > 100]`.
- What goes before `for` is a single expression: a block `if` does not fit there. Use the one-line `if` (`[if s.urgent then 1 else 0 for s in shipments]`) or put the decision in a function.
- Comprehension with position: `[o.folio ++ " on row " ++ text(k) for o, k in orders]`. The second name is the position of the element in the list, counting from 0, and it can be used in the filter. The position is that in the original list, even if the filter leaves elements out. It is mostly for drawing: `[Label(x, y + k * 18, t, 11, 400, GRAY) for t, k in lines]` puts each text on its row without a recursive function.
- Two lists in step: `[r - f for r, f in actuals, forecasts]` goes over the two lists together, the first element of one with the first of the other, and so on. It can have a filter: `[abs(r - f) / r for r, f in actuals, forecasts if r > 0]`. It goes as far as the shorter list. With a single list, the second name is the position; with two lists, it is the element of the second.
- Accumulating comprehension: `[f = initial, a * d + (1 - a) * f for d in demand]` carries a state from one element to the next. It starts with `f = initial`, and for each element it works out the next state from the previous one. It gives the list of all the states, the initial one included, so it has one element more than the list it goes over. The state can be a record, to carry several values at once: `[e = Level { l: d1, t: d2 - d1 }, Level { l: ..., t: ... } for d in rest]`. It replaces the recursive functions that carry a value from one month to the next. It takes no filter, no position and no `by`.
- Comprehension over a case: `[ev for Zone(x, y, w, h, ev) in figures]` takes only the elements of that case and names their data; the other cases are skipped without writing them. It can have a filter: `[h for Choose(h) in events if h.rule == 4]`. The data are taken with names or with `_` (`[ev for Zone(_, _, _, _, ev) in fs]`); to choose by a value, use the filter. It takes no position, no `by` and no other `for`. It replaces the functions that name every case only to keep one.
- Two comprehensions together give all the pairs, and the filter sees both names: `[a.folio for a in orders for b in orders if a.day == b.day and a.folio != b.folio]`.
- `length(xs)`: how many elements it has, as a number.
- `sum(xs)`: the sum of a list of numbers (0 if it is empty). With `Float` it adds from left to right, like JavaScript, and the rounding of each step stays: `sum([0.1, 0.2, 0.3])` is not exactly 0.6. Compare sums with `almost_equal`.
- `last(xs, n)`: the last n elements. With n of 0 or less it gives `[]`; with n greater than the length, the whole list. `first` does the same. With `Float`, an n with a fraction is truncated and NaN counts as 0, as in JavaScript; an odd edge: `last(xs, 0.5)` gives the whole list, because it is `slice(-0.5)`, which JavaScript reads as `slice(0)`.
- `smallest_of(xs, if_empty)` and `largest_of(xs, if_empty)`: the smallest and the largest number of a list. The second argument is what they give if the list is empty, because Xyn does not make up a value for you: `largest_of([d.load for d in plan], 0)`.
- `first(xs, n)`: the first n elements. Xyn has no indexes, because an index outside the list fails; element number k is taken with `last(first(xs, k), 1)`, which gives a list with that element, or an empty one if it does not exist, and is handled with `match`. To know the position of each element, use a comprehension with position (see «Lists»).
- `range(n)`: the list 0, 1, ..., n-1. An n with a fraction is truncated; NaN or a negative number give `[]`.
- `flatten(xss)`: joins a list of lists into one.
- `every(bs)` and `any(bs)`: they take a list of statements. `every` is true if none is false (also with the empty list), and `any` if at least one is true. This is how you say «for every order»: `every([o.quantity > 0 for o in m.orders])`.
- Lists are compared with `==`.

### List patterns

A `match` on a list separates the cases by length:

    match history
        [] -> "no changes"
        [x] -> "one change"
        [x, ...rest] -> "several; the latest is " ++ text(x)

`[]` is the empty list, `[x]` or `[x, y]` an exact length, and `[x, ...rest]` the first with everything else; `rest` may be empty, so `[x, ...rest]` also fits a list with a single element. The checker demands that every length is covered, or that you end with a name that takes the whole list (`other -> ...`). There are no indexes: this is the way to take out an element.

## Number functions

With `# numbers: float`, dividing by zero does not stop the program: it gives infinity, or NaN if the numerator is also 0, the same in the interpreter and in the browser. A NaN is not even equal to itself, so a comparison with it is always false; if a divisor may be 0, check it first with an `if`.

`sqrt(x)`, `abs(x)`, `min(a, b)`, `max(a, b)`, `clamp(x, lowest, highest)`, `ceil(x)` (rounds up to the integer), `floor(x)` (down), `round(x, decimals)`, which rounds halves up: `round(41.25, 1)` gives 41.3, the same in the interpreter and in the browser. `almost_equal(a, b)` says whether two numbers are equal except for the rounding error of floats (a difference of up to one billionth of their size): use it instead of `==` to compare calculations with `Float` (`almost_equal(q / l * l, q)`) rather than writing a tolerance by hand.

## What is evaluated first

From what is evaluated first to what is evaluated last:

1. Calls, fields and suffixes: `f(x)`, `s.kilos`, `r?`, `s with { ... }`, `x as measured`, `t as h`. A suffix takes only what is right before it: `a + b as measured` is `a + (b as measured)`; for a calculation, parentheses.
2. The minus of a single term: `-x`.
3. `*` and `/`.
4. `+` and `-`.
5. `++` (joining texts).
6. Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`, and `is` with all its cases: `not e is Undo | Restart` is `not (e is Undo | Restart)`.
7. `not`.
8. `and`.
9. `or`.

So `not a > b` is `not (a > b)`, and `x.urgent or pending(x) > 100 and x.open` is `x.urgent or ((pending(x) > 100) and x.open)`. Parentheses change the order and can always be used to make it clear. A `not` right after a comparison negates only what follows: `x.urgent == not z.urgent` is `x.urgent == (not z.urgent)`.

## Constants

    constant MINIMUM_CHARGE: Decimal = 350

A constant always carries its type, and its unit if it has one: `constant LIFETIME: Float days = 90`.

## Properties

A property is a statement that the checker tests with 300 combinations of random values (`xync check tool_en.xyn --casos 1000` tries more). If it finds a combination that breaks it, it simplifies it (shorter lists, smaller numbers, simpler cases) and reports the simplest counterexample it found, written as a Xyn value.

    property "a shipment with no weight is always an error"
        for all k: Decimal
            k > 0 or cost(Shipment { waybill: "G0", kilos: k, transport: Road }) == error(NoWeight)

The variables of `for all` can be of any type of the program, and the checker builds the values by itself:

- **Numbers:** zero, one, negative and large numbers, small integers, and each number that appears in the program with its neighbours, because that is where the boundaries usually are. In almost a third of the cases every number of the case comes from 0 to 10: with small numbers, two different calculations often coincide (a position equal to its reorder point), and this is how the boundaries between rules are tested.
- **`Text`:** mostly the texts of the initial state of the tool (folios, keys, names), then the other texts of the program, sometimes one of them with other capitals or extra spaces (`"MAT-1001"` as `"mat-1001"` or `" MAT-1001 "`), and sometimes a made-up one. The variants are for testing rules that compare texts written in different ways.
- **`Bool`**, **`List[T]`** (almost always short, sometimes a few dozen), **records** (each field at random) and **types with cases** (a random case, with random data).

In a module with a host there is also a special type, `Path`: a list of events that the checker builds by clicking, at each step, on one of the zones the tool draws at that moment, like someone exploring it without knowing how to use it. It prefers the clicks that lead to a new state, so a path moves forward: it signs, approves, ships, moves orders. It is the way to reach the deep states of the tool without building them by hand. A `Path` is used like a `List` of the host's event type:

    fn run(m: World, steps: List[Event]) -> World
        effects: none
    =
        match steps
            [] -> m
            [e, ...rest] -> run(update(m, e), rest)

    property "shipping never increases the stock"
        for all r: Path, folio: Text
            before = run(initial_world(), r)
            after = update(before, Edit(folio, Ship))
            sum([e.on_hand for e in after.stock]) <= sum([e.on_hand for e in before.stock])

If the property fails, the counterexample is the shortest list of clicks that still breaks it, and a person can repeat it in the tool. If a click breaks a contract of the tool while the checker is exploring, that also counts as a failure, and the counterexample is the shortest list of clicks that breaks it. A plain `List[Event]`, on the other hand, is built event by event without looking at the screen and almost never gets past the first steps.

- In one check, the checker builds the paths once and shares them among all the properties: case 1 of each property uses the same path, case 2 the next, and so on. It also remembers what each function without effects has already calculated, because with the same values it gives the same. That is why a check with dozens of properties over paths takes about a minute, and there is no need to split the file.
- In a module with `# numbers: float`, the checker can check the properties on the JavaScript that runs in the page, instead of the interpreter: it translates the module with its properties and runs them in the command-line browser. A check that takes a minute in the interpreter takes a few seconds this way. When a property fails, the checker repeats that case in the interpreter: if the interpreter fails too, it simplifies the counterexample as always; if not, it warns that the interpreter and the JavaScript do not agree, because that is a bug in the translator and not in the program.
- Properties build test data by hand: in them, the origin, numbers without a unit (XU04) and ones with a unit (XU05) are not checked. In the functions that only the properties use, the origin is not checked either; in a file without a page (`host`), where nobody but the properties uses the rules, a function with marks in its signature is checked.
- `when` takes any condition, function calls included. A `Path` is a list: another can be joined to it with `++` (`r ++ [Undo]`).
- With `Float`, a boundary is compared with tolerance: `x <= tol or almost_equal(x, tol)`. For an anchor, `==` works if the calculation is exact; if there is rounding, `almost_equal`, which also anchors, one by one inside `every([...])`.
- A property without variables is a fixed case: it is written without `for all` and checked only once. It is for a case built by hand, in which a detail matters:

      property "the 19 findings of the specification"
          hs = findings_of(base_materials(), base_suppliers())
          length(hs) == 19 and length([h for h in hs if h.severity == "High"]) == 6

  Do not give it a variable you do not use (`for all z: Bool`) just to be able to write it: the same thing would be checked 300 times.
- The body of a property is a block, like that of a function: it can name intermediate values with `name = expression`, and the last line is the statement, which must be `Bool`.
- A number can carry its range: `for all d: Float between 1 and 5`. The checker only builds values within the range, almost always the ends and the integers, and when it simplifies a counterexample it does not leave it. The limits can be numbers or constants.
- A record or a number built at random may make no sense for the tool (a negative quantity, a material that does not exist). If the rule only holds for values that make sense, use a range, or write the condition with `when` at the end of `for all`: the cases that do not meet it are discarded before anything in the body is calculated.

      property "the quantity covers what is short"
          for all m: Material when m.lot > 0
              q = quantity_to_order(m)
              q >= shortage(m)

  Use it whenever the body names intermediate values or calls a function with `requires`: with `k > 0 or ...` on the last line, the names above have already been calculated, and a broken contract counts as a failure. For a short condition without intermediate names, `or` still works (`k > 0 or ...`).
- What the tool shows in a number is also a rule: an indicator like «orders with a shortage» or «pallets to ship» decides what the person using it does. Write a property for each indicator, just as for the allocation or the stock.
- Compare against a calculation of your own, not against the function you are testing: if the property uses the same function, an error in it breaks both sides equally and the property keeps passing.

### A property does not test itself

A property compares what the tool does with a reference. If the reference uses a function that the tested code also uses inside, an error in that function comes out the same on both sides and the property passes with the error inside:

    property "the net is what is short of the safety stock"
        ... almost_equal(f.net, max(0, safety_of(p) - available)) ...

The plan uses `safety_of` to work out the net, and so does the reference. If `safety_of` gave zero where it should not, both sides would give the same. The compiler says so with a warning (XP01), unless that function has its **anchor**: another property that compares it with values written by hand.

    property "the safety stock used for planning is that of the data, written by hand"
        m = initial_world()
        [safety_of(p) for p in m.parts] == [10 pcs, 5 pcs, 10 pcs, 8 pcs, 4 pcs, 30 pcs, 200 pcs, 500 pcs, 0 pcs, 10 pcs]

- An anchor is an equality (`==` or `almost_equal`) that fixes the value of the function as it is, against something written by hand: numbers, texts, constants, cases and calculations with those. It can take a part of a written list (`first`, `last`) or use a table written in the tests (a `match` with fixed values). A threshold (`> 1`), a `length(...)`, a call to another function (`min(...)`, `plan_days()`) or an equality inside an `or` do not anchor.
- Write the anchor with the data and the calculation in plain sight, in the name of the property: «day 1 = 120/20 + ceil(40/6) = 13».
- Comparing a function with itself in plain sight, with other data (undo, restart, one more order), does not warn: there the function is what is being tested.
- In plain sight, a function that reads the model (`state(m, x)`, `shortage(m, o)`) is what is being observed. It is an ingredient of the reference if it gives the list that is gone over (`for d in horizon(m)`) or if it is hidden in a test function.
- Combining on one side a calculated value with its own ingredient (`f.projected - safety_of(p) >= 0`) also warns.
- Tables without parameters and `match` with fixed values are data, not ingredients; a list generated with `range` is a calculation. Conversions already have their mandatory anchor (XU06).
- The property of a conversion (XU06) is an equality between a conversion of a written number and another written number: `(1 mm as µm) == 1000 µm`. A conversion that only appears in the data of another property does not test the factor.
- The warning is given and does not block, not even in a tool: a property without an anchor is a weak test, not a wrong value. Finished tools carry no warnings at all.
- What the warning cannot see: an anchor that is honest but partial (that fixes a single case of the function) and a reference written separately that repeats the same mistake. That is what tests written separately are still for.

## Data from outside: where they come from and when they expire

Three ideas, and everything else follows from them:

1. **Each number says where it comes from:** `measured` (it was counted), `reported` (someone said so), `assumed` (it was estimated) or `expired` (it is no longer valid). What is calculated with it cannot become firmer.
2. **Some values expire:** the field says so, with the date they depend on, and to use them you have to open them with today's date.
3. **Only three things change that, and they are written in plain sight:** counting something from outside (effect `counts`), recalculating an estimate (effect `recalculates`) and going back a day (`as rewind`, effect `rewinds`). In a tool, the host says which events may do each one.

### Where a number comes from

The mark goes after the type (and the unit), on a field, on a parameter, on the result of a function or on the data of a case:

    type Material = { stock: Float pcs measured, transit: Float pcs reported, demand: Float pcs assumed valid 30 days since calculated, ... }
    fn quantity_with(m: Material, d: Float assumed) -> Float assumed
    | Short(Text, Float reported)

- A written number and a constant are `measured`. A field without a mark is measured, and so it only accepts measured values: if it stores a reported, assumed or expired one, mark it (`state: Text assumed`, `coverage: Float expired`).
- A calculation takes the least firm origin of everything it uses, including the conditions of an `if` and what goes through a function. A list carries that of its elements, and `sum`, `largest_of`, a comprehension or a pattern `[x]` keep it.
- The mark is a ceiling: `quantity: Float assumed` does not take an expired value, and `quantity_with(m, ...)` does not get an expired one. On a field and on the result of a function it also says what is being read: `fn forecast(k: Float) -> Float motors assumed` returns estimates even if they are numbers written in a table. A firmer value always fits where a less firm one goes. The mark belongs to the field of that record: `Arrival.quantity` and `WorkOrder.quantity` can have different marks.
- The result of a function without a mark has no ceiling: it carries the origin of what it calculates.
- A parameter without a mark has no ceiling, but it does not launder either: if the function stores what it gets in a measured field, whoever calls it with a less firm value gets the error there.
- The only thing that makes a value firmer is counting it, and that is written where it is counted: `on_hand: r.quantity as measured` (with parentheses if it is a calculation), where `r.quantity` is what the person entered on screen. To count is to measure something from outside: what is on the shelf, the pieces in a box that arrived, what a counter shows. An expired value or an estimate (assumed) is not counted: those are recalculated. A reported one is not either: a supplier saying 40 is not counting 40. Keep it apart and compare it with the count. *(Change in 9.61: `l.quantity as measured` used to compile with a reported quantity; now it is XO01.)* Each `as measured` is a statement that someone signs.
- What keeps the origin: a calculation, an `if`, a list and what comes out of it (`sum`, `largest_of`, `length`, a comprehension, a filter, an order with `by`, `any`, a pattern `[x]`). Also how many elements there are: `length([1 for k in range(l.quantity)])` is as reported as `l.quantity`, and a list of records made that way is not kept in a field without a mark. The number of an event without a mark is measured, so the screen cannot offer `More(l.quantity)` (XO01).
- What does not keep it: a text. If a number comes from comparing a text that someone wrote (`if l.order == "40" then 40 pcs`), the compiler does not see it.
- The origin follows the data, not the intention: a number written by hand is measured even if someone copied it from an expired value. The properties catch that.
- Mark the fields that come from outside and the results that someone decides with (a quantity to order, a state): a number that nobody marks or passes to a marked function is not checked.
- A record does not carry an origin of its own: its fields do. Choosing a record, or changing one of its fields, with a reported value does not make the record or the model reported; the value stays in the marked field that takes it.
- A state that is a type with cases does not carry a mark itself: you mark the numbers in the data of its cases (`| Complete(Float mm measured, Float mm reported)`), and that is what is checked. Texts and yes-or-no values are only marked when they keep something that comes from a less firm value, like the notice `says: Text expired`; figures are not marked.
- Properties, and the functions that only the tests use, can build records with any value (in a file without a page, only if their signature has no marks).

### Values that expire

    type Material = { key: Text, demand: Float assumed valid LIFETIME days since calculated, calculated: Float date, ... }

    match m.demand at TODAY
        Current(d) -> d * (m.lead_time + m.safety)
        Expired(d, age) -> 0

- A value expires when more days than its lifetime go by: with `valid 7 days since c`, on day `c + 7` it is still current and on `c + 8` it is not.
- `m.demand` is no longer read on its own. `Current(d)` gives the value; `Expired(d, age)` gives the value and how many days old it is (a duration), and in that branch `d` and `age` are expired. Missing a case is an error; if a branch does not use the data, `Current(_)`, `Expired(_, _)` or `Expired(..)`. A number written in that branch inherits nothing.
- Just to ask, `m.demand at TODAY is Expired` gives a `Bool`.
- To use the value even if it is expired, in plain sight: `m.demand though expired`. What comes out of there is expired. If a calculation should not use an expired value (an old forecast), open it with `match ... at` and use only the `Current` branch, and write a property that checks it with a fixed path that makes it expire.
- The date of a value that expires (`x.calibrated`) does not expire: it is read directly, for example for the days it has left (`LIFETIME - (m.today - x.calibrated)`).
- `though expired` goes on a field that expires (`x.offset though expired`). In the branch `Expired(e, age)` of a `match ... at`, `e` is already the value, marked expired: it is used without `though`.
- An initial value that expires can carry a sign or come converted: `offset: -0.008 mm`, `uncertainty: 2 µm as mm`. It counts as a written number.

#### Which value the expired comes from

A result or a parameter that accepts expired values says which field they may come from:

    fn load(m: Model, c: Cell, d: Float date) -> Float h expired by standard
    fn use_with(q: Float h expired by standard, caps: List[Float h reported]) -> Use
    fn t_load(...) -> Float h expired by standard or pieces

- The load uses the time study even if it is expired, in plain sight; if an expired forecast reached the load, it does not compile (XV04): «can only be expired by standard, and it gets an expired value of pieces».
- The fields that are named are those that have a lifetime or those the type marks `expired`. Several go with `or`.
- In a tool, plain `expired` on the result or a parameter of a function gives a warning (XV05) that blocks, and the message suggests the mark. If no expired value reaches it, it suggests its true mark.
- Not marking is not enough either: in a tool, a function that returns numbers and gets expired values has to say so (XV05). Removing all the marks along the chain does not open the door. Texts, figures and yes-or-no values are not marked.
- A parameter with plain `expired`, in a standalone program, counts as «of any field»: it does not fit in an `expired by` unless you say so.
- `expired by` only goes on functions: on a field or on the data of a case you write `expired`, and what is read from there says it comes from that field.
- The date it depends on is a `date` (the day it was counted or calculated), not a duration. The days of the lifetime are better in a constant: `valid LIFETIME days`.
- That date is never in the future. In a change (`with`) it is the clock of the model, `counted: m.today`, or the constant of `at` (`read_on: TODAY`); `m.today + 1` or a written day do not compile. In the initial data it can be a written day, but not after the day the clock starts.
- The date of `at` is a constant of the program (`TODAY`, and no local name or parameter can have the same name), or the clock of the model that comes in as a parameter (`at m.today`). The clock of a call (`initial_world().today`) is not valid, nor that of a record built in the same function, and all the openings use the clock of the same type. To ask about a day to come, add a number or a constant that is not negative: `at (m.today + 1)`. Subtracting does not compile: with a past day, an expired value would pass as current.

### Missing values

A value may be unknown: nobody entered the safety stock of a new part. A zero is no good for saying so, because a zero can also be a decision (keep no safety stock). The field is marked `or missing`, after the type, the unit and the origin:

    type Part = { key: Text, on_hand: Float pcs measured, safety: Float pcs or missing }

    Part { key: "WING-01", on_hand: 60 pcs, safety: Missing }

- Where it is not known, write `Missing`. It only fits as the value of a field marked `or missing`, when building a record or in a `with`: it does not go into a calculation, a list or a function.
- The field is not read on its own. It is opened with `match` and its two cases, and you have to say what to do in both:

      match p.safety
          Known(s) -> max(0 pcs, s - available)
          Missing -> 0 pcs

  `Known(s)` gives the value, with its unit and its origin; `Missing` gives nothing. If a branch does not use the value, `Known(_)`.
- When the value arrives, it is set like any other: `p with { safety: 12 pcs }`.
- Deciding what to do when it is missing is part of the program, in plain sight: plan with zero and say so on the screen, do not plan that part, ask for the value. Write a property that checks it.
- Just to ask, `p.safety is Missing` (or `is Known`) gives a `Bool`.
- Copying the field as it is to another field that may be missing keeps it: `Part { ..., safety: p.safety }`. Apart from that, the value does not leave the field without being opened: to carry the decision to other functions, turn it into a type of your own with cases, like `| Usable(Float) | NoHours`, and let each place decide with its `match`.
- A `match` with `Known` and `Missing` on a field without the mark `or missing` does not compile: `Missing` would never be used.
- `Missing` fits in any `with` on the field: write a property that says which events can change the value («no event makes up, erases or changes the safety stock, except Undo and Restart»), and another that checks the screen, not the function that builds the text.
- For now a field cannot both expire and be missing.
- Nor is it compared with `==`: `a.per_box == b.per_box` does not compile (XD01), because two missing values are neither equal nor different. To compare which parts have the value, compare `a.per_box is Missing`; to compare the values, open them with `match`. A list of records is compared with `==`, and two `Missing` in the same place count as equal.
- In the properties, a field `or missing` sometimes comes out as `Missing`, so the case gets tested by itself.

To say that an event did not change a field that may be missing, compare the whole records, where two `Missing` in the same place are equal (`d.instruments == m.instruments`), or the field of each with a record that only changes what should change: `x == z with { offset: x.offset though expired, calibrated: x.calibrated }`. To know whether the value arrived, compare the marks: `(x.unc is Missing) == (z.unc is Missing)`.

### The clock

In a tool, the day is in the model and moves forward with a click. That field is declared `clock`, with its unit before: `today: Float date clock`.

- A clock only moves forward: `m with { today: m.today + 1 }` (a number, a constant that is not negative, or an intermediate name with that sum). A new record starts it with a constant or a number that are not negative.
- Saving the day in a snapshot is copying one clock to another: `Snapshot { today: m.today, ... }`, with the field of the snapshot also `clock`.
- The only thing that moves a clock back is returning to a snapshot, in plain sight: `m with { today: f.today as rewind, ... }`. Only on the clock of a snapshot of another type, which is always filled by copying another clock: a snapshot built with `today: 1` is no good.

The clock moves forward with a written number or a constant that is not negative: `m.today + 1`, `m.today + ONE_WEEK`. A parameter is no good, even if the function asks `requires d >= 0`: the checker cannot know which value arrives. To move forward a day or a week, write one event for each jump.

### Counting and going back a day

Setting a new value with a new date is saying that it was just counted, and going back a day changes what is current. The rest of the program cannot check either of the two, so they are effects:

    fn store_count(m: World) -> World
        effects: counts

    host
        ...
        counts: StoreCount
        recalculates: Recalculate
        rewinds: Undo, Restart

- Building again a value that expires with its written day (calling from an event the function that builds the initial data) is going back a day: it renews the value without counting it. It needs the permission `rewinds`, like Restart.
- A function declares several effects separated by commas: `effects: counts, recalculates`. The start function declares no effects even if it builds the model with a written day: what goes back a day is calling it (or building the model like that) from a branch of `update`, and that needs the permission `rewinds`. Moving the clock forward is not an effect.
- **New date** means that the date of a value that expires changes: in a `with`, that it is not left as it was; in a new record, that it is the clock of the model. A written day in the initial data is not a new date, but it has to be written in the same record (`counted: -3`): a day taken from another list or from a variable is not recognized as written.
- A function reaches `counts` if it writes `as measured` or gives a new date to a value that expires (`m with { spindle: 0 as measured, read_on: TODAY }`, `Component { ..., counted: m.today }`), and so does the one that calls it. If the value is an estimate (its field is `assumed`) and `as measured` is not written, it is recalculating it: it reaches `recalculates`. So the event that stores a warehouse count cannot, along the way, renew the forecasts. A function reaches `rewinds` if it writes `as rewind`, if it calls the start function or if it builds the model with a written day (`World { today: FIRST_DAY, ... }`).
- A new date needs a new value: a count (`... as measured`), a recalculated estimate if the field is `assumed` (`m with { forecast: table(k), calculated: m.today }`), or a number written in a new record that does not copy fields from another of the same type (a new part with `on_hand: 0`). Changing the date without changing the value (`m with { calculated: TODAY }`), or renewing it with the old value or with something that comes from it, does not compile, even if the value first goes through a parameter or another record: it extends its life without counting it again.
- Changing the quantity without changing the date (deducting what was shipped) is not counting.
- The permission is per event: the compiler checks each branch of the `match` of `update`, even if the call is hidden in another function. A branch that catches several events needs the permission of all of them. Inside an allowed branch, any function with `counts` can be used.
- Inside the tool nobody calls `update`: a function that calls it with another event would bypass the permissions. Properties and test functions can, and they do not declare `counts` or `rewinds`.

## Tests written separately

The properties of a tool are usually written by whoever writes the tool, and they can share its mistakes: if the tool and the property use the same wrong idea, the property passes. That is why a tool can take tests that someone else writes, without seeing its code.

The tool declares in its header, if it wants to take such tests, which functions they can use (the line is optional; it is only read when tests are attached):

    # tests: base_materials, base_suppliers, normalize, findings_of, index_of

The tests go in a separate file, with only properties and the helper functions and types they need. They are checked attached to the tool, without the properties of the tool: `python3 scripts/verificar_pruebas.py tool_en.xyn tests_en.xyn`. The checker rejects the use of anything the tool did not declare: another function, a constant or a type that does not appear in the declared signatures («`rule4` is not in the test interface of the tool»). The types that appear in those signatures, and those of their fields, can be used. `python3 scripts/interfaz_pruebas.py tool_en.xyn` writes the interface for whoever is going to write the tests: the declared signatures and those types, without the rest of the code.

- The declared functions are a promise: changing their name, their parameters or what they mean breaks other people's tests.
- Declare the functions that say what the specification asks for (the rules, the calculations), not the drawing ones.
- The names of the tests' own helpers must not clash with those of the tool. Tools usually use `o_` for their own test functions, so in the separate tests use another prefix, like `t_`.
- The tests know the units the tool declares: `5 boxes` or `Float pcs/h` are written just as in it.
- The constants of the tool are not in the interface: write the numbers by hand, since that is what separate tests are for.
- A helper function of the tests is checked like any code, even if no property uses it.
- If an error is in the tests, the checker says «line N of the tests»; if it says «of the tool», the problem is in what was attached before.

## Reserved words

These words cannot be names of variables or parameters: `type fn effects requires ensures match else property for all true false none ok error constant with in host`. They can be names of the fields of a record.

Four keywords are contextual: `and`, `or`, `if` and `not`. They work as keywords where the language expects them, and as names anywhere else; to read clearly, do not use them as names.

Reserved words are lowercase: `Type` is another name. Some words are reserved only where they are used (`is`, `at`, `by`, `valid`, `since`, `days`, `unit`) and can be names elsewhere; to read clearly, avoid them as names. The names of the language (`Text`, `Float`, `List`, `Rect`, `Known`, `sum`, `first`, `date`...) are its own too: do not give them to your functions or types. A comprehension does not have to use its name: `[NextDay for k in range(n)]`.

## Xyn in other languages

The words of the language change; the program is the same tree, with the same meaning. The language comes from the name of the file: `mrp_en.xyn` is in English, `mrp_de.xyn` in German, and with no suffix, in Spanish.

- `xync words` gives the full list of words in the three languages, and `xync translate mrp_en.xyn --to es` writes the program in another one. Names, texts and comments stay as they are.
- A program uses the words of a single language. A Spanish word of Xyn in an English program (`todo`, `con`, `suma`, `modelo`, `inicio`...) is an error that says what to write; if it was a name of yours, choose another. `y`, `o`, `si` and `no` are the exception: they are ordinary names in English, and `y` can be a coordinate.
- A name of yours cannot be a word of the language you translate to: the translator says which ones they are and on which line, so that you can choose others.

## Expressions over several lines

While a parenthesis, a bracket or a brace is open, the expression continues on the next line, and the indentation of those lines does not count. It is for long lists, records with many fields, long comprehensions and calls with many arguments:

    fn machines() -> List[Machine]
    =
        [
            Machine { key: "A-OP10", cycle: 72, limit: 300 },
            Machine { key: "A-OP20", cycle: 80, limit: 250 }
        ]

    total = sum([o.quantity
                 for o in orders
                 if o.day == d and o.mode == Air])

A line that ends in an operator (`++`, `+`, `-`, `*`, `/`, `==`, `!=`, `<`, `>`, `<=`, `>=`) also continues on the one below, without parentheses:

    caption = m.key ++ " · cycle " ++
              text(m.cycle) ++ " s"

The operator goes at the end of the line that continues, not at the start of the next: a line that starts with `-` is another statement. `and` and `or` at the end also continue when they act as operators:

    ready = position(m) <= reorder(m) and
            m.demand > 0

A comma at the end also continues, so a long list of variables of `for all` can be split:

    for all m: Material,
            k: Float between 1 and 30 when m.lot > 0

A split list, call or record can have a comma after the last element, so each element takes an identical line and adding one at the end does not touch the line above:

    [
        Machine { key: "A-OP10", cycle: 72, limit: 300 },
        Machine { key: "A-OP20", cycle: 80, limit: 250 },
    ]

Outside parentheses, brackets and braces, and without an operator at the end, a new line still ends the statement. If you forget the operator at the end, the line below is left as a loose value, and the checker rejects it: «this line calculates a value that nobody uses». Inside, the `else` of a one-line `if` also takes what follows on the lines below up to the next comma or closing sign: put the decision in parentheses if another operation is going to follow. Align the continuation lines so that they read as a single expression.

## What there is not

There are no loops (`while`, or a `for` that repeats statements), no variables that change, no list indexes (`xs[0]`) and no `null`. List comprehensions and list functions replace loops. There are no classes or methods, no functions as values and no lambdas: a function is only called by its name.

With `Float`, `text(x)` writes the number like JavaScript: the shortest digits that tell it apart, and with an exponent if it is smaller than 0.000001 (`1e-7`) or from 1e21 on. There is no format with fixed decimals: `text(0.020)` gives «0.02», and `round(x, 3)` removes decimals, it does not add them. If the screen needs them, write them yourself; for three decimals and a number that is not negative:

    fn three_decimals(x: Float) -> Text
        effects: none
    =
        n = round(x * 1000, 0)
        rest = n - floor(n / 1000) * 1000
        zeros = if rest < 10 then "00" else if rest < 100 then "0" else ""
        text(floor(n / 1000)) ++ "." ++ zeros ++ text(rest)

 A date is shown as its number, with `text(d)`; if you want to count from 1, `text(d - FIRST_DAY + 1)`.

## Style

Prefer a whole name to a single letter when the variable appears more than once or far from where it is named: `order`, `yard`, `site`, `node`. A single letter reads well in a short comprehension.

    # it can be understood, but it takes effort
    [y.name for y in yards if y.slots > 0 and free(y) == 0]
    # it reads straight through
    [yard.name for yard in yards if yard.slots > 0 and free(yard) == 0]

## Checker messages

When something does not compile, the checker says what to do. For example: «`type` is a reserved word and cannot be a name; use another name», «Xyn has no list indexes (xs[i]); use last(xs, n), length, sum or a comprehension» and «range takes 1 argument: range(n) gives 0, 1, ..., n-1».

Each message carries a code (`XU01`, `XV02`...) and the line with a mark under what it points at; `xync explain XU01` says what it means. They come out in the order of the program, and on one line the cause first.

Some are **warnings**: a number written without its unit (`XU04`), a conversion without its property (`XU06`), an expired value that does not say which value it comes from (`XV05`) and a property that tests itself (`XP01`). They do not change any value. In a standalone program, the checker says them and the program compiles; in a tool (a module with a host) they block just like an error, because someone is going to decide with what it shows, except `XP01`, which is said and does not block. A finished tool carries no warnings at all.

## Units of measure

A number can say what it is measured in. Units are declared once, before using them, and are written right after the type, before the origin:

    unit pcs, days, pallets

A conversion is declared on the large unit, with how many of the small one fit: `unit mm = 1000 µm`, like `unit h = 60 min`. `as` converts in both directions: `4 µm as mm` and `1 mm as µm`.

Unit names can have letters like `µ`: `unit mm, µm`. A field has a single unit: if some instruments measure in mm and others in µm, store everything in one unit, convert when entering (`4 µm as mm`) and when showing, or use one field for each.

    constant COUNT_LIFETIME: Float days = 7
    constant PCS_PER_PALLET: Float pcs/pallets = 50

    type Stock = { on_hand: Float pcs measured valid COUNT_LIFETIME days since counted, counted: Float date }

    fn pallets_of(o: Order) -> Float pallets

- Adding, subtracting and comparing need the same unit: `o.quantity - e.counted` (pieces minus days) does not compile. `min`, `max`, `clamp`, the branches of an `if` or a `match` and the elements of a list too.
- Multiplying and dividing combine the units: `o.quantity / PCS_PER_PALLET` gives pallets, and pieces over pieces have no unit. A compound unit is written `pcs/pallets` or `pcs*days`.
- A written number (`0`, `7`) adapts to the unit it is added to or compared with, and has no unit when multiplying. If you write it with its unit, it is checked like any other: `7 days`, `20 pallets`, `50 pcs/pallets`. Do it with the numbers that mean something in the business (`q - 20 pcs`), above all when calling a function.
- A number written where a quantity with a unit goes carries its unit: when building a record (`Part { on_hand: 25 pcs, lead_time: 5 days, ... }`), when calling a function (`order("SO-1", "VL-220", 120 pcs, ...)`), in the data of a case (`AddRecount(-10 pcs)`) and in what a function that promises a unit returns, even if it is a table (`0 -> 2 motors`). `lead_time: 1` gives the warning XU04 (in a tool, it does not compile): this way it is plain whether it is days or weeks. A calculation made only of written numbers (`0 + 1`, `20 - 10`, `-(-10)`) is a written number and needs it too. Zero, dates (`counted: -3`, `today: 1`), constants (their type already says the unit), properties and test-only code do not need it.
- Multiplying or dividing by a one with a unit (`* 1 pcs/motors`, `/ 1 pcs`, `* (2 pcs/motors - 1 pcs/motors)`, or a constant that is worth 1 with a compound unit) does not compile (XU05), nor does passing it to a function whose parameter has no unit: it does not change the number, it only hides that a value or a conversion was missing. A constant with a single unit that is worth 1, like `ONE_DAY: Float days = 1`, is fine for counting days or taking them away: `k * ONE_DAY`, `d / ONE_DAY`.
- A conversion is declared once, with its factor, after the unit it converts to:

      unit s, rims
      unit min = 60 s
      unit h = 60 min

  And it is used with `as`: `ONE_HOUR as s` gives 3600 s, `m.hour as min` gives minutes. Conversions are chained (from hours to seconds it goes through minutes). If several units convert to the same one, the compiler takes that of the number; if the number has no known unit, write the source one: `x as days since weeks` gives days. If the number already carries a unit, do not write `since`. Use conversions instead of constants like `SECONDS_PER_HOUR = 3600`.
- Each unit is declared only once and with a single conversion: `unit h = 3000 s` after `unit h = 60 min` does not compile, nor does a circle of conversions. The factor is greater than zero. A date is not converted (`unit date = ...` or `today as h` do not compile); what is converted is the days between two dates.
- The compiler does not know whether a factor is the right one: `unit min = 100 s` compiles. That is why, in a program with properties, each conversion has a fixed property that compares it with the fact written by hand, without using the same conversion for its reference; without it the warning XU06 comes out, which in a tool does not let it compile:

      property "an hour is 3600 seconds and a minute 60, written by hand"
          (1 h as s) == 3600 s and (1 min as s) == 60 s

- What depends on the material is not a conversion: how many pieces fit on a pallet or go in a motor is a value of each material (`per_pallet: Float pcs/pallets`). If a field already relates two units, `unit pallets = 50 pcs` does not compile (XU05), not even through an intermediate unit (`unit kit = 1 pcs`, `unit motors = 1 kit`).
- What it does not reach: a zero without a unit (`safety: 0`, `per_piece: 0`) is accepted, and may be a missing value. Where a zero is never valid, write a property about the data.
- A field, a parameter, the result of a function, the data of a case or a constant with a unit check it when storing, calling and returning: `shortage(o, e.counted)` does not compile if `shortage` expects pieces.
- A number without a declared unit is not checked, so units can be added little by little. Put first those of the data fields and the constants; the rest is worked out. A function without any declared unit is checked with the units it gets in each call: passing two dates through `add(a, b)` does not let them be added.
- In a function that declares some unit (on a parameter or on the result), a numeric parameter without a unit is a plain number: `fn forecast(k: Float) -> Float motors` does not take a date. If the parameter is a date or a quantity, mark it: `k: Float date`.
- `abs`, `ceil`, `floor`, `round`, `sum`, `smallest_of` and `largest_of` keep the unit; `text` and `length` have none.
- A list is measured in what its elements are: `List[Float pcs]`, and it carries its origin the same way: `List[Float pcs measured]` (or `List[Float pcs] measured`). With a clock, the unit goes first: `today: Float date clock`.
- The body of a property is checked too: a unit error in a test weakens it without warning. The variables of `for all` do not carry a unit in the type; they take it from the limits: `h: Float between 0 h and 10 h` is measured in hours, and `between 0 min and 500 min` in minutes.
- The written cases of a `match` are compared with what is matched: on a date, `1 days -> ...` does not compile.
- If you declare the unit `days`, `valid N days since field` asks for N to be measured in days and for the field to be `Float date`: the lifetime is counted from the day the value was counted or calculated, not from a duration like a lead time. With another time unit, like hours, see «Time in another unit».
- «No unit» means two things. A result with no dimension, like pieces over pieces, is checked: it does not fit where pieces go. A number without a declared unit (`length`, a position on the screen, a priority) is not checked and fits anywhere.
- In a program with units, a numeric constant without a unit has no unit: widths, positions and margins of the screen are plain numbers. To turn days into a distance, count the days with a constant of one day: `(o.day - FIRST_DAY) / ONE_DAY * COL_STEP`.
- A figure is drawn on the screen: its positions and sizes have no unit. `Box(x, y, WIDTH * load / CAPACITY, ...)` compiles if `load` and `CAPACITY` are measured alike; with pieces over pallets it does not compile.
- A unit written in a text right after a number has to be its own: `text(o.quantity) ++ " pcs"` does not compile if the quantity is measured in `boxes`. The long names of the usual units are recognized too: «hour» or «hours» for `h`, «minutes» for `min`, «seconds» for `s`, «pieces» for `pcs`, «kilograms» for `kg`. A plain number, like `text(p.lead_time / ONE_DAY) ++ " days"`, can carry any word.
- Joining two lists with `++` asks for their elements to be measured alike.
- In `Expired(d, age)`, `age` is a duration: it is compared with the lifetime, not with a date.
- What it does not reach yet: a number in a text without a unit written next to it (`text(load) ++ " of "`) is not checked.

### Dates and durations

If you declare `days`, `date` exists too: a day on the calendar. `days` is how long something lasts; `date` is when it happens. Today, the day of an order and the day something was counted are `Float date`; the lifetime and how far an order is moved are `Float days`.

    constant FIRST_DAY: Float date = 1
    constant COUNT_LIFETIME: Float days = 7
    type Stock = { on_hand: Float pcs measured valid COUNT_LIFETIME days since counted, counted: Float date }
    type World = { today: Float date clock, ... }

- A date plus or minus days is a date (`m.today + 1`, `o.day + delta`). A date minus another is days (`m.today - e.counted`).
- Two dates are not added, a date is not multiplied or divided, and a date is not subtracted from days. To use a date as a position or as a week number, subtract the starting date: `(o.day - FIRST_DAY) * COL_STEP`.
- Dates are compared with dates and days with days: `m.today - e.counted > COUNT_LIFETIME` compiles; `m.today > COUNT_LIFETIME` does not.
- In `valid N days since counted`, `counted` is marked `Float date`.

## Programs with an interface

A module with an interface declares its boundary with the host: a model, an event type and three pure functions.

    host
        model: World
        event: Event
        start: initial_world
        update: update
        draw: draw
        counts: StoreCount           # optional: the events that can say something was counted
        recalculates: Recalculate    # optional: those that can recalculate an estimate
        rewinds: Undo                # optional: those that can go back a day

`update` declares together the effects of all its events: if one event counts and another goes back a day, `effects: counts, rewinds` (and `recalculates` if one recalculates). The host says which event can reach each one.

`draw` returns a `List[Figure]`. The figures are `Rect(x, y, width, height, color)`, `Circle(x, y, radius, color)`, `Line(x1, y1, x2, y2, thickness, color)`, `Sign(x, y, text, size, color)` (centred text), `Label(x, y, text, size, weight, color)` (left-aligned text), `Box(x, y, width, height, radius, color)` and `Zone(x, y, width, height, event)`. Colors are texts with their code, like `"#2f5d8a"`; better in constants. A `Zone` cannot be seen: it carries a value of the module's event type, and when the user clicks on it the host calls `update` with that value. So everything the user can do is a case of `Event`, and the `match` of `update` must cover them all.

The size of the screen is given by two constants of the module, `WIDTH` and `HEIGHT`. It does not scroll: what is drawn outside is not seen. Figures are painted in order, the last one on top, and where two zones overlap the click goes to the one on top. The `y` of a `Sign` or a `Label` is the line the letters stand on, and the language does not measure how wide a text is: leave room.

To check what is on the screen without going over the seven figures: `texts_in(figures)` gives the texts of the signs and labels, in order, and `zones_in(figures)` gives the events of the zones where one can click. For example, a property can state that `length([z for z in zones_in(draw(m)) if z == Select(o.folio)]) >= 1`.

### A whole small tool

Three scales that are checked every week. It has a value that expires, one that may be missing, an event that measures one record of a list and dates it today, and its properties. It compiles as it is.

    # register: production
    # numbers: float

    # A small complete tool: three scales, their last check and today's date. Made-up data.

    unit g, days

    constant WIDTH: Float = 640
    constant HEIGHT: Float = 260
    constant FIRST_DAY: Float date = 1
    constant LIFETIME: Float days = 7
    constant ONE_DAY: Float days = 1
    constant INK: Text = "#22313f"
    constant GREEN: Text = "#3f7d4e"
    constant RED: Text = "#b23a30"
    constant GRAY: Text = "#7a8590"
    constant BLUE: Text = "#2f5d8a"

    # deviation: what the scale showed for a 100 g weight, minus 100 g
    type Scale = {
        key: Text,
        limit: Float g,
        deviation: Float g measured valid LIFETIME days since checked,
        checked: Float date,
        weight: Float g reported or missing
    }

    type World = { today: Float date clock, scales: List[Scale], selected: Text }

    type Event =
        | Select(Text)
        | Check
        | WeightArrived
        | NextDay
        | Restart

    type State =
        | Good
        | Off
        | Lapsed

    host
        model: World
        event: Event
        start: initial_world
        update: update
        draw: draw
        counts: Check
        rewinds: Restart

    fn initial_world() -> World
        effects: none
    =
        World {
            today: FIRST_DAY,
            scales: [
                Scale { key: "S-1", limit: 0.5 g, deviation: 0.2 g, checked: 0, weight: 100 g },
                Scale { key: "S-2", limit: 0.5 g, deviation: -0.8 g, checked: -2, weight: 100 g },
                Scale { key: "S-3", limit: 0.3 g, deviation: 0.1 g, checked: -9, weight: Missing },
            ],
            selected: "S-1"
        }

    # What the weight shows today when someone puts it on the scale: a made-up table.
    fn reading(key: Text) -> Float g measured
        effects: none
    =
        match key
            "S-1" -> 0.3 g
            "S-2" -> 0.1 g
            "S-3" -> -0.2 g
            _ -> 0 g

    fn state(m: World, s: Scale) -> State
        effects: none
    =
        match s.deviation at m.today
            Current(d) -> if abs(d) <= s.limit then Good else Off
            Expired(_, _) -> Lapsed

    # The most common event: measure one record of a list and date it today. The others stay as they were.
    fn check_one(m: World, s: Scale) -> Scale
        effects: counts
    =
        if s.key == m.selected then s with { deviation: reading(s.key) as measured, checked: m.today } else s

    fn weigh_one(m: World, s: Scale) -> Scale
        effects: none
    =
        if s.key == m.selected then s with { weight: 100 g } else s

    fn update(m: World, e: Event) -> World
        effects: counts, rewinds
    =
        match e
            Select(k) -> m with { selected: k }
            Check -> m with { scales: [check_one(m, s) for s in m.scales] }
            WeightArrived -> m with { scales: [weigh_one(m, s) for s in m.scales] }
            NextDay -> m with { today: m.today + 1 }
            Restart -> initial_world()

    fn state_text(e: State) -> Text
        effects: none
    =
        match e
            Good -> "good"
            Off -> "off"
            Lapsed -> "check again"

    fn state_color(e: State) -> Text
        effects: none
    =
        match e
            Good -> GREEN
            Off -> RED
            Lapsed -> GRAY

    fn weight_text(s: Scale) -> Text
        effects: none
    =
        match s.weight
            Known(w) -> "weight " ++ text(w) ++ " g"
            Missing -> "weight not known"

    fn row(m: World, s: Scale, y: Float) -> List[Figure]
        effects: none
    =
        e = state(m, s)
        [
            Box(20, y, 600, 40, 8, if s.key == m.selected then BLUE else GRAY),
            Box(22, y + 2, 596, 36, 7, "#ffffff"),
            Label(36, y + 25, s.key ++ " · " ++ weight_text(s), 14, 600, INK),
            Label(420, y + 25, state_text(e), 14, 600, state_color(e)),
            Zone(20, y, 600, 40, Select(s.key)),
        ]

    fn button(x: Float, caption: Text, e: Event) -> List[Figure]
        effects: none
    =
        [Box(x, 205, 140, 36, 8, BLUE), Sign(x + 70, 228, caption, 14, "#ffffff"), Zone(x, 205, 140, 36, e)]

    fn draw(m: World) -> List[Figure]
        effects: none
    =
        [Rect(0, 0, WIDTH, HEIGHT, "#f4f1ea"), Label(20, 32, "Day " ++ text(m.today), 18, 700, INK)] ++
        flatten([row(m, s, 50 + k * 48) for s, k in m.scales]) ++
        button(20, "Check", Check) ++ button(170, "Weight arrived", WeightArrived) ++
        button(320, "Next day", NextDay) ++ button(470, "Restart", Restart)

    # ---------- properties ----------

    fn o_run(m: World, steps: List[Event]) -> World
        effects: none
    =
        match steps
            [] -> m
            [e, ...rest] -> o_run(update(m, e), rest)

    property "at the start, by hand: 0.2 <= 0.5 good, 0.8 > 0.5 off, 10 days old lapsed"
        m = initial_world()
        [state(m, s) for s in m.scales] == [Good, Off, Lapsed]

    property "only Check and Restart change a deviation or its date"
        for all p: Path, e: Event when not e is Check | Restart
            m = o_run(initial_world(), p)
            after = update(m, e)
            [s.checked for s in after.scales] == [s.checked for s in m.scales] and
            [s.deviation though expired for s in after.scales] == [s.deviation though expired for s in m.scales]

    property "eight days after a check with no other, the scale has to be checked again"
        m = o_run(initial_world(), [Check] ++ [NextDay for k in range(8)])
        state(m, Scale { key: "S-1", limit: 0.5 g, deviation: 0.3 g, checked: 1, weight: Missing }) == Lapsed

    property "the clock only goes back with Restart"
        for all p: Path, e: Event when e != Restart
            m = o_run(initial_world(), p)
            update(m, e).today >= m.today

    property "every event can be clicked"
        zs = zones_in(draw(initial_world()))
        every([contains_event(zs, e) for e in [Select("S-1"), Select("S-2"), Select("S-3"), Check, WeightArrived, NextDay, Restart]])

    fn contains_event(zs: List[Event], e: Event) -> Bool
        effects: none
    =
        any([z == e for z in zs])

## Appendix: forms on trial

These forms work and the compiler checks them, but they do not yet meet the five conditions of the stable form. Each one says what it needs to get in.

### Time in another unit

A shift is measured in hours, not in days. If the lifetime is written with another declared unit, that unit measures the time of the program and `date` is a moment in it: the hour of the shift, the hour something was counted.

    unit h, boxes
    constant COUNT_LIFETIME: Float h = 2
    type Slot = { full: Float boxes measured valid COUNT_LIFETIME h since counted, counted: Float date, ... }
    type World = { hour: Float date clock, ... }

- The rules are those of days: the hour minus the hour of the count is hours (`m.hour - s.counted`), an hour plus some hours is an hour (`m.hour + ONE_HOUR`), and two hours of the clock are not added.
- This way the whole calculation is checked: `c * (m.hour - s.counted) / k` gives boxes if `c` is pieces per hour and `k` pieces per box. A clock without a unit switches off that check: do not do it.
- A program measures time in a single unit: a lifetime in `h` and another in `days` do not compile. If you declare `days`, time is measured in days.
- The unit is declared before using it in the lifetime (`unit h`).

- **What it needs to get in:** it is used in a single tool (the kanban). It has its section, its codes (XF01, XV01, XU01), its traps and its adversarial round. It gets in when a second tool measures its time in a unit other than days.

### Units counted one by one

There are things that have no half: pieces, motors, full pallets. It is said when the unit is declared:

    unit pcs whole, motors whole, days

From then on, a field, a constant, a parameter, a result or the data of a case measured exactly in `pcs` only takes a number that cannot have decimals; if it could, it does not compile (XU07). It is not enough that it has none today.

- **It is whole:** a number written without decimals, another value in a whole unit, `length(xs)`, `ceil(x)`, `floor(x)`, `round(x, 0)`, and sums, differences and products of whole numbers, with `abs`, `min`, `max`, `clamp`, `sum`, `largest_of` and `smallest_of`.
- **It is not:** a division, a number with decimals, a value in another unit or without one (`o.quantity * u.per_piece`, even if `per_piece` is 2 today) and a conversion that may split the unit. `as measured` does not fix it: counting does not round.
- **Round in plain sight, and decide which way:** `ceil` if it has to be enough (what must be bought), `floor` if it is how many fit or get finished. The compiler does not know which one it is; write a property with a case by hand.
- **Before `ceil`, remove the dust of the calculation:** with `Float`, `10 * 1.1` gives 11.000000000000002 and `ceil` takes it up to 12. Write `ceil(round(x, 6))`.
- A compound unit (`pcs/h`, `pcs/boxes`) is not whole: 2.5 pieces per hour is fine. Nor is what is a calculation and not a count: a forecast or an average. If one field of your tool holds both, the unit is not whole.
- From a file, a cell with decimals in a column of a whole unit is rejected and says why. `24.0` is 24. It is looked at after converting: half a dozen is 6 pieces.
- The random cases of the properties come out whole too. Code that only the properties use is not checked.
- `whole` goes on single units, not on a conversion (`unit dozens = 12 pcs`).
- A field without a unit does not remember that what you stored was already whole. If it is the same thing that is counted, give it its unit.
- A whole column helps to read the file: if with `decimal=.` one cell says `1.250`, those that say `1.000` are rejected too, because they were thousands.
- **What it does not reach:** infinity and NaN go through `ceil`. If you divide, check first that the divisor is not 0.
- **What it lacks to get in:** a round against it with no harm done. Two tools use it (production release and MRP). In the 9.62 round, 16 of 128 programs got a fraction in, for three reasons; they no longer compile (essay 74).

### Sorted comprehension

`[o for o in orders if o.day == d by o.priority, o.folio]` gives the orders of that day, from the lowest priority number to the highest and, with the same priority, by folio. The keys of `by` are numbers or texts and go from smallest to largest; for a number from largest to smallest, use `-key`. With equal keys, the order of the list stays. First it filters and then it sorts. If the comprehension has a position, it is that in the original list; to know the row of each element once sorted, store the sorted list in a name and go over it with position. `by` is not used with two comprehensions.

- **What it needs to get in:** it is used in a single tool (master data) and has not had an adversarial round. If no other tool needs it, it will be removed.

### Searches

A property asks for something to always hold; a search asks for values with which something holds. It is written like a property, with `search` and `with` instead of `property` and `for all`:

    search "α of simple smoothing with MAPE below 5 % for FX-10"
        with a: Float between 1 and 9
            d = series("FX-10")
            measures(d, forecasts(d, Simple, 3, a, 1)).mape < 5

`python3 scripts/buscar.py program_en.xyn` says how many combinations hold and the first one. If all the variables have a range with integer limits and the combinations fit in 20,000, it tries them all, from smallest to largest, with integers; if not, it tries 2,000 random values, which almost never find a long list with a precise shape.

- **What it needs to get in:** almost everything. It has no code of its own, no traps, no adversarial round, and no tool uses it: it is a form for exploring parameters, not for writing tools.

### Data that arrives in a file

A tool with no inputs only knows the data written in its code. An `input` says how a pasted table or a CSV file is read: one line per field of the record, with the name of its column. It goes outside the functions, after the types and the `host`.

    type Part = { key: Text, owner: Text, price: Float pesos/pcs reported or missing, delivery: Float days reported }
    type Rejection = { row: Float, column: Text, value: Text, reason: Text }
    type Event =
        | LoadParts(List[Part], List[Rejection])
        | ...

    input read_parts: LoadParts
        key: "Material", "Key" unique
        owner: "Owner" is "Purchasing" | "Quality" or ""
        price: "Price" in pesos/pcs between 0 and 100000 pesos/pcs
        delivery: "Delivery" in weeks between 0 and 104 weeks

- It declares a pure function, `read_parts(lines: List[Text]) -> Event`. The page calls it with what the person pastes and hands the event to `update`. In the properties you call it, with the lines written by hand: `update(initial_world(), read_parts(["Material;Owner;Price;Delivery", "A-1;Purchasing;12.5;2"]))`.
- The event carries two lists: the records that were read and the rejections. You declare the record of the rejections, with four fields in this order: a `Float` (the row of the file) and three `Text` (the column, what it said and the reason).
- Each field comes from one column, and none is left unsaid (XN01). Several names separated by commas are ways to call the same column. Order, capitals and extra spaces do not matter.
- **A number says which unit it comes in:** `in weeks`. If it is not the unit of the field, it is converted with a declared conversion. If the header of the file gives another unit, `Delivery (days)`, nothing is read.
- **A file reports, it does not count:** the field of a number is marked `reported`, or `assumed` if it is an estimate. A `measured` value only gets in as a count, under the conditions below (XN02).
- **Dates need a calendar.** A program counts its days with numbers; `date 1 is "2026-12-21"`, outside the functions and only once, says which day 1 is. With that, a column is read `in date`: `arrives: "Arrives" in date`. The limits go in days of the program: `between 1 date and 60 date`. Only in programs that measure time in `days`.
- **A date is not guessed either.** These are read: `2026-12-21`, `21.12.2026` (with dots the day goes first, unless something else is said), `December 21, 2026`, `21-dec-2026` and `21/12/2026`, which can only be one day. `03/04/2026` may be two: it is rejected and both are given, unless the first line is `fechas=dma` (day first) or `fechas=mda` (month first), or the header says `Arrives (mm/dd/yyyy)`. If some cell contradicts that order, the doubtful ones are rejected again; if the header contradicts it, nothing is read. If a column has dates like `2026-12-11` and others written another way, or the header says another order, the first kind is rejected when day and month could have been swapped: Excel does it without warning. Two-digit years, years before 1900 or after 2100, days that do not exist and the number Excel uses to store a date (`46377`) do not get in. The time, if there is one, is ignored; with a time zone (`T03:00:00Z`) it is rejected, because it may be another day.
- **A count that arrives in a file** may be `measured` if it is said in three places: the field expires (`on_hand: Float pcs measured valid 10 days since counted`) and its date arrives in the same row; the column ends in `as measured` (`on_hand: "On hand" in pcs as measured`), and the host gives the permission (`counts: LoadCounts`). The value expires from the day it was counted, not from the day it was loaded.
- That input also receives the current day, the clock of the model: `read_counts(w.today, lines)`. A count dated after today is rejected. The page passes the clock by itself; in your properties you write it. The event of a file cannot move the clock (XN02).
- **A file may be older than what your tool already knows.** The compiler does not see it. If the tool used up or received pieces, an earlier count gives them back; an arrival that already got in may come again with another date. Decide what stays and write a property. A person may start counting while the tool releases or receives: what they had counted no longer holds. It does not see either whether a file is cut in the middle of a number, whether every date in a column was swapped, whether the calendar is the right one, or whether a «Forecast» column is read as a count. It does see a count of pieces with decimals, if the unit is «whole».
- `unique with part`: the key is two columns together. `order: "Order" unique with part` lets an order bring several parts, not the same one twice.
- `same_key(a, b)` compares two texts the way `unique` does: without capitals, extra spaces or kind of dash, and without the leading zeros or the `.0` that Excel removes from or adds to a number. Use it to compare what arrives today with what you already had.
- `unique`: the column does not repeat. If a key comes out twice, both rows are rejected: nobody knows which is the good one. Two keys that only differ in capitals, spaces or kind of dash are the same. Without `unique`, a repeated key gets in twice.
- `is "A" | "B"`: the only values accepted. «active» is read as «Active». `between a and b`: the limits, in the unit of the column.
- An empty cell is `Missing` if the field is `or missing`; it is `""` if the column says `or ""`; otherwise it is rejected. No other value can be put in its place.
- **The reader does not guess.** `1,250` may be one thousand two hundred and fifty or one and a quarter: it is rejected and both readings are given, unless the first line is `decimal=.` or `decimal=,` (the page adds it when the person chooses). It also rejects Excel errors (`#N/A`), keys that Excel turned into a number (`4.41E+12`), rows with too many or too few cells, and lost letters. The reasons come out in Spanish for now.
- **A column that nobody reads stops the load.** «Currency» or «Base quantity» change what the price says. The person confirms it on the page, which puts it before the file: `ignora=Currency`, with a tab between names. Those lines (`decimal=`, `fechas=`, `ignora=`) are put there by the page, which does not accept a file that already brings them; they go first, in any order, and do not count in the row number; `sep=;` belongs to the file and does count.
- The name of a column cannot say another unit: `"Weeks of delivery" in days` does not compile. It recognizes the units of the program and a short list of common words. Conversions are between single units: from `weeks` to `days` yes, from `pesos/thousand` to `pesos/pcs` no.
- It also stops if there is another header in the middle of the table, or if the first row carries the units. Texts lose the spaces at their edges; one with characters that cannot be seen is rejected. A cell cannot hold a line break.
- **The rejections are used.** The branch that receives the event names them and uses them; with `_` it does not compile (XN03). The compiler does not know whether you use them well: `first(rs, 0)` passes. They come one per cell, not one per row. Only the input builds the event: the tool cannot construct it (XN04), only your properties can. Show them: a file that got in halfway must not look like a complete one. Write a property that says how many rows did not get in.
- If no row could be read, the first list arrives empty. Decide what happens: almost always, keep the table that was there and say so.
- Paths and random events also bring loads that meet the declaration, so your properties run with tables that are not yours. Those that said «at the start there are 24» hold only for the start.

- **What it lacks to get in:** a round against it with no harm done. Two tools use it (master data and production release). In the 9.61 round, with a new agent, 14 of 48 files got something false in; 10 were closed (essay 73). What is left is what the file does not give away: one cut in the middle of a number and a column that was swapped whole.

### What was left out

Prose in properties and scenarios were tried on paper and with probes and did not stay: prose audits but does not read better, and scenarios do not need a new form.
