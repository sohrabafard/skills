# Persian text

## What the sources contain

- Persian Wikipedia had no page equivalent to `Wikipedia:Signs of AI writing` on 2026-12-07. The Wikidata item for the English page listed no Persian sitelink, and a search of the Persian project namespace found no sign catalog.
- The Persian page `ویکی‌پدیا:ویکی‌پروژه ابزارهای هوش مصنوعی/راهنما` holds one review prompt. It asks for specific evidence of each sign and names four kinds: fabricated references, cliche phrases, unsupported claims and checkable inconsistencies. It states that a writing style alone is not decisive proof.
- The Persian page `ویکی‌پدیا:حذف محتوای تولیدشده با هوش مصنوعی بدون بررسی موردی` states that an edit made before 2022-11-30 is very unlikely to be AI-generated.
- No source in this skill attests a Persian word list. `NEEDS_CONFIRMATION`: a Persian "AI vocabulary" list with a citable source.

## Rules for Persian text

- **Never avoid or replace a Persian word on the claim that it is AI vocabulary.** Reason: the English lists come from frequency studies of English text, and the source restricts them to the literal listed words. A translated list is an invented fact.
- **Keep out of Persian text every sign that is defined by structure or by a checkable fact.** These transfer without a word list:
  - every row in `references/30-residue-and-citation-signs.md`, including chatbot replies and disclaimers in Persian;
  - the format rows in `references/20-language-and-style-signs.md`, except title case and curly quotation marks, which have no Persian form;
  - the content signs in `references/10-content-signs.md`, judged by what the sentence does, not by its words: a claim of importance with no documented effect, a list of outlets with no reported content, an unnamed group that holds an opinion, a trailing phrase that comments on significance, a "despite the challenges" conclusion;
  - negative parallelism and the rule of three, judged by the construction;
  - the meta-text signs in `references/40-meta-text-and-weak-signs.md`.
- **Leave no English residue inside Persian text.** A Latin-script chatbot phrase, a Markdown token in a non-Markdown target, a `utm_source` parameter or an English heading in title case inside a Persian document is always a defect.
- **Write Persian structure, not translated English structure.** Do not keep English word order in a Persian sentence, and do not write a heading that translates an English catalog heading such as "Challenges and Future Outlook" word for word. This rule is this skill's inference from the source's statement about weaker output in less widely used languages. It is not attested for Persian.
- **Apply the writing rules and the repair rules of `SKILL.md` unchanged.** The repair is the specific fact, in plain Persian.
- **Follow the project's Persian typography for the repair.** This skill decides no Persian punctuation, digit or half-space rule.

## When the user supplies a Persian list

Avoid the phrases in a Persian list that the user gives for the task, and name the user as
its source in your reply. Do not add it to this file without a citable source and a date.
