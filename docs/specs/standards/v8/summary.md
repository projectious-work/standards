# The company standards: contracts get a readable front page

## In short

The standards are the common rules for all projectious.work projects, for people and for AI agents. This
version adds one ability: a person who has to approve a contract can understand it quickly.

## What changes

- Each new contract starts with a summary in plain words. Before, there was none.
- Each new contract shows the fitting diagrams and screens and names its risks, open points, and tests. Before,
  each author decided that.
- The tool of the standards makes a readable page from a contract. Before, the reader opened several files.

![The owner writes and releases the standards. People and agents of product repositories work with an installed release. Other organisations start their own bundle from it. The product uses git and contacts no other system.](diagrams/context.svg)

## To approve

- The standards product gets these two new abilities. Nothing is removed.
- Projects have to write the summary and the diagrams for each new contract. Old contracts stay as they are.
- Projects have to act: a new contract without the new parts fails the check. So the next release is a
  major version.
- No open decisions and no new risk for data: the page is made on your own computer.

## Promises

- Each new contract tells you in plain words what it is about and what you approve. (`STS-049`)
- You get one page for everything that belongs to one approval. (`STS-050`)
- Contracts that are already approved stay valid. (`STS-049`)

## The contract in prose

projectious.work runs many projects, and people and AI agents work in them. The standards give all of them the
same rules from one place. A project installs a released version and gets three things: the full rules, short
guides that agents load when they need them, and a small block that is always loaded. A tool checks that
nothing was changed by hand and that specifications are complete.

The product guides, it does not police. It runs no service, needs no network, and contains no third-party
text without its source. Projects can tune selected values, choose their models per task, and ask what
depends on a rule before they change it. An organisation outside the company can start its own rules
from it.

New in this version is the view of the person who approves. Contracts were complete but hard to read. Now each
new one carries its own summary and pictures, and the tool turns them into a page that starts with the
result.
