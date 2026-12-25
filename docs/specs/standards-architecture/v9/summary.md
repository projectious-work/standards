# The tool behind the standards: a page for approvals

## In short

This contract describes how the tool of the standards is built. It is one file that runs with Python and git,
without a network. This version adds a command that turns a specification into a readable page, and a check
that the readable parts are there.

## What changes

- A new command `spec-page` prints the page. Before, nothing in the tool made specifications readable.
- The existing command `check-specs` also looks for the summary, the diagrams and screen designs, and the fixed
  sections of new versions, such as risks, open points, and tests. Before, it looked only for the technical
  files and the security section.
- The tool gets one more building block, `review`. The other commands stay as they are.

![The owner, consumer maintainers, AI agents, and other organisations use the standards product. The product calls git on the same computer. The git host is not contacted.](diagrams/context.svg)

## To approve

- The tool does not draw diagrams. The agent draws them, and the tool checks that a drawing fits its source.
  Drawing inside the tool was rejected, because it would need a browser or a large library.
- The page is not stored in the repository. It is made again whenever someone needs it.
- Projects have to act: a new contract without the new parts fails the check. So the next release is a
  major version. Each new version also
  takes more work.
- Three older questions on records, templates, and a licence stay open. They do not affect this change.
- Accepted risk: a page can be forged. The approval therefore names a fingerprint that anyone can check.

## Promises

- The tool still works without a network and without further programs. (`STA-001`, `STA-002`)
- The page runs nothing and loads nothing, whatever a specification contains. (`STA-066`, `STA-068`)
- Specifications that were approved before cause no new errors. (`STA-067`)

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits exist
is written in files, not in the program. The tool reads them, creates the guides for agents, installs a release
in another repository, and checks both. It is written as a tree of small modules and delivered as one
file, so that a repository only has to copy it.

It never opens a connection, never runs content of a repository, and never writes outside the place it was asked
to work on. The same input always gives the same output. Each error says where it is, what causes it, and how to
repair it.

The new page follows the same principles. The command reads the named versions, runs the checks, compares
each version with the one before, and prints an HTML document. If something is missing, it prints the
error and no page. Everything on the page counts as untrusted, because anyone who changes the repository can
write it. So the text is made harmless, images are only shown, and the browser is told to run and load nothing.
