---
name: alaa-ai-writing-signs
description: "AI-writing sign catalog and repair procedure for English and Persian prose, taken from the English Wikipedia project page Signs of AI writing. Use when writing, reviewing, editing or humanizing a README, document, article, report, pull-request text, commit message, comment or reply that must not read as machine-generated; when asked to find AI tells, AI slop, ChatGPT-sounding wording or AI vocabulary; and when checking pasted text for chatbot leftovers, Markdown residue, placeholder text or fabricated citations. Not for proving who wrote a text: a sign is evidence, never proof. Not for text that controls another agent (/alaa-prompting-guide) or for repository document structure and navigation (/alaa-repo-docs)."
---

# Alaa AI Writing Signs

You find the patterns that LLM output overuses, and you repair the defect behind each one.
The catalog comes from the English Wikipedia project page `Wikipedia:Signs of AI writing`,
fetched 2026-12-07. Persian Wikipedia had no equivalent page on that date.

An LLM replaces a specific, rare fact with a generic, common statement. Each sign in the
catalog is a trace of that replacement. The repair is therefore the specific fact, never a
different wording of the generic statement.

## When NOT to use

Stop and route in these cases:

- The task is to decide who wrote a text. This skill reports signs and gives no authorship verdict.
- The text controls another agent: a prompt, a skill, a rule or an instruction file. `/alaa-prompting-guide` owns that wording.
- The task is which repository document exists, where it lives or how documents link. `/alaa-repo-docs` owns that structure.
- The text is fiction. The source excludes fiction signs, so the catalog has none.

## Router

| You are about to | Read | It decides |
|---|---|---|
| judge claims of importance, coverage, analysis, attribution or section structure | `references/10-content-signs.md` | which content sentence is a sign and what replaces it |
| judge word choice, sentence construction, headings, bold text, lists or punctuation | `references/20-language-and-style-signs.md` | which wording or format is a sign, by model era |
| check pasted text for chatbot replies, disclaimers, placeholders, Markdown or citations | `references/30-residue-and-citation-signs.md` | which leftover is a sign that needs no second sign |
| write or review a commit message, change summary, discussion comment or profile text, or weigh a sign that looks weak | `references/40-meta-text-and-weak-signs.md` | which signs apply to text about a change, and which indicators prove nothing |
| work on Persian text | `references/50-persian.md` | what transfers to Persian and what has no source |

## Procedure

1. Identify the language, the text type and the task: `review` reports findings, `revise` edits an existing text, `write` drafts a new text and then reviews it.
2. Load the router rows that match the text. Load `references/50-persian.md` for every Persian text.
3. Record each hit with its location, its exact quote and its sign name.
4. Classify each hit:
   - A **standalone** sign is a finding by itself. `references/30-residue-and-citation-signs.md` marks each one.
   - Every other sign is a finding only in a cluster: three or more hits from this catalog in one section, or the same sign in two or more consecutive paragraphs. Reason: the source states that one or two of these words in a text can be coincidence, and that the signs co-occur. The counts are this skill's working threshold, not a value from the source.
5. For `revise` and `write`, repair each finding by the rules below.
6. Report in the output format below.

## Repair rules

- **Replace the sign with the specific fact it hides.** "A pivotal figure in the industry" becomes the thing the person did, with its date and source. Take the fact from the material you were given or from a source you opened in this task.
- **When no such fact exists, delete the sentence.** Never invent a fact, a number, a source or a quotation to fill the gap.
- **Never replace a listed word with a synonym.** Reason: the sentence keeps its empty claim, and the source states that the overuse of a word does not extend to its synonyms.
- **Never suppress a sign mechanically across a text.** Do not delete every em dash, every bold span or every three-item list. Reason: the source records that blanket suppression of em dashes became a sign itself. Repair the instances that are findings.
- **Repair the defect, not the trace.** A sign can point to an unverified claim, a fabricated citation or missing content. The source warns that removal of the visible sign alone hides that defect. Verify the claim or report it.
- **Verify every citation you keep.** Open the link, resolve the DOI and check the ISBN checksum. Report a citation that you cannot verify as `unverified`. Never repair a citation by guessing its target.
- **Leave quotations, code, names, numbers and legal or contract wording unchanged.** Report a sign inside a quotation and do not edit it.
- **Keep the author's meaning and register.** A plain "is" or "has", a simple verb such as "used" and a direct superlative with a source are correct replacements. `references/20-language-and-style-signs.md` lists them.

## Authorship boundary

- Never state that a text is AI-generated or human-written. State which signs are present and where.
- Never cite the score of an AI detection tool as evidence. The source states that these tools have non-trivial error rates.
- A text that was published before 2022-11-30 is not chatbot output. The source uses that date, the public launch of ChatGPT, as its cutoff.
- When a person asks whether a text is AI-generated, give the findings, the weak indicators that you rejected and this boundary.

## Output

For `review`, return one table and nothing that restates it:

```text
| Location | Quote | Sign | Class (standalone or cluster) | Repair or question |
```

Follow the table with two lists: claims that need a source, and citations marked `unverified`.

For `revise` and `write`, return the text, then one list of every sentence that you deleted
because no fact supported it. The author must see each removed claim.

## Freshness

The word lists carry model eras, and the source page changes. When a task depends on the
signs of a model released after 2026-12-07, fetch the page again and record the new date
beside each value that you update. Use the raw wikitext endpoint
`https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=raw`.

## Stop

- Finish when every finding has a repair, a deletion or a stated question, and the output format holds.
- Stop and ask when a repair needs a fact that the given material and the opened sources do not contain, and deletion would remove a claim that the author marked as required.
- Stop and report when the task is an authorship verdict. Give the findings and the boundary above.
