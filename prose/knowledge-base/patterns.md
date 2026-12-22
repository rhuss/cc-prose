# Pattern Catalog

The one list of AI writing patterns in this plugin. The humanizer, the content-generator and the pre-validator read it at runtime. The goal is text that is pleasant to read and free of typical AI idioms. Hiding the origin of a text is not a goal.

Each entry says what to detect, what to keep although it looks similar, how to fix it, and what to do when writing new text. A `strong` pattern is worth fixing wherever it occurs. A `weak alone` pattern is a reason to act only when it hurts the passage or stands next to other patterns. Quoted phrases under Detect are examples, not a complete list. Read **Keep** before you change anything.

The patterns are based on [humanizer 5.0.2](upstream/humanizer-SKILL.md) (MIT, see [LICENSE](upstream/LICENSE)). "Upstream" gives the pattern numbers there. "Differs from upstream" marks a deliberate house rule that a sync must not undo.

## Protect

These rules take precedence over every pattern and every voice setting.

- **Quotations:** Copy them exactly, including their punctuation and any dash in them. Do not drop, shorten or paraphrase them. That includes phrases the writer put in quotation marks for effect: if the sentence around one matches a pattern, rewrite the sentence and keep the phrase. No pattern applies inside a quotation. Leave titles, proper names and phrases under discussion alone, except for their dashes (see `dashes`).
- **Facts:** Keep names, numbers, dates, counts, rankings, ties, comparisons, limits, citations and attributions. Keep the difference between cause and correlation, plan and promise, attempt and result.
- **Certainty:** Keep the writer's conclusions at their original strength, also when you disagree. Keep every stated doubt about a fact. Raise objections only in a review.
- **Actions:** Keep requests, deadlines, conditions, exceptions and warnings.
- **Nothing invented:** Do not add facts, examples, numbers, benefits, events or experiences. If a passage lacks detail, simplify it or ask. Add a fact only when the user asks for one. Spelling out what the text already implies is fine, for example the deadline that follows from an arrival time and a notice period.
- **Code and data:** Do not touch code, commands, paths, URLs, link targets, metadata and data.
- **Writing samples:** Use a sample for style only. The people, events, opinions, numbers and experiences in it belong to another text. Do not carry them over.
- **Differs from upstream:** Upstream lets the editor add a fact known to be true, and leaves dashes in titles alone. Both are excluded here on purpose.

When generating, the user's request and the supplied material take the place of the source text. Established knowledge about the topic is fine there. Made-up specifics are not: no invented figures, names, quotations, sources, events or experiences.

## Voice basis

First person, opinions, reactions, humor and emotion need a basis. Any one of these is enough:

- **An explicit voice profile:** the user names it in the request, or the project configures a concrete voice. `voice: auto` is not concrete.
- **A writing sample** from the user.
- **A request** from the user, for example "write it from my point of view".
- **The source** already has them. Then keep them at about the same level. A few uses of "I" are no reason to add more.

"We" and "let's" count as first person. Without a basis, follow the source and its genre. Plain, neutral prose is fine.

A voice chosen by auto-detection is not a basis. It sets formality and rhythm only: choice of words, contractions, sentence length and its variation, paragraph length. Ignore every other setting, including first person, opinions, humor, emotion, personal experience, confidence, directness, specificity, opening style, self-correction and signature phrases.

A writing sample overrides the patterns below, except `dashes`. A voice profile, including its signature phrases, does not override them. Neither overrides Protect or the project's stoplist.

## Severity

For check reports:

| Severity | Applies to |
|---|---|
| CRITICAL | `chatbot-residue`, `knowledge-limits`, and every stoplist word outside quotations, titles, names, code and link targets |
| HIGH | every other `strong` pattern |
| MEDIUM | a `weak alone` pattern with at least one other pattern in the same paragraph, and `ai-vocabulary` with three or more different words of the entry in one paragraph |
| LOW | a `weak alone` pattern that is alone in its paragraph |

A passage counts once, for the entry that matches it best.

