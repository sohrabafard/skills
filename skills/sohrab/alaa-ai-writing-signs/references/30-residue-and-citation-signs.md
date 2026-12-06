# Residue and citation signs

Source: English Wikipedia, `Wikipedia:Signs of AI writing`, sections *Communication intended
for the user*, *Markup irregularities* and *Citations*, fetched 2026-12-07.

The column **Always a defect** is `yes` when one instance in a delivered text is a defect in
every context. The source calls the chatbot data-structure leak and the wrapped code block
unambiguous. The other `yes` rows are this skill's classification: each one is text that was
written for the chatbot user and not for the reader, or a reference that cannot be correct.
A `no` row is a defect only under the condition that its repair names.

## Text written for the chatbot user

| Sign | Phrases or forms to check | Always a defect | Repair |
|---|---|---|---|
| Collaborative communication, in the text or in a hidden comment | a Wikipedia-style article, I hope this helps, Of course!, Certainly!, You're absolutely right!, Would you like ..., is there anything else, let me know, more detailed breakdown, here is a ..., check / verify / confirm ... before publishing | yes | Delete |
| Advice about how to publish the text | A checklist of what the author "should ideally have" before submission | yes | Delete |
| Knowledge-cutoff statement (2022 to 2023 in the source) | up to my last training update, as of my last knowledge update | yes | Delete, then verify the claim it qualified |
| Refusal or apology | as an AI language model, as a large language model, I cannot offer medical advice, but I can ..., I'm sorry | yes | Delete, then check what content the refusal replaced |
| Phrasal template left unfilled | Bracketed blanks for the author to fill | yes | Fill from a source, or delete the sentence |
| Placeholder date | A date such as the current year followed by `-xx-xx` in a citation field | yes | Replace with the real date |
| Placeholder URL | `INSERT_SOURCE_URL`, `INSERT_WEBSITE_URL_HERE` | yes | Replace with the real URL, or remove the citation and mark the claim unsourced |
| Abrupt cut-off (historical) | A text that stops in the middle of a sentence | no | Ask for the rest. The source notes that a bad copy or a copyright removal causes the same form |

## Disclaimers about sources

| Sign | Period in the source | Phrases to check | Always a defect | Repair |
|---|---|---|---|---|
| Didactic disclaimer | 2023 to 2024 | it is important to note, advice to the reader about safety or about differences between jurisdictions | no | Delete, unless the document's purpose is that advice |
| Statement that information is not available | 2024 to 2025 | while specific details are limited, while specific details are scarce, not widely available, not widely documented, not widely disclosed, in the provided sources, in the available sources, in the search results, based on available information, and a guess about what the missing fact "likely" is | no | Find the fact, or delete the sentence and the guess |
| Corrective framing | Mid-2026 onward. The source reports it as near absent before July 2026 | a claim should be treated as ... rather than ...; the available information does not by itself establish ...; should not be confused with (the source rates this third form as less reliable) | no | State what the source says. Delete the instruction to the reader |

## Markup

Check these rows when the target format is not Markdown, or when the text was pasted from a
chat window.

| Sign | Always a defect | Repair |
|---|---|---|
| Markdown in a non-Markdown target: asterisks for bold, number signs for headings, `---` dividers, `[text](url)` links | no | Convert to the target format |
| The whole text wrapped in a triple-backtick block, often labelled with the target format | yes | Remove the wrapper |
| Chatbot data structure in the text: `contentReference[oaicite:1]` and similar | yes | Delete the token, then find the citation it stood for |
| A link to a category, template, page or file that does not exist | no | Verify the target and correct or remove the link |

## Citations

Before you deliver a citation, check it against each row. Never guess a replacement target.

| Sign | Always a defect | Repair |
|---|---|---|
| Several broken external links in a new text, with no copy in a web archive | no | Open each link. Mark each dead one `unverified`. The source lists innocent causes: paywalled links, links damaged by a script, links cut at the start or end |
| DOI that does not resolve, or ISBN with an invalid checksum | yes | Mark `unverified` and find the real identifier in a catalog |
| DOI that resolves to an unrelated work | yes | Mark `unverified`. Treat the citation as fabricated until the correct work is found |
| Book citation with no page number and no URL | no | Add the page from the book, or mark the claim as needing a page |
| Reference reuse with wrong syntax, the same footnote after every sentence, or the character `↩` beside footnotes | no | Rebuild the footnotes in the target format and verify each one |
| Tracking parameter from a chatbot in a URL: `utm_source=openai`, `utm_source=chatgpt.com`, `utm_source=copilot.com`, `referrer=grok.com` | yes | Remove the parameter, then verify that the page supports the claim. The parameter shows where the link came from, not that the page was read |
| Source defined in the reference list and never cited, or a named reference that is never defined | no | Cite it where it supports a claim, or remove it |
| Access date far older than the date of the edit | no | Open the source again and set the real access date |
