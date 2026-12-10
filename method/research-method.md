# The research method — knowing the visitor before the page

> A pre-step of build and spec, used when a page or a flow is for an audience nobody has
> studied yet: a new category, a new market, a new product line. It answers three questions
> before anything is drawn: what do these people struggle with, what do they expect, what are
> they afraid of. The outputs are checklists and personas the page is then built against and
> checked against. Requests: "research this category", "go deep on this audience before we
> design", "who buys this and why".
>
> It is not a review and not a build: it draws no layout and judges no screen. When the
> product's own research already answers the three questions, skip to the brief
> (`method/build-method.md` §1) and cite that research there.

---

## 0. Order of work

One topic at a time, slowly: **research → checklists → personas → concept**. A second topic
starts when the first has its checklists and personas; several topics in one pass produce one
blurred audience. A large run is split into one session per topic, each given the method and
the first topic's outputs as the example.

Ask the owner before starting what is already settled (approved claims, an existing brand
book, a tone of voice, earlier studies) and leave it out of the research; repeating approved
work is cost with no finding.

## 1. Sources

Work outward from the people, not from the product:

| Source | What it gives |
|---|---|
| Forums and communities where the audience talks to itself | the problem in their words, what they tried, what went wrong |
| Reviews of the established providers (review sites, app stores) | expectations met and broken, the reasons people leave |
| Long-form video and its comments | the questions people ask before they buy |
| Published studies and clinical or industry reports | what can be claimed, and for whom (§5) |
| The product's own data: analytics funnels, support tickets, search queries | where people drop, what they ask after buying |
| Competitors' pages and flows | how the market answers the same doubts (§2) |

- **A closed source is opened, not skipped.** A paywall, a login, a regional block, a human
  check: tell the owner which source is closed and what would open it, and wait. A report
  that silently leaves out the sources that were hard to reach is a report about the easy
  ones.
- **Every claim keeps its source.** A sentence in the result links to where it came from; a
  claim with no link is marked as the researcher's reading.
- **Capture what the owner sends.** Screenshots and links the owner drops into the
  conversation are saved with the research the moment they arrive, with a line on what they
  liked in each.

## 2. Competitors

- **The market's leaders, checked by traffic.** Verify each candidate's size with a traffic
  measurement before it goes on the board; a site with a few thousand visits a month teaches
  little about what works at scale. Small players appear only for a named reason (a device
  nobody larger uses).
- **Ordered by strength.** The board runs from the strongest player to the weakest, with the
  measure written under each name.
- **Captured at the width being designed.** Phone width by default; desktop only when the
  desktop page is the task.
- **Whole pages and whole flows.** The page from first screen to footer, the questionnaire
  to its end; a hero screenshot is not a competitor study.
- For each: what they lead with, how they answer each fear from §3, the devices worth
  borrowing as patterns (build method §1: references are patterns, not identities).

## 3. The three checklists

The research is condensed into three lists, in the audience's words:

1. **Problems** — what is wrong in their life now.
2. **Expectations** — what they want back or want to get, and how soon.
3. **Fears and doubts** — what stops them: safety, cost, embarrassment, effort, distrust.

- As many items as the research found. No quota: seven is not a target.
- Each item carries its source and how often it came up.
- The lists sit next to the mockup they are for (build method §6). Once a page exists, every
  item is marked `covered`, `partly` or `not`, with the section that answers it. The marks
  are updated whenever the page changes; a stale checklist is worse than none.
- **The strong item gets its own place.** An item that recurs with force ("to feel like
  myself again") is not answered by a line in a list: it gets a section, usually near the
  top. Every item is covered at least partly before the page is called a concept.

## 4. Personas

A persona is a working board, not a card with a stock photo. One board per persona, a frame
for each of:

1. Portrait: who, age, situation, what a day looks like.
2. Experience so far: what they have tried and how it ended.
3. Motivations.
4. Needs.
5. Expectations.
6. Fears and doubts.
7. Triggers, channels and how the decision is made.
8. Alternatives and deal-breakers.
9. What the page must do for this person.
10. Journey: from the first thought to the first order and after.
11. Flow on the page: where they enter, what they look for first, where they leave.

Beside the boards:

- **The share of each persona** in the audience, as a bar and a number, repeated in the first
  line under the persona's name. A page is weighted toward the large shares.
- **The age table**: age bands with each band's share of the whole audience and of online
  buyers. Claims and photographs are chosen for the bands that actually buy.
- Each number carries its source; an estimate is labelled as one.

## 5. Claims and evidence

- **Read the sample before the conclusion.** A study's result holds for the people it
  studied. Before writing "this cannot be promised" or "this can", check the age, the
  condition and the size of the sample against the audience and the persona; look for a study
  on the audience's own band.
- **Say what can be said, promise nothing to everyone.** The usual honest form is "many
  report", "in a study of people aged X to Y", never a guarantee to the reader.
- Wording that touches health, money or law is marked for the product's legal or medical
  review; the researcher does not clear it.

## 6. The result

- **A page a person can read.** The owner and the team read the result, so it is a clear,
  informative page: the three checklists, the personas with their shares, the competitor board
  in order, the open questions. Not a transcript of the search, not a wall of links.
- **A plan with reasons.** When the research leads into design, the plan names every section
  of the page, why it is there (which checklist item, which persona) and the source behind it.
- **One place per topic.** In the design file each topic has one section holding three zones
  side by side: the page, the research (checklists, personas, shares), the competitors. A
  pointer is left where a mockup was moved from.
- **The concept is made in a copy.** The page that the research changes is duplicated first;
  the approved version stays untouched beside it.

## 7. Guardrails

- No invented quotes, numbers or sources. A gap is written as a gap.
- No personal data of real people in the result: quotes are anonymised, usernames dropped.
- The research proposes; the product's owner decides what the page says. Competitors' devices
  are borrowed as patterns, never as identities.
- The page built from the research is still built by the build method and judged by a
  separate review.