## Not reliable on their own

None of these shows by itself that a text is AI-written. Do not report one that matches no entry. A `weak alone` match with no other pattern in its paragraph is reported as LOW at most:

- Perfect grammar and a consistent style. Many writers are professionals or have an editor.
- A mix of casual and formal registers.
- Dry or plain prose without a specific pattern.
- Formal or academic words that are not listed under `ai-vocabulary`.
- A greeting or sign-off in a letter, message or comment.
- One common transition word, such as "however" or "moreover".
- Curly quotation marks. Most editors insert them automatically.
- One short emphatic sentence.
- "Honestly" or "look" in the middle of a sentence.
- Claims without a source.
- Clean, complex formatting.
- A watched phrase inside a quotation, title or name, or as the subject of discussion.

## Human writing signals

These point to a person. Leave them alone when editing, and do not fake them. Only an explicit profile that asks for self-correction markers may add a few:

- **Specific, odd detail** that is hard to make up, like "the lawyer who used to work upstairs from my dentist".
- **Mixed feelings** and tension that stays unresolved.
- **Dated references:** slang, memes and in-jokes of a certain year or group.
- **Editorial choices** in the first person that the writer can defend.
- **Varied sentence length** that follows the thought.
- **Real asides,** parentheses and self-corrections.
- **Age:** a text from before the end of November 2022 is almost certainly not AI-written.

## A. Staging instead of stating

### not-x-but-y: Not X but Y

- **Group:** A
- **Upstream:** 1
- **Strength:** strong
- **Differs from upstream:** The test is stricter. The negative half stays only when it corrects something that was stated or that the reader is likely to assume. That it says something is not enough.
- **Detect:** "It's not just X, it's Y", "not only X but Y", "less X, more Y", "rather than simply X". A denial in one sentence with the correction in the next. A clipped denial at the end, such as "no guessing".
- **Keep:** A correction of something that was stated, or of what the reader is likely to assume.
  - "We didn't lose the backups. We lost the encryption keys."
- **Fix:** Drop the negative half and state the claim directly. If the negative half holds a fact, give that fact its own statement.
  - Before: It's not just a faster build tool. It's a workflow upgrade that saves hours every week.
  - After: The new build tool is faster and saves hours every week.
- **When generating:** Say what is the case. Deny only what the reader is likely to assume.

### one-line-closers: One-line closers and dramatic fragments

- **Group:** A
- **Upstream:** 2
- **Strength:** strong
- **Differs from upstream:** Invented scenes belong to `generic-scene`.
- **Detect:** A last sentence that repeats the paragraph as a verdict: "That's the real win", "Let that sink in", "This matters because...", a closing "Overall" or "Ultimately". One event drawn out into a string of tiny sentences with a payoff at the end.
- **Keep:** A consequence the reader could not infer, a change of mind, and fragments that carry the writer's own feeling or rhythm. One short sentence for emphasis is fine.
- **Fix:** Cut the verdict and stop there. Do not write another moral in its place. Join drawn-out fragments into a normal sentence.
  - Before: We cut cold starts in half. No hacks. No workarounds. That's the real win.
  - After: We cut cold starts in half without hacks or workarounds.
- **When generating:** End a paragraph on its last fact or thought.

### deep-sayings: Sayings that sound deep

- **Group:** A
- **Upstream:** 3
- **Strength:** strong
- **Detect:** "At its core", "what really matters", "the real question is", "the deeper issue", "fundamentally". Formulas like "X is the Y of Z", "the currency of", "the language of", "X becomes a trap".
- **Keep:** A metaphor that makes an unfamiliar idea easier to understand.
- **Fix:** Say the ordinary claim behind it.
  - Before: Trust is the currency of remote work. At its core, it's about keeping commitments across time zones.
  - After: Remote teams depend on people keeping commitments across time zones.
- **When generating:** Write the concrete claim, not a sentence that would fit on a poster.

### staged-run-up: Staged run-up before the point

