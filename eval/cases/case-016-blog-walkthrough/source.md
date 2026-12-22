This week [AgentTacho](https://agenttacho.dev), my small incubating macOS menu bar app for tracking agent usage, got a feature that refreshes its numbers whenever I open its menu.
Before the merge, agents reviewed it at every stage: three rounds on the spec, three on the plan, two correctness checks during implementation, and a final code review by five specialized review agents plus CodeRabbit and Codex.
Not one of those reviewers was a human.
They reported 100% spec compliance, and all 978 tests passed.
Then I opened the menu twice, and the second time nothing refreshed.

## The second opening

The walkthrough, the hands-on step at the end of my pipeline, had me open the menu, wait a minute, and open it again, while the agent watched the app's log.
The first opening refreshed the numbers, the second did nothing.
With that log in front of it, the agent found the cause within minutes.
The refresh was tied to the moment the menu is first built, and the app keeps the menu around after that, so the trigger never fired again.
A second trigger fixed it, and the next two openings gave two refreshes.

So why did no reviewer catch it?
The review agents read the code, and the code was correct line by line; the flaw only shows when someone clicks the menu.
No reviewer can click anything.
The agents that built the feature had seen that limit coming, though.
Before any code existed, the implementation plan said about this trigger: "The walkthrough verifies that it fires on every opening."
The implementing agent listed it again in its final report, among the things it couldn't check by hand.
They didn't know about the bug, but they knew where their checking ended, and they handed exactly that question to me.

Agent reviews never catch everything, and the only way I really learn to trust what my agents build is to try it myself.

## Trust is the actual product

Working with coding agents means building trust slowly, in the agents and in the tooling around them.
Every feature that ships without surprises adds a little to it, and a single bad surprise can wipe out weeks of it.
Addy Osmani put it well in his piece on [agentic code review](https://addyosmani.com/blog/agentic-code-review/).
The hard part of engineering, he writes, "moved from writing code to deciding whether to trust it."
He also warns about "borrowed confidence", the comfort you get when one model approves what another model wrote.

Agent reviews give me exactly that borrowed kind.
They read the code against the spec, and they're good at it, but they never use the feature the way a person does.
Without trying it, all I have left is hope, plus whatever trust I've built up so far.
I made a similar point about knowledge in [Know Your Limits](/know-your-limits/): trust in AI output should rest on something you can check yourself.

So in my spec-driven setup, the last step before a merge is a guided walkthrough.
The agents drive almost everything up to that point, and I've written a whole series about [running them unsupervised](/the-flock/).
The walkthrough sits at the very end of that pipeline because it's the one step that needs a human.
