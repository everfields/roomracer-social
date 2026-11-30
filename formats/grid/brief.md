# grid

**Status:** proposed, waiting on its strategy gate (a new format family, D-043). Not approved: the social repo refuses a batch with it until `format.json` has `approved`.

**Audience.** A US first-rig buyer, often a parent or a console player, who has a shortlist problem: too many wheel bases or pedal sets, and one or two rules that decide it (works on a PS5, under $500, plugs into the base they have).

**Promise.** One buyer's question, answered by our own ranked list run as a race. The list forms as a grid, the buyer's rules knock parts out one by one with the reason, and the last part standing is the answer, with the numbers its page shows that day.

**Hook (first second).** The question, written and spoken, over five start lights: "Our 12 best-rated wheel bases. How many work on a PS5?"

**Payoff.** The parts drop out with their reason ("PC only", "No PS5", "$800"), the rest close up and move up, and P1 lands as a card: its name, its estimated price, its drop if a checked price came down, its force or brake, and what it plugs into. The video ends on that page's path.

**Why someone would follow.** Each post settles one real shortlist in 20–30 s, and the answer is often a surprise (10 of the 12 best-rated bases don't run on a PS5). Dated posts write themselves: the weekly price check moves the drops, a game launch moves the platform question.

**Look.** The site's night pit lane: a timing tower (position boxes, a coloured stripe, the value column), start lights, a kerb on the left edge, timing colours (purple P1, green P2, yellow P3), tabular numbers. Under it, the field: every row's value as a bar in the page's order, grey when knocked out, purple for P1. One dense screen that moves, not a deck of cards: that is the swing from `answer`.

**Voice and sound.** Kokoro's stock voice (af_heart), read from the spec; a soft pad made by code. No music we don't own.

**Never.** A brand's photo, logo or video; a store's price; an Amazon price; a part or number that isn't on the linked page that day; a claim of hands-on testing; a likeness or a voice of a real person. A rule a buyer wouldn't use (a rule made up to stage a winner). A "hot lap" or any 3D tech demo (D-007).

**Every post carries something new.** A new question and a new set of rows from a page. Never the same rows with only the order changed.

**Mechanics.** `make.py` (spec, checks and timeline), `scene.html` (the tower, drawn frame by frame in headless Chrome by `frames.mjs`), `example.json` (the three gate samples). `gpu: false`: it renders on GitHub's runner like `answer`, at no cost and with no LLM per video. `make.check()` refuses a spec whose knockouts don't add up to its winner, or whose winner's price isn't its row's value; `window.fit()` in the scene fails the render when text doesn't fit.

**Near-duplicates.** Every `grid` post shares one layout, so two posts can hash close at 9x8. The 3 samples sit 11–16 from each other and 29–30 from every `answer` post (intake bar: 10). What moves the hash is content that changes the shape of the screen: the row count, which rows fall in which round, the price profile drawn by the field, and the length of the hook and end titles. Measure each batch's specs against the queue before sending them, and aim for 14 or more.