- **Group:** A
- **Upstream:** 4
- **Strength:** strong
- **Differs from upstream:** The fillers from "Here's the twist" to "The bottom line is" are added here. Fake-candid openers belong to `hook-openers`.
- **Detect:** An announcement of the next sentence: "I'm thrilled to announce", "Let's dive in", "Here's what you need to know", "The part nobody tells you about", "Here's the twist", "Here's the kicker", "Here's why that matters", "Let me be clear", "The reality is that", "The bottom line is".
- **Keep:** A real comparison ("the slowest step"), a literal part of a whole, a warning the reader needs.
- **Fix:** Cut the announcement and state the point. Replace a vague "the part" by the thing itself.
  - Before: Here's what you need to know. Sharing a build folder saves space. The part nobody tells you about? One checkout can run another checkout's code.
  - After: Sharing a build folder saves space, but one checkout can run another checkout's code.
- **When generating:** Start with the point.

### arguing-with-no-one: Arguing with no one

- **Group:** A
- **Upstream:** 5
- **Strength:** strong
- **Detect:** An objection or alternative that nobody raised: "I'm not saying", "don't get me wrong", "some might say", "a tempting approach would be".
- **Keep:** A tradeoff the reader faces, a rejected option in a design note, a real objection with its answer.
- **Fix:** Cut the imagined objection and keep the claim.
  - Before: I'm not saying documentation doesn't matter. The issue is whether the agent can use the instruction when it acts.
  - After: The issue is whether the agent can use the instruction when it acts.
- **When generating:** Answer only objections that the reader is likely to have.

## B. Rhythm by rule

### forced-triads: Forced triads

- **Group:** B
- **Upstream:** 6
- **Strength:** strong
- **Differs from upstream:** Triads are also counted across the whole text. The fix never adds an item.
- **Detect:** Three items where one or two carry the meaning. Also count the groups of three in the whole text: more than two or three in a short piece is a pattern, even if each one reads fine. The same three-step move in every paragraph counts too.
- **Keep:** Three real items, with their order and weight.
- **Fix:** Cut items that only make the list sound complete. If all items are real but the triads pile up, keep every item and change the form: join two of them, or give one its own sentence.
  - Before: The workshop offers connection, collaboration, and community. Each person brings a draft and reads a partner's work.
  - After: At the workshop, each person brings a draft and reads a partner's work.
- **When generating:** List as many items as there are. Check the whole text for lists of three at the end.

### repeated-openings: Repeated sentence openings

- **Group:** B
- **Upstream:** 7
- **Strength:** strong
- **Detect:** Several sentences in a row that start with the same subject for no reason. Paragraphs that go through the same moves in the same order.
- **Keep:** A deliberate rhythm, such as "She came. She saw. She conquered."
- **Fix:** Join the sentences or begin with the action.
  - Before: We checked the logs. We checked the config. We restarted the worker.
  - After: We checked the logs and config, then restarted the worker.
- **When generating:** Let the order of the thought decide how a sentence starts.

### dashes: Em and en dashes

- **Group:** B
- **Upstream:** 8
- **Strength:** strong
- **Differs from upstream:** Upstream treats dashes as weak alone and keeps them in ranges and scores. Here they are banned in all output.
- **Detect:** Every em dash (—) and en dash (–), and double hyphens or spaced hyphens used in their place. Ranges and scores count too.
- **Keep:** Dashes inside quotations, code, commands, paths and link targets, and normal hyphens. A writing sample or voice profile with dashes does not lift the ban.
- **Fix:** Use a period, a comma, a colon or parentheses, or say the relationship in words. In a name or title, use a hyphen or a colon. Write ranges and scores with "to": "7 to 2", "pages 12 to 18". Search the finished text for both characters.
  - Before: The rollout — delayed twice already — starts Monday — assuming QA signs off.
  - After: The rollout, already delayed twice, starts Monday if QA signs off.
- **When generating:** Never write one.

### stacked-qualifiers: Stacked qualifiers

