# standards-contract-review: overview (feature, v4)

Non-normative. Basis: `standards-architecture@v13`. Roadmap item RM-55, before RM-47; idea
`docs/ideas/2026-12-25-readable-contracts.md`.

## Goal

The owner approves contracts quickly and still knows what they approve. They read a page of version 1 on
2026-12-25 and asked for a page whose parts follow from the content of the contract, for diagrams that are easy to
read, for a clear beginning and end of the contract, and for a look that is kept apart, so that each company can
use its own. Version 2 does this. Version 3 added the second stage that the owner chose then: parts that the reader
operates. This version corrects two gaps in the frame of a prototype and three unclear places. They judge a behavior by trying it, and decide start values, texts, and an order by setting them, instead
of describing changes in words.

## Scope and non-goals

In scope: the rulebook, the readable parts of a specification, the sections it must have, drawings, themes, their
checks, and the page.

- The tool does not judge whether an answer or a text is true, and it does not translate.
- The page collects no comments and no approvals. A page service or the pull request does that.
- The page neither saves nor sends what the reader sets. The reader copies one text.
- No library for prototypes and no language to describe them: a prototype is plain HTML, CSS, and JavaScript.
- The prototype is no part of the product; its code is not reused.
- Diagrams outside `docs/specs/` stay as they are.
- Specifications that are already frozen are not changed.
- Reviews of code and of all specifications together (`SPL-050`) keep their own form.

## Success criteria

- Two people who do not know a contract can say after three minutes what it is about, what changes, and what
  is to be approved (`STV-048`).
- In the first five approvals after the release, nobody asks back what exactly is being approved, and nobody
  misses a part that a wrong answer left out. The comments and messages of these approvals show it.
- In the first three approvals with operated parts, the agent takes the choices from the copied text without asking
  back what is meant.

## Assumptions and dependencies

- The person who approves has a current browser. No network is needed.
- `standards-architecture@v13` freezes first, which replaces v12.
- Version 2 is in release v5.0.0. Its contracts and rulebooks stay valid. Version 3 was in no release.

## Decisions and alternatives

- **A rulebook with questions decides the parts.** See the table below.
- **The rulebook is data of the bundle.** The tool knows how to show each part; which part is there, and what its
  question is, stands in one file. A company that maintains its own bundle can change names, wording, and
  dependencies there, but not add parts, because the tool would not know how to show them.
- **Section and answer must agree in both directions.** A yes without content and content without a yes are both
  errors. Otherwise the list of answers on the page could say something else than the page.
- **Seven questions need a reason for a no:** those that bring a diagram, because the concept asks for the reason
  when a diagram does not apply (`STS-049`), and the one about a break, because a wrong no there does the most
  damage. A reason for all 15 would be filled in without thinking.
- **The views no longer depend on the kind of the specification.** Version 1 required fixed views for a concept,
  an architecture, and a feature. The answers say it more exactly. Only an architecture must still show its
  context and building blocks (`STV-055`), and a feature its screens or the reason (`STV-009`).
- **The tool draws the diagrams from data.** Mermaid pictures were hard to read: small text, long lines, no fixed
  places. Drawing Mermaid also needs a browser, which the tool cannot use (`STA-001`). A drawing from boxes on a
  grid needs only the standard library, takes the colors of the theme, and cannot be out of date. The price is
  that the author chooses the places, and that a git host shows the data and no picture.
- **The arrangement of a drawing is fixed in the contract.** An author can tell before the check whether a line
  runs through a box, and another release gives the same answer. Text widths are assumed, not measured, because the
  standard library cannot read a typeface; so drawings use the typefaces of the system.
- **A drawing that would be hard to read is an error, not a warning.** Limits of 12 boxes and 20 lines force a
  second drawing in time.
- **A theme holds roles, not rules.** It has 21 colors, typefaces, a radius, and a logo, but no style sheet. So a
  theme cannot hide a part, move one, or load something. A prepared typeface can still show wrong letters; review
  and the digest on the page answer this. A company style sheet was rejected for this reason.
- **The setting `theme.file` belongs to the repository, not to `spec-page`.** Other pages and charts of the
  standards can use the same theme.
- **Promises and prose stand at the start of the contract.** A reader who decides needs changes, risks, and
  decisions first; the promises introduce the requirements that keep them.
- **The summary is a file of the version, with fixed English headings.** It is reviewed and frozen with the
  contract, and a check can find its sections. A translation has headings of its own.
- **The page is generated and not committed.** It repeats the version, so a committed copy could only become
  outdated.
- **The fingerprint equals the hash of the later freeze file.** The approval then fits the frozen version
  without another file or format.
- **One script of the tool, and none where nothing is operated.** The page can hold text from anyone who changes the
  repository. So this text is never run; switches, values, and tasks are data that the one script reads from the page.
  Only background is folded.
