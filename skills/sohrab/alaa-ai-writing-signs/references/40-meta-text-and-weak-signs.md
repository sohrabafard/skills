# Meta-text signs and weak indicators

Source: English Wikipedia, `Wikipedia:Signs of AI writing`, sections *Comment-specific
indicators*, *Edit summaries*, *Miscellaneous*, *Signs of human writing* and *Ineffective
indicators*, fetched 2026-12-07.

The source describes Wikipedia edit summaries, talk-page comments, draft submissions and
user pages. This skill applies the same signs to a commit message, a pull-request or change
description, a review comment and a profile text. That mapping is this skill's decision, not
a statement in the source. Write none of the patterns below.

## Text that describes a change

| Sign | Phrases or forms to check | Repair |
|---|---|---|
| Rigid first-person summary formula | "I revised the content to provide ...", older forms with emoji, list formatting or Markdown | State what changed and why, in the project's own summary convention |
| Assurance of compliance with policy | ensured that ... adheres to, refined, enhanced, enriched, streamlined, improved, in compliance with, complies with, guidelines / style / standards, revised, verifiability, neutrality, neutral tone, encyclopedic tone, clarity, flow | Delete the assurance. Name the concrete change |
| Statement about what was not changed | preserved, preserving, retained, retaining, avoided, avoiding, ensured, ensuring, aimed to, aiming to | Delete, unless a reviewer asked about that exact item |
| Emphasis that the content has sources | added sourced / verified information, content or section; added coverage, citations or references; improved attribution; with independent / secondary / third-party / peer-reviewed sources | Name the source that was added and the claim it supports |
| Itemized parameter names, template names and raw markup | A list of field names with their brackets and equals signs | Summarize the effect. The diff shows the fields |
| Statement that the change answers the reviewer | A sentence that the edits were made to address the feedback | Name the feedback item and the change that answers it |
| Submission statement | A paragraph for the reviewer that explains why the text deserves acceptance | Delete |

## Discussion comments

| Sign | Repair |
|---|---|
| A policy or guideline that is misquoted, or a shortcut or rule name that does not exist | Open the rule and quote it, or remove the reference |
| A long comment split into titled sections | Write the points as plain paragraphs |
| A claim of human effort offered as a defence ("I put real effort into this", "these are my own thoughts") | Answer the technical point |
| A request that the critics say exactly what to improve, after they already did | Act on the stated points |
| Dismissal of a concern as speculation, with a demand for "concrete" evidence | Answer the concern |
| Redirection to "let's focus on improving the content" | Answer the concern |
| Customer-service register: "carefully reviewed", an apology for any inconvenience that the author "may have" caused | State what was checked and what was found |

## Other meta signs

| Sign | What to do |
|---|---|
| Sudden shift in one author's writing style | When you write in a person's name, read that person's earlier text and match its vocabulary, formatting habits and level of formality. The source treats a shift away from text that predates November 2022 as a sign |
| Canned profile page | Write none of these: headings such as "Welcome To My User Page!", "About Me", "My Interests", "Let's Connect!", with emoji, bold text and bold-header lists |
| A review or status marker placed by the author in advance | Never set a marker that a reviewer owns. The source example is a draft that arrives already marked as declined, with no reviewer reason |
| Many small unrelated rewrites in quick succession | Make one change for one stated reason. The source ties this to permission gaming: benign-looking volume that raises an account's access level |
| Differences between models | Check your draft against the whole catalog, whatever model you are. The source reports that ChatGPT and Grok emphasize broader context more and write longer than Gemini and Claude |
| Bias in content | Verify claims about a less widely documented place, person or language against a source. The source notes bias from training data, with errors in less widely used languages |

## Tricks that do nothing

Never change a text in the direction of a row below to make it "look human". The source
lists each indicator as ineffective, so the change removes no sign and can damage the text.

| Indicator | Why the source rejects it | Consequence for your text |
|---|---|
| Perfect grammar | Many authors are skilled or professional writers | Write correct grammar. Add no deliberate error |
| A mix of casual and formal register, or "clinical" with "emotional" language | It fits a technical person writing casually, a young author, or several authors of one page | Keep one register that fits the document |
| "Bland" or "robotic" prose | LLM output has specific traits. It is positive and verbose by default, not bland | Add no decoration to plain text |
| "Fancy", academic or formal prose | The overuse concerns specific words, not formality | Keep the formality that the document needs |
| Transition words alone | Only a few are overused, and style guides accept them | Use a transition where the logic needs it |
| Content with no sources | Unsourced human text predates LLMs, and current chatbots add citations | Removal of citations hides nothing. Cite what you opened |
| Strange markup with no pattern, such as misplaced HTML tags | It points to a browser extension or a translation tool | Write correct markup |
| Correct markup | A visual editor or a preview produces it | Write correct markup |