- **Group:** B
- **Upstream:** 9
- **Strength:** weak alone
- **Detect:** Two or more hedges for one doubt: "could potentially", "might arguably", "it could possibly be argued that".
- **Keep:** The actual degree of doubt, scope limits, safety notices, legal conditions. A single "perhaps" or "tends to" is often precise.
- **Fix:** Leave one hedge that matches the doubt.
  - Before: It could potentially be argued that the survey might suggest returns are rising.
  - After: The survey suggests returns may be rising.
- **When generating:** Hedge once, and only where there is real doubt.

### hyphenated-pairs: Hyphenated pairs everywhere

- **Group:** B
- **Upstream:** 10
- **Strength:** weak alone
- **Detect:** Compounds that keep their hyphen after the noun: "the report is high-quality", "the team is cross-functional".
- **Keep:** Hyphens before the noun ("a high-quality report"), compounds that always need one, and the writer's style guide.
- **Fix:** Drop the hyphen after the noun, or use a simpler word.
  - Before: The process is well-documented.
  - After: The process is well documented.
- **When generating:** Hyphenate before the noun only, and avoid rows of compound adjectives.

### passive-voice: Passive voice and missing subjects

- **Group:** B
- **Upstream:** 11
- **Strength:** weak alone
- **Detect:** Sentences that hide who acts although it matters. Fragments without a subject, such as "No configuration needed", in running prose.
- **Keep:** The passive when the actor is unknown or unimportant, and short labels in an interface.
- **Fix:** Name the actor if the text says who it is. Do not guess.
  - Before: An error was made on our end and you were charged twice. A refund was issued today.
  - After: We made an error and charged you twice. We issued a refund today.
- **When generating:** Say who does what.

## C. Inflation and borrowed authority

### ai-vocabulary: Overused AI words

- **Group:** C
- **Upstream:** 12
- **Strength:** weak alone
- **Differs from upstream:** The word list is longer, and three or more different words in one paragraph count as MEDIUM.
- **Detect:** These words, above all several of them together: additionally, align with, comprehensive, crucial, delve, emphasize, enduring, enhance, facilitate, foster, garner, harness, highlight (verb), interplay, intricate, key (adjective), landscape (figurative), leverage, meaningful, meticulous, paramount, pivotal, quietly, robust, showcase, tapestry, testament, underscore, utilize, valuable, vibrant.
- **Keep:** A precise technical term, a literal use ("I turned the key quietly"), a word the writer likes.
- **Fix:** Use the plain word, or cut the empty praise.
  - Before: Additionally, the widespread adoption of pasta is an enduring testament to Italian influence on the Somali culinary landscape.
  - After: Pasta is widespread in Somali cooking, which shows the Italian influence.
- **When generating:** Use the plain word: "use", "help", "show", "important".

### inflated-significance: Inflated significance

- **Group:** C
- **Upstream:** 13
- **Strength:** strong
- **Differs from upstream:** Imagined scenes and reactions belong to `generic-scene`.
- **Detect:** An ordinary event as a milestone or part of a sweeping trend: "marks a pivotal moment", "sets the stage for", "reflects a broader movement", "in today's evolving landscape", "left an indelible mark". Stock sections on challenges and future prospects ("Despite these challenges..."), and automatic optimism ("the future looks bright").
- **Keep:** Real plans, awards and results, and the writer's own judgment.
- **Fix:** State what happened and stop. Keep the facts inside a stock section and cut its frame.
  - Before: The institute was established in 1989, marking a pivotal moment in the evolution of regional statistics.
  - After: The institute was established in 1989.
- **When generating:** Give the fact and let the reader judge its weight. No outlook section unless there is a real plan to report.

### vague-connection: Vague connection or association

- **Group:** C
- **Upstream:** 14
- **Strength:** strong
- **Differs from upstream:** The relationship is named only when the text itself says what it is.
- **Detect:** "Associated with", "connected to", "linked to" where the text elsewhere states the actual relationship.
- **Keep:** The general wording when the text says no more than that. An association in a study can be the exact finding.
- **Fix:** Name the relationship that the text gives.
  - Before: He was associated with Acme Corp, which he co-founded in 2021.
  - After: He co-founded Acme Corp in 2021.
