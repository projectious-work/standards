# The company standards: contracts get a readable front page

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. They get
one more ability: a person who has to approve a contract understands it quickly.

## What changes

| Topic | Before | After |
|---|---|---|
| Start of a contract | Technical text | A summary in plain words |
| Pictures, risks, open points, tests | Each author decides | Part of each new contract |
| Reading a contract | Open several files | One readable page |

![The owner writes and releases the standards. People and agents of product repositories work with an installed release. Other organisations start their own bundle from it. The product uses git and contacts no other system.](diagrams/context.svg)

## To approve

| Point | What it means |
|---|---|
| Two new abilities | Nothing is removed. Contracts approved earlier stay as they are. |
| Projects have to act | They write the new parts for each new contract. So the next release is a major version. |
| New risk | The new parts can slow down small changes. For a part that does not apply, one sentence is enough. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| Each new contract tells you in plain words what it is about and what you approve. | `STS-049` |
| You get one page for everything that belongs to one approval. | `STS-050` |
| Contracts that are already approved stay valid. | `STS-049` |

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party text
without its source. Projects can tune selected values, choose their models per task, and ask what depends on a
rule before they change it. An organisation outside the company can start its own rules from it.

New in this version is the view of the person who approves. Contracts were complete but hard to read. Now each
new one carries its own summary and pictures, and the tool turns them into a page that starts with the result.