- **A prototype has code of its own, in a sealed frame.** See the table below. The browser gives the frame an origin of
  its own and few rights except to run its program. Trials on 2026-12-25 in Chromium, Firefox 140, and WebKitGTK 2.52 tried
  to get out. No way led to the page. Three gaps came up. A frame can open an address by itself, so `policy.hosted` keeps the
  rule for frames. A program could send data by WebRTC and write to the clipboard, so a prefix takes both
  away. This held in the trials: WebRTC in Chromium and Firefox, the clipboard in all three. WebKitGTK has no WebRTC, so for
  Safari that is open until the tests before the release. In Firefox and WebKit a program can announce an address, and the
  browser connects to it; Firefox also looks up the names of links. Nothing found prevents this, so it is an accepted risk.
- **The prefix asks the getter of the browser for the prototype of `document`.** Version 3 read `document.__proto__`. An
  image named `__proto__` hides that property, so the prefix removed nothing, and a click could write to the clipboard.
  Trials on 2026-12-25 in Chromium, Firefox 140, and WebKitGTK 2.52: the old line failed each time, the new one held, also in
  a frame inside the frame. Forbidding the name in the elements was rejected: the program can make such a frame itself.
- **The frame has two policies.** With the one policy of version 3 the program could read the listed hash and ask for a script
  with this hash from any address: the request went out in Chromium, Firefox, and WebKitGTK, with what the reader had set in its
  address. A second policy without a hash allows no address, and what runs has to pass both. In the trials of 2026-12-25 no
  request came through any more. A nonce in place of the hash was rejected: the program can read it as well.
- **One more gap in the engine of Safari is accepted.** There a program can add a policy with an address for reports, and
  the browser sends one. The report holds nothing of the page, but the address can hold what the reader has set. Chromium
  and Firefox do not do this. It belongs to the risk that the owner accepted with version 3.
- **The known gap is accepted, not hidden.** Giving prototypes no values was rejected: they could not show what the reader sets.
  Searching the program for forbidden words was rejected as a protection: whoever wants to can write them differently.
- **The prototype starts by hand.** Nothing moves unasked, a print shows the picture, and a faulty program does not
  stop a page that is only read.
- **One text for all choices, at the decision.** A text per part was rejected: the reader would copy up to three.
- **A changed choice changes the contract first.** Taking the choices as an approval with changes was rejected:
  nobody would have seen the approved text, and the fingerprint would not fit.
- **The four new questions may stay unanswered.** Otherwise each contract in work would fail the check after a
  minor release. The page shows them as not answered, and the reviewer remarks on them without
  blocking the freeze.
- **`--hosted` is an option.** Page services add scripts of their own, for comments for example; the strict policy
  blocks them, as a trial with a page of version 2 showed. Leaving the policy out for everyone was rejected: a file that is
  opened locally has no other protection.
- **Tables on the page, lists in `requirements.md`.** In Markdown a table row is one line, so a changed word in a
  long requirement would mark the whole line in each comparison.
- **Own page instead of the page of one vendor.** The standards depend on no agent product (`STS-005`). The page
  is plain HTML and can be handed over on a page service (`STV-047`).

### Alternatives for the prototype

| Alternative | Makes easy | Costs | Wins when |
|---|---|---|---|
| A: own program in a sealed frame (chosen) | real movement and any interaction; agents write it without a new language | code of a contract runs in the browser, shut off | behavior is to be judged |
| B: a chain of pictures to click through | no code of a contract runs | shows no movement; every state needs a picture | only the order of screens matters |
| C: a link to a running test system | the real thing | needs a network and access, and changes after the approval | the product exists already |

### Alternatives for the choice of the parts

| Alternative | Makes easy | Costs | Wins when |
|---|---|---|---|
| A: always everything (version 1) | building it, nothing is forgotten | long pages, many parts without content | all contracts are alike |
| B: the agent decides freely | no rules, very flexible | every page looks different, nobody notices what is missing | the reader knows the subject well |
| C: rulebook with questions (chosen) | short pages, the tool can check the choice | 15 answers per contract, a wrong answer hides something | contracts differ, and the reader is not the author |

The pictures of the page are in `design/` of versions 2 and 3. The owner approved C with version 2 (`SDD-014`).

## Risks