- **When generating:** Name the relationship if the material gives it. Otherwise ask or stay general.

### shallow-ing: Shallow -ing phrases

- **Group:** C
- **Upstream:** 15
- **Strength:** strong
- **Detect:** A comment attached to a fact: "highlighting...", "underscoring...", "reflecting...", "symbolizing...", "ensuring...", "showcasing...", "contributing to...".
- **Keep:** An actual consequence or purpose, and an interpretation that the text attributes to someone.
- **Fix:** Cut the comment. If it holds a fact, make that fact a sentence.
  - Before: Revenue grew 18% in Q3, underscoring strong execution and reflecting growing demand.
  - After: Revenue grew 18% in Q3.
- **When generating:** End the sentence at the fact.

### sales-language: Sales language

- **Group:** C
- **Upstream:** 16
- **Strength:** strong
- **Detect:** "Breathtaking", "stunning", "nestled in the heart of", "groundbreaking", "renowned", "must-visit", "seamless", "game-changer", "empowers you to", "rich cultural heritage".
- **Keep:** The enthusiasm, offer and call to action of a real pitch.
- **Fix:** Say what the reader gets, using only what the text says.
  - Before: Nestled in the heart of downtown, our boutique hotel offers breathtaking skyline views and an unmatched guest experience.
  - After: Our boutique hotel is downtown and has skyline views.
- **When generating:** Describe the thing and leave the praise to the reader.

### borrowed-authority: Borrowed authority

- **Group:** C
- **Upstream:** 17
- **Strength:** strong
- **Differs from upstream:** A source is named only when the text itself gives it.
- **Detect:** "Experts say", "industry reports", "observers have noted", "some critics argue" without a source. A list of media outlets or follower counts in place of an argument.
- **Keep:** Attributions to a named source, and publications and audience figures in a biography or credit.
- **Fix:** Cut the appeal when the text supports the claim without it. If the claim rests on the appeal alone, cut both when nothing is lost, or keep both in plain words. Do not make up a source.
  - Before: Industry experts say long forms hurt conversion. In our test, 7 of 10 users dropped off at step three.
  - After: In our test, 7 of 10 users dropped off at step three of the form.
- **When generating:** Name a real source, or make the claim without an appeal to authority.

### avoiding-is: Avoiding is, are and has

- **Group:** C
- **Upstream:** 18
- **Strength:** strong
- **Detect:** "Serves as", "stands as", "functions as", "represents a", "boasts", "features" where "is" or "has" says the same.
- **Keep:** Verbs that express a temporary role, a service or an action.
- **Fix:** Use the simple verb.
  - Before: The CLI serves as the main interface and features built-in retries.
  - After: The CLI is the main interface and has built-in retries.
- **When generating:** Write "is" and "has".

### generic-scene: Generic scene after a fact or number

- **Group:** C
- **Upstream:** 2, 13
- **Strength:** weak alone
- **Differs from upstream:** Upstream cuts these scenes. Here a scene may stay if it shows what the number means.
- **Detect:** An imagined moment or a stranger's reaction that dramatizes a result: "you feel it on a busy Monday when every second counts".
- **Keep:** An experience the writer recounts, and a scene that tells the reader what the number means in practice.
- **Fix:** Cut a scene that says nothing about the number. If it carries a point, reduce it to that point in plain words. Do not write a new scene.
  - Before: The export now takes 11 minutes instead of 14. That's the kind of change you feel on a Tuesday afternoon.
  - After: The export now takes 11 minutes instead of 14.
- **When generating:** Give the number and what it changes for the reader, without a made-up scene.

## D. Formatting by rule

### decorative-bold: Bold as decoration

