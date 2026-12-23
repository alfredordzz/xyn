# I built a programming language for AI agents. It didn't beat Python.

*Alfredo Rodríguez Villarreal, December 2026*

AI agents now write a lot of code, much of it in Python, a language designed for people. So I had a theory: an agent should do better with a language made for one field, containing only the words that field actually uses.

I built that language with Claude Code and tested the idea five times. Each time, the result I needed was written down before the test ran. It never got there, so I stopped.

## The language

It is called Xyn, from the Greek *xynós*, "what is common." The first version was careful. It knew that a stock count expires, that a missing number is not zero, and that a supplier saying 40 is not the same as someone counting 40.

The second version, Xyn 10, started from zero and followed the theory strictly. An agent collected 30 public problems in production planning and inventory. Ten were encrypted and set aside for a final exam that Xyn never qualified for. A word could enter the language only if three problems from two sources needed it, and if it removed 30% of the lines or prevented a mistake that had really happened.

Two ideas survived. One carries a running balance from one period to the next. The other finds the best plan:

```
recorre d in demanda con inv=inicial:        # for each period, carrying the inventory
    pide = arriba(max(0, d - inv), lote)     # order what is missing, in full lots
    inv = inv + pide - d
da pide, cierre=inv                          # return orders and closing stock
```

Bills of materials, line balancing and machine efficiency all sound essential to planning. None of them was needed by three problems. The whole guide to the language fits on one page.

## Five tests

| Question | Needed to continue | Result |
|---|---|---|
| Does a complete tool in Xyn let fewer serious errors through than one in Python? | Half as many | **Tie.** None of the six tools failed any of 232 serious cases. Xyn used about 50% more tokens |
| Is Xyn 10 cheaper for an agent on short problems? | 50% of Python's tokens or less | **196%** (126% with startup) |
| And after the engine learned to check programs by itself? | 65% or less | **117%** |
| Is a long program much shorter? | 50% of Python's size or less | **81%** |
| Without a warning, do agents say "fine" when data is missing? | More than 10% of the time, or there is nothing to fix | **1 in 48**, in Python |

Token counts for Xyn 10 leave out the roughly 56,000 that any agent spends just starting up. Both short tests used problems that had shaped the language, which gave Xyn an advantage.

## Why shorter was not cheaper

On short problems, Xyn 10 programs were 36% shorter than Python's and passed every test case. The agents still did not spend less. My best explanation has three parts.

**Checking takes as much as writing.** The test rules were almost as long as the programs. A good test computes the answer another way, and no special word makes that shorter.

**Agents did not trust the new language.** The guide told them what the engine already verified. They solved part of the work again in Python anyway. The first time they had a point: the engine had returned 293.749999 instead of 293.75.

**Typing was never the main job.** Understanding the problem costs the same in any language, and so does becoming sure of the answer.

English went through something similar. In 1930 Charles Ogden proposed [Basic English](https://en.wikipedia.org/wiki/Basic_English), with only 850 words. It was meant to be easy to learn, but "eat" became ["have a meal"](https://mentalfloss.com/article/63973/guy-who-tried-edit-english). What you remove from the dictionary comes back in the sentence.

## The test I should have run first

The last idea was a different goal: a language where a program cannot say "fine" if something is missing. This time I built nothing. Four agents got six short requests in Python, with 24 hidden gaps: a pallet nobody weighed, material on quality hold, a machine that was not on the list.

Two agents had no warning and made one mistake in 48. The other two got one extra line: *if something is missing or does not add up, do not answer "fine."* They made none, and both invented an "unknown" status on their own. That is what the language was going to force them to write.

It took a few minutes. The whole project could have started there.

## What I got wrong

- **My first target was impossible.** I compared total tokens, but startup alone was more than half of the total. Xyn could not have reached 50% even by spending nothing. I changed the measure after the first run, before the final one.
- **I never measured where the tokens went.** I assumed writing was the expensive part and designed a language to shorten it.
- **I asked the deciding question late.** By then there were more than 70 short reports about the language, and only a few compared it with anything.

## What this does not show

These were small programs, a handful of agents and one AI model. The same model helped design the language, wrote programs in it and wrote the test cases. I did not test weaker models, people reading the code, or tools maintained for years. This is enough for me to stop. It does not prove that no language could help.

## What I kept

The useful part was never the syntax. It was a few rules: never guess when a value can be read two ways, never turn a missing number into zero, and never use an old count without saying what day it is. They now live in a small Python library, [`datosfirmes`](https://github.com/alfredordzz/xyn/tree/main/datosfirmes).

I also kept a habit. Before testing an idea, I write down the result that would make me drop it. It works for a supplier, a forecast or a new system as well as for a language.

---

**How this was made.** The theory, the direction and the decisions to continue or stop were mine. Claude Code wrote the language, the tests and the first draft of this article. All plant data is invented. The rules, results and programs are in the [repository](https://github.com/alfredordzz/xyn), mostly in Spanish: [first comparison](https://github.com/alfredordzz/xyn/tree/main/experimentos/edicion963_comparacion), [Xyn 10](https://github.com/alfredordzz/xyn/tree/main/experimentos/edicion1000_uso), [long program](https://github.com/alfredordzz/xyn/tree/main/experimentos/programa_largo), [missing data](https://github.com/alfredordzz/xyn/tree/main/experimentos/huecos).