| Risk | Level | Response |
|---|---|---|
| A wrong no hides something important | medium | The reviewer checks each answer (`STV-012`), seven of them need a reason (`STV-054`), and the page lists all of them (`STV-067`) |
| A summary hides something or is wrong; the tool compares only citations | medium | The reviewer compares it with the contract (`STV-012`), and the page shows the differences the tool found itself (`STV-023`) |
| A prototype misleads in its frame, or behaves differently from the contract | medium | The reviewer runs it and reads its program (`STV-012`); the page says that the contract applies (`STV-073`) |
| A program gives away what the reader has set, hidden in an address that it announces | low | It never sees the page. The reviewer looks for addresses in the program (`STV-012`), and the page names the gap (`STV-074`) |
| A program with an endless loop stops the page | low | It starts only by hand (`STV-073`); the reader closes the page and loses only unsaved choices |
| On a page service with `--hosted` only the escaping protects the page | low | Tests with hostile text (`STV-036`); the service has a policy of its own |
| The reader sets something and approves without the text | medium | The page says that nothing is saved and that the contract does not know the change yet (`STV-078`) |
| Browsers other than Chrome treat the frame differently | low | The tests run in three browser engines before the release (`STV-074`) |
| More work per version; authors answer or fill sections without thinking | medium | A small change copies the answers and edits a few lines; most answers are one word |
| The own drawing program needs care: every rare arrangement is a possible bug | medium | Few forms, fixed limits, and an error instead of a bad picture (`STV-061`) |
| A theme with a prepared typeface or logo misleads the reader | low | A change of a theme is reviewed (`STV-012`), and the page names its digest (`STV-070`) |
| A page on a page service reaches the wrong people | medium | Limit by data class and by access (`STV-047`) |
| Someone hands over a forged page | low | The approval records the fingerprint, which anyone can compute again (`STV-015`) |
| The limits of 200 and 800 words are not measured | low | They only cause a warning and can change with the next version |

## Open points

No open point changes a requirement.

| Point | Who decides | By when |
|---|---|---|
| May the look of the owner's company go into its brand repository as a file? Until then its pages use the neutral look. | Owner | before the first page with that look |

## Release and rollback

The release is minor (v5.1.0): nobody has to do anything. Contracts in work may answer the four new questions, and
frozen ones stay as they are. A bundle of its own gets the new parts when it adds the questions and blocks to its
`review-parts.toml`. If the feature proves wrong, a repository goes back to the previous release; a version that
already answers one of the four questions then has to remove the answer and the part.

## Sources

Read on 2026-12-25. Ideas for parts and layout were compared with these sources; no text or code was copied.

- Parts and layout of the page: the 20 examples of [The unreasonable effectiveness of
  HTML](https://thariqs.github.io/html-effectiveness/), above all "Implementation plan" and "Code approaches", and
  [artifacts in Claude Code](https://code.claude.com/docs/en/artifacts) (comments on a page).
- Levels of the architecture diagrams: [C4 model](https://c4model.com/).
- The required sections come from established templates: ISO/IEC/IEEE 29148:2018, [KEP
  template](https://github.com/kubernetes/enhancements/blob/master/keps/NNNN-kep-template/README.md), [Spec Kit
  template](https://github.com/github/spec-kit/blob/main/templates/spec-template.md), [Rust RFC
  template](https://github.com/rust-lang/rfcs/blob/master/0000-template.md), [design docs at
  Google](https://www.industrialempathy.com/posts/design-docs-at-google/), and [arc42](https://arc42.org/overview).
  The comparison section by section is in version 1.
- Operated parts: examples 07, 08, 18, 19, and 20 of the same collection, chosen by the owner.
- Frame and policy: [HTML standard, sandboxing](https://html.spec.whatwg.org/multipage/browsers.html#sandboxing)
  and [Content Security Policy Level 3](https://www.w3.org/TR/CSP3/); not read for this version, the behavior was tried in the browsers.
- Contrast values: [WCAG 2.2](https://www.w3.org/TR/WCAG22/), 1.4.3 and 1.4.11.

## Trace: architecture requirements to feature requirements

| STA | STV |
|---|---|
| `STA-066` | `STV-017` to `STV-030`, `STV-036` to `STV-038`, `STV-044` to `STV-046`, `STV-049` to `STV-052`, `STV-066` to `STV-068`, `STV-072`, `STV-078`, `STV-079` |
| `STA-075` | `STV-030`, `STV-073`, `STV-074`, `STV-081` |
| `STA-067` | `STV-001` to `STV-011`, `STV-031` to `STV-034`, `STV-039` to `STV-043`, `STV-054` to `STV-059`, `STV-075` to `STV-077` |
| `STA-068` | `STV-030`, `STV-036`, `STV-037`, `STV-069` |
| `STA-069` | `STV-053` to `STV-057`, `STV-067`, `STV-071` |
| `STA-070` | `STV-060` to `STV-062` |
| `STA-071` | `STV-063` to `STV-065`, `STV-069` to `STV-071` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-049`, `STS-050` (concept) | `STV-001` to `STV-016`, `STV-035`, `STV-039` to `STV-043`, `STV-047`, `STV-048`, `STV-053` to `STV-057`, `STV-072`, `STV-080`; the reason of a no is the reason why a diagram does not apply |