- **Group:** D
- **Upstream:** 19
- **Strength:** strong
- **Detect:** Bold on every noun or term. Lists whose bold labels only repeat the item.
- **Keep:** Definitions a newcomer needs, steps, warnings, and labels that help to compare options.
- **Fix:** Remove the bold. Turn a list with empty labels into prose.
  - Before: - \*\*Search:\*\* Search now checks invoice numbers. - \*\*Exports:\*\* Exports now include refunds.
  - After: Search now checks invoice numbers, and exports include refunds.
- **When generating:** Use bold for the few things a skimming reader must not miss.

### decorative-headings: Decorative headings

- **Group:** D
- **Upstream:** 20
- **Strength:** strong
- **Detect:** Title Case In Headings, emojis in front of headings or list items, ornamental dividers, a title that is repeated as the first heading.
- **Keep:** The heading style of the publication, and symbols that show a status or belong to the writer's voice.
- **Fix:** Write a heading in sentence case that tells the reader what follows.
  - Before: 🚀 All Six Options, On One Screen
  - After: All six options on one screen
- **When generating:** Use headings for finding things, in sentence case unless the style guide says otherwise.

### curly-quotes: Curly quotation marks

- **Group:** D
- **Upstream:** 21
- **Strength:** weak alone
- **Detect:** Curly quotation marks and apostrophes where the target format uses straight ones.
- **Keep:** Direct quotations, including their marks, and the marks of the target format.
- **Fix:** Use the marks of the target format in the writer's own text. Without a known format, leave the marks as they are.
- **When generating:** Use straight marks unless the format asks for curly ones.

## E. Leftovers from the chat and the draft

### chatbot-residue: Chatbot residue

- **Group:** E
- **Upstream:** 22
- **Strength:** strong
- **Detect:** What an assistant says around its answer: "Great question!", "Certainly!", "You're absolutely right", "Here is an overview of", "I hope this helps", "Let me know if you'd like more detail", "Want me to go deeper?"
- **Keep:** Real requests and courtesies in a message: "Let me know by noon if you can cover the shift."
- **Fix:** Cut the wrapper and keep the content.
  - Before: Great question! Here's a summary. They moved the deadline to Thursday. Let me know if you'd like a deeper dive.
  - After: They moved the deadline to Thursday.
- **When generating:** Write only the text itself.

### knowledge-limits: Knowledge-limit disclaimers and guesses

- **Group:** E
- **Upstream:** 23
- **Strength:** strong
- **Detect:** Remarks about training data or a search: "as of my last update", "based on available information", "while specific details are limited". A guess that fills the gap: "suggesting she keeps a low profile", "he likely grew up in".
- **Keep:** An as-of date, a gap in the record or a limit of the sources that affects how to read the text. Doubt about a fact is protected.
- **Fix:** Cut the remark and the guess. If the gap matters, name it plainly.
  - Before: Information about her early life is not publicly available, suggesting she prefers to maintain a low profile.
  - After: The sources say nothing about her early life.
- **When generating:** Leave out what you do not know, or tell the user separately. Do not guess.

### repeated-heading: A heading repeated in the first sentence

- **Group:** E
- **Upstream:** 24
- **Strength:** strong
- **Detect:** A first sentence that only says the heading again, such as "Speed matters." under "Performance".
- **Keep:** A first sentence that tells the reader more than the heading.
- **Fix:** Cut the sentence and start with the content.
  - Before: (under the heading "Uptime") Uptime is critical. We promise 99.9% uptime per 30-day month.
  - After: We promise 99.9% uptime per 30-day month.
- **When generating:** Start a section with its first real statement.

### writing-about-document: Writing about the document instead of its subject

- **Group:** E
- **Upstream:** 25
- **Strength:** weak alone
- **Detect:** Remarks about drafting, sources or layout that do not help the reader: "the table below compares", "this section covers", "this function was added to replace the previous approach".
- **Keep:** Origin of data, methods, reading conventions, and changes in release notes, migration guides and design decisions.
- **Fix:** Describe the subject as it is now.
  - Before: The figures in the table below are drawn from vendors' published prices. A blank indicates an unpublished price. The figures were checked in June.
  - After: The figures are vendors' published prices, checked in June. A blank means that the price is unpublished.
