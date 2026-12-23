This week [AgentTacho](https://agenttacho.dev), my small incubating macOS menu bar app for tracking agent usage, got a feature that refreshes its numbers whenever I open its menu.
Before the merge, agents reviewed it at every stage: three rounds on the spec, three on the plan, two correctness checks during implementation, and a final code review by five specialized review agents plus CodeRabbit and Codex.
None of those reviewers was human.
They reported 100% spec compliance, and all 978 tests passed.
Then I opened the menu twice, and the second time nothing refreshed.

## The second opening

My pipeline ends with a hands-on step, the walkthrough.
This one had me open the menu, wait a minute, and open it again while the agent watched the app's log.
The numbers refreshed the first time, but not the second.
With the log in front of it, the agent found the cause within minutes.
The refresh was tied to the moment the menu is first built, and since the app keeps the menu around after that, the trigger never fired again.
A second trigger fixed it, and the next two openings gave two refreshes.

So why did no reviewer catch it?
The review agents read the code, and line by line the code was correct. The flaw only shows when someone clicks the menu, and no reviewer can click anything.
The agents that built the feature had seen that limit coming, though.
Before any code existed, the implementation plan said about this trigger: "The walkthrough verifies that it fires on every opening."
The implementing agent brought it up again in its final report, in the list of things it couldn't check by hand.
They didn't know about the bug, but they knew where their checking ended, and they handed exactly that question to me.

Agent reviews never catch everything, and I only really learn to trust what my agents build by trying it myself.

## Building trust in coding agents

Working with coding agents means building trust slowly, both in the agents and in the tooling around them.
Every feature that ships without surprises adds a little, and a single bad surprise can wipe out weeks of it.
Addy Osmani put it well in his piece on [agentic code review](https://addyosmani.com/blog/agentic-code-review/).
The hard part of engineering, he writes, "moved from writing code to deciding whether to trust it."
He also warns about "borrowed confidence", the comfort you get when one model approves what another model wrote.

That borrowed kind is exactly what agent reviews give me.
They're good at reading the code against the spec, but they never use the feature the way a person does.
If I don't try it myself, all I have left is hope, plus whatever trust I've built up so far.
I made a similar point about knowledge in [Know Your Limits](/know-your-limits/): trust in AI output should rest on something you can check yourself.

So in my spec-driven setup, the last step before a merge is a guided walkthrough.
Up to that point the agents drive almost everything, and I've written a whole series about [running them unsupervised](/the-flock/).
The walkthrough comes at the very end because it's the one step that needs a human.
