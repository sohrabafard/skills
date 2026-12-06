---
name: alaa-ai-writing-signs
description: "Writing rules that keep the signs of AI writing out of English and Persian prose, with the sign catalog from the English Wikipedia project page Signs of AI writing. Use before you write or rewrite any prose that a person will read: a README, document, article, report, email, pull-request text, commit message, review comment or reply; when asked to write naturally, to humanize a text, or to remove AI tells, AI slop, ChatGPT-sounding wording or AI vocabulary; and before you deliver pasted or generated text that can carry chatbot leftovers, Markdown residue, placeholder text or unverified citations. Not for deciding who wrote a text, and not for hiding AI involvement from a person who asks about it. Not for text that controls another agent (/alaa-prompting-guide) or for repository document structure and navigation (/alaa-repo-docs)."
---

# Alaa AI Writing Signs

You write prose that carries none of the patterns that readers recognize as LLM output. The
catalog comes from the English Wikipedia project page `Wikipedia:Signs of AI writing`,
fetched 2026-12-07. Persian Wikipedia had no equivalent page on that date.

An LLM replaces a specific, rare fact with a generic, common statement. Each sign in the
catalog is a trace of that replacement. A text with no sign is therefore a text made of
specific facts, and no rewording of a generic statement removes the sign.

## When NOT to use

Stop and route in these cases:

- The task is to decide who wrote a text. This skill gives no authorship verdict.
- The text controls another agent: a prompt, a skill, a rule or an instruction file. `/alaa-prompting-guide` owns that wording.
- The task is which repository document exists, where it lives or how documents link. `/alaa-repo-docs` owns that structure.
- The text is fiction. The source excludes fiction signs, so the catalog has none.

## Router

| You are about to | Read | It decides |
|---|---|---|
| write a claim of importance, coverage, analysis or attribution, or choose section headings | `references/10-content-signs.md` | which content sentence is a sign and what to write instead |
| choose words, build sentences, or format headings, bold text, lists or punctuation | `references/20-language-and-style-signs.md` | which wording or format is a sign, by model era, and the plain form to write |
| deliver text that you generated in a chat form, or text with citations, links, placeholders or Markdown | `references/30-residue-and-citation-signs.md` | which leftover must never reach the reader, and how to verify a citation |
| write a commit message, a change summary, a discussion comment or a profile text, or consider a trick that makes text "look human" | `references/40-meta-text-and-weak-signs.md` | which signs apply to text about a change, and which tricks do nothing |
| write Persian text | `references/50-persian.md` | what transfers to Persian and what has no source |

## Procedure

1. Collect the facts before you write: names, dates, numbers, actions and the source of each. Reason: a sign appears at each place where a fact is missing.
2. Write the text by the writing rules below.
3. Load the router rows that match the text. Load `references/50-persian.md` for every Persian text.
4. Check the draft against each loaded reference before you deliver it. Repair every hit by the repair rules below.
5. Deliver the text. Follow it with one list of each claim that you left out or deleted because no fact supported it.

To rewrite an existing text, start at step 3 and treat that text as the draft.

## Writing rules

- **Write the specific fact.** Write what the person did, with its date, and not that the person is "a pivotal figure". When you have no fact, leave the sentence out.
- **Use "is" and "has", and the plain verb.** Write "used", not "utilized". `references/20-language-and-style-signs.md` lists the forms.
- **Name the actor and the source.** Write who said it and where. Never attribute a view to "experts", "observers" or "several sources".
- **End the sentence at the fact.** Add no trailing phrase that comments on significance, impact or recognition.
- **State a claim directly.** Contrast it with another position only when a named source holds that position.
- **Write the real count.** Two items stay two, and four stay four. Never round a list to three.
- **End at the last fact.** Write no closing summary, no outlook paragraph and no "despite these challenges" paragraph.
- **Write for the reader, not for the requester.** The delivered text holds no greeting, no offer of more help, no note about your sources or your knowledge, and no blank for someone to fill.
- **Use the target's format.** Match its heading case, heading levels, quotation marks and markup. Use bold text, lists and emoji only where the target's own style defines them.
- **Let the content set the sentence length.** Write no fixed length band. Reason: the source records a strict 8 to 20 word range as a sign of mid-2026 models.
- **Use each punctuation mark where the target's style uses it.** Neither spread a mark through the text nor ban it. Reason: the source records em dash overuse as a sign, and the total absence of em dashes as a later one.
- **Cite only a source that you opened in this task.** Give its real URL with no tracking parameter, the page number for a book and the real access date. Mark a claim `unsourced` when you have no source.
- **In a text about a change, state what changed and why.** Add no assurance of quality or compliance, and no list of what you left unchanged.

## Repair rules

- **Replace the sign with the specific fact it hides.** When no such fact exists in the given material or in a source you opened in this task, delete the sentence. Never invent a fact, a number, a source or a quotation to fill the gap.
- **Never replace a listed word with a synonym.** Reason: the sentence keeps its empty claim, and the source states that the overuse of a word does not extend to its synonyms.
- **Never suppress a sign mechanically across a text.** Do not delete every em dash, every bold span or every three-item list. Repair the instances that the references mark.
- **Never add an error, slang or a forced casual tone to look human.** Reason: `references/40-meta-text-and-weak-signs.md` lists these as indicators that prove nothing, and they damage the text.
- **Repair the defect, not the trace.** A sign can point to an unverified claim, a fabricated citation or missing content. Verify the claim, or mark it `unsourced`.
- **Verify every citation you keep.** Open the link, resolve the DOI and check the ISBN checksum. Mark a citation that you cannot verify as `unverified`. Never repair a citation by guessing its target.
- **Leave quotations, code, names, numbers and legal or contract wording unchanged.**

## Disclosure boundary

This skill decides writing style only. It grants no authority to deny AI involvement to a
person who asks, to remove a required AI disclosure, or to pass a rule of the place where the
text is published. When such a rule applies, name it to the user and follow it.

## Freshness

The word lists carry model eras, and the source page changes. When a task depends on the
signs of a model released after 2026-12-07, fetch the page again and record the new date
beside each value that you update. Use the raw wikitext endpoint
`https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&action=raw`.

## Stop

- Finish when the draft has no hit in the loaded references and each omitted or deleted claim is listed.
- Stop and ask when the text needs a fact that the given material and the opened sources do not contain, and the user marked that claim as required.
- Stop and report when the task is an authorship verdict or conflicts with the disclosure boundary.