- **When generating:** Write about the subject. Mention the document only when the reader needs it to find something.

## F. Writing for the wrong reader

### re-explaining: Re-explaining what the reader knows

- **Group:** F
- **Upstream:** 26
- **Strength:** strong
- **Detect:** A reply that opens with background the reader supplied or reasoning they already accepted. An explanation far below the level of the audience.
- **Keep:** Evidence the reader asked for, facts that could change their mind, the next step. A standalone article needs more context than a reply. If the audience is unclear, leave the context in.
- **Fix:** Put the answer first and cut what the reader already has.
  - Before: As you know, we agreed that we need 99% of requests under 400 ms. The results are in. Across 41,228 requests, 99.4% finished under 400 ms. So yes, we can ship today.
  - After: Yes, we can ship today. Across 41,228 requests, 99.4% finished under 400 ms, above our 99% target.
- **When generating:** Decide what the reader already knows and start after that.

## L. Local patterns

These are maintained here. Upstream names the openers of `hook-openers` under its pattern 4. The others have no counterpart there.

### hook-openers: Conversational hook openers

- **Group:** L
- **Upstream:** local
- **Strength:** strong
- **Detect:** A fake-candid pause before an ordinary point: "Honestly?", "Look,", "Here's the thing", "The thing is", "Let's be honest", "Real talk". A one-word question that the writer answers at once.
- **Keep:** "Honestly" or "look" as ordinary speech inside a sentence, and a question the text really explores.
- **Fix:** Cut the hook and say the thing.
  - Before: Is it worth the price? Honestly? It depends on how often you'll use it.
  - After: Whether it's worth the price depends on how often you'll use it.
- **When generating:** Open with the content, not with a show of honesty.

### fake-temporal-anchors: Fake temporal anchors

- **Group:** L
- **Upstream:** local
- **Strength:** strong
- **Detect:** A vague time reference that suggests an experience but leads to no event, place or outcome: "Recently I was thinking about", "Over the weekend I reflected on", "The other day".
- **Keep:** A time reference tied to something that happened: "Last Tuesday's deploy broke staging for two hours."
- **Fix:** Cut the time reference and state the thought.
  - Before: Last week, I was reflecting on how much the developer experience has improved.
  - After: The developer experience has improved a lot.
- **When generating:** Give a time only for an event that the material contains.

### filler-phrases: Filler phrases

- **Group:** L
- **Upstream:** local
- **Strength:** weak alone
- **Detect:** Long forms of short words: "in order to" (to), "due to the fact that" (because), "at this point in time" (now), "in the event that" (if), "has the ability to" (can), "it is important to note that" (nothing), "at the end of the day" (nothing).
- **Keep:** Set wording in contracts and standards.
- **Fix:** Use the short word given in parentheses, or nothing.
  - Before: Due to the fact that it was raining, the match has been moved.
  - After: Because it was raining, the match has been moved.
- **When generating:** Use the short word.

### synonym-cycling: Synonym cycling

- **Group:** L
- **Upstream:** local
- **Strength:** weak alone
- **Detect:** Changing names for the same thing: the protagonist, the main character, the central figure, the hero.
- **Keep:** Different words for different things, and a pronoun where the reference is clear.
- **Fix:** Pick one term and repeat it, or join the sentences.
  - Before: The protagonist faces many challenges. The main character must overcome obstacles. The hero returns home.
  - After: The protagonist faces many challenges, must overcome obstacles, and returns home.
- **When generating:** One term for one thing.

### false-ranges: False ranges

- **Group:** L
- **Upstream:** local
- **Strength:** weak alone
- **Detect:** "From X to Y" where X and Y are not on one scale: "from the Big Bang to the dance of dark matter".
- **Keep:** Real ranges of time, size, place or degree.
- **Fix:** List the topics.
  - Before: The book takes us from the birth of stars to the enigmatic dance of dark matter.
  - After: The book covers the birth of stars and dark matter.
- **When generating:** Use "from X to Y" only for a real scale.
