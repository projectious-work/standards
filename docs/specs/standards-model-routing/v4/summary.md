# Aleph Alpha joins the comparison of AI models

## In short

The standards help a project to choose its AI models. They hold a list of providers whose models are always compared.
The German provider Aleph Alpha is added to this list.

## What changes

| Topic | Before | After |
|---|---|---|
| Providers that are always compared | 12 | 13, with Aleph Alpha |
| Charts and recommendations | From the data of the project | The same, until the project next collects data |

## What it looks like

```text
Aleph Alpha   <- new
Anthropic
DeepSeek
Google
Meta
MiniMax
Mistral
Moonshot
OpenAI
Qwen
Thinking Machines
xAI
Z.ai
```

## Options with pros and cons

### Aleph Alpha (recommended)

The list gets the name under which the models are published today.

- For: It is what you asked for, and the German models are looked at for certain.
- Against: The company has worked under the name Cohere since December 2026. The entry may have to be renamed.
- Providers in the list: 13

### Cohere

The list gets the new name of the merged company.

- For: The name lasts longer.
- Against: At most three models of a provider are compared. Cohere's own models could push out the German ones.
- Providers in the list: 13

### Both names

The list gets both.

- For: Nothing is missed.
- Against: One company stands in the list twice, and each collection of data takes more work.
- Providers in the list: 14

## What you decide

| Point | What it means |
|---|---|
| The name is Aleph Alpha, not Cohere | You check the list before each larger release and can rename the entry then. |
| Accepted risk: no point in the charts for now | The provider publishes no price per use, and its test results are for other tests or other versions than the ones in use here. Nothing is estimated. |

## Promises

| Promise | Kept by |
|---|---|
| Aleph Alpha is considered whenever a project collects new data. | `STR-007`, `STR-044` |
| No price and no test result is invented for it. | `STR-046` |
| A project can leave it out. | `STR-005` |

## The contract in prose

A project can use many AI models, and they differ in price and quality. The standards help with the choice. An agent
collects prices and results of public tests, each with its source and date, and writes them into one file. A tool
checks this file and draws a page and two pictures from it. A person approves each change.

The tool compares models by quality and cost. A model is efficient if no other one is both better and at least as
cheap. Models whose weights are public and models whose weights are not form two groups, each with its own line. If the
project has measured results of its own, they count more than public tests. No missing value is guessed.

The page begins with the main result: which model is the default for the most types of tasks. A table follows with the
default, the stronger model for difficult cases, and the reason. Then come the overview of all models, the charts, and
the data. Colors, typefaces, and logo come from the file in which your company describes them; without one, the page has
a neutral look. If the look or the data changes, a check reminds you to draw the page again.

Which models are compared follows from three lists. The standards bring a list of providers, the project adds its own
models, and it names those it does not want. New is only that the first list also holds Aleph Alpha. The list holds
names, never versions, prices, or results. The next time an agent collects data, it also looks for up to three models of
Aleph Alpha. What it does not find stays empty, and the page says what is missing.
