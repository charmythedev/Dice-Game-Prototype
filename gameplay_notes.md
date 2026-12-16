# Gameplay Notes

Thinking space for making combat fun. Nothing here is decided.

## CURRENT MILESTONE: one punkin fight that feels like "oh yeah, this is fun"
Phases -> resolve queue -> feedback -> grid + gate/trigger cards.
ONLY AFTER that: inventory, card/dice management, more maps, characters, sprites, sounds, songs, dialogue.

## The problem (as of 2026-12-06)
- It feels boring. No "hell yes" moment when a synergy hits.
- Dice and cards only touch through energy. A combo just = more energy, and energy is generic.
- Barely any decisions: always go for the best combo, then play whatever you can afford.
- Synergy is hidden and all-or-nothing (card doubles if its synergy matches the combo). The player barely sees it happen.

## What makes deck builders feel good
- Engines that MULTIPLY, not add (Balatro: poker hands + jokers that change scoring).
- Builds with identity ("I'm the pairs deck", "I'm the high dice deck").
- Rule-breakers ("count 1s as 6s", "this die can't be rerolled but counts twice").
- Feedback: big numbers, shake, sound, a pause.

## Ideas that fit this game
- **Dice values matter to cards directly.** Card slots on the table. A card takes a die:
  - "Fireball: deals the die x 3"
  - "Guard: needs an even die"
  - "Whack: needs a pair"
  - Every roll becomes a puzzle: which die goes where?
- **Combos TRIGGER cards, not just pay for them.**
  - "When you roll a full house, draw 2."
  - "Each pair adds +1 to all attacks this turn."
  - That's where synergies stack.
- **Weird dice, themed to the world.** Dice as build pieces, just like cards.
  - bone face, skull face that hurts you, wild face
  - loaded die: always high but costs light
  - cursed die
- **Rerolling as a gamble.** THE BIG ONE. The world is about the madness of chance, but rerolls are free and safe right now.
  - pushing your luck costs something
  - a bad reroll has a downside
  - doubling down can pay off huge
  - Then the core loop FEELS like the theme. Every roll is the same choice Jack and Jinx made.

## Other ideas from the list
- Emotion mechanic: color-coded cards and dice
- Card forging
- Persistent cards that sit on the table
- Reroll counter as a die face (3, 2, 1, blank)
- Skill tree

## Leaning toward (2026-12-06)
- **Design rule: the core should be interesting on its own.** Don't add mechanics to make things interesting. Variety (weird dice, emotion, etc.) should AMPLIFY a core that's already fun, not prop it up.
- The core pieces: 5 dice, cards, combos, synergies. There's something there beyond "combo = energy" and "synergy doubles a card". Needs workshopping.
- **Cards that activate on certain rolls.**
  - Energy is the GATE: it's what lets you play (place) the card.
  - The card's ACTIVATION resolves on the roll: the combo, a specific die, or both.
  - e.g. a card that only fires on a full house, or only if a 6 is showing, or a pair of 3s.
- **Cards resolve left to right** on the table (Balatro-like). Order matters, so placement is a decision.
  - Tough to visualize yet. Needs paper prototyping.
- **Emotion mechanic** (color-coded cards and dice). Loves it, but it's an amplifier, not the core. Comes after the core works.
- Let it evolve as we go. Lots of scope ideas bouncing around; don't chase them all.

- **Example turn (gate + trigger):** draw -> first roll -> spend energy to place cards (bets) -> reroll chasing the triggers -> cards that hit fire, the rest fizzle. "Holy shit" vs "ah man".
- Feels a little disjointed yet (energy and activation are separate steps). Possible glue: dice that don't trigger anything become energy for next turn, so one roll feeds both.
- **Dice shapes = build archetypes, not upgrades.**
  - d20: awful for combos, great for cards that care about ONE big die ("deal your highest die x 2"). High-roller build.
  - d4: tiny numbers, but pairs and 5 of a kind come easy. Combo build.
  - Same as Balatro: some jokers want flushes, some want high cards. The tradeoff IS the fun.
- Balance comes later. Find the fun first, then tune numbers.

- **NOT RPG Balatro.** Balatro = solitaire, chasing one big number, no opponent, abstract. This game = a DUEL about risk, with something real at stake. Where the nuance can come from:
  - The opponent rolls too. Their dice and cards can interfere, answer, steal, bluff.
  - Opponents play like their personality (Jinx reckless and hopeless, the ringleader is the house).
  - Stakes are real: you gamble will, light, bones, not points.
  - Dice are objects in the world: they can be loaded, cursed, stolen, broken, won.
  - Emotion mechanic as something only this game has.

- Upgrades like more dice slots, bigger hand, skill trees are GENRE conventions (Slay the Spire, Monster Train, etc.), not Balatro's. Fine to use.
- **Multiplayer dream:** the duel structure could become PvP someday.
  - Design rule now: keep the rules SYMMETRIC. Enemies use the same rules as the player (already both Character objects).
  - If enemies play by the player's rules, a human can replace the AI later.
  - Order: AI duels -> local hotseat (two players, one screen) -> online (huge scope, much later).

- **Position as relationships, not a scoring line.** Cards don't always resolve left to right. Instead, some cards affect their NEIGHBORS on the table:
  - strengthen the card above (+3 if this fires)
  - strengthen all cards around it
  - change the card to the right's synergy to this card's for one turn
  - transform the two cards to the right into this card
  - "Above" means the table is a GRID (rows + columns), not just a line. Decide the table's shape.
  - This moves away from Balatro (a sequence) toward a board game (a space). The table becomes a real place.
  - Watch readability: the player has to SEE who affects whom (arrows, glows, highlights).
- **The table grid: 2 rows of 3** (starting point, test on paper; try 2x4 or 3x3 if it feels off).
  - Small enough to read at a glance. 6 slots, 5 dice.
  - Position has value: middle cards touch the most neighbors, corners the fewest.
  - Room to grow: "more slots" upgrade = unlock a slot or a column. Could start with fewer slots open.
  - Rows could MEAN something: front row faces the enemy (attacks), back row behind it (support). "Strengthen the card above" = "support the card in front of you."
  - Opponent could have their own grid facing yours: "weaken the card facing this one."
- **Chains.** e.g. bottom middle -> top middle -> top left AND top right.
  - This is where the "hell yes" comes from: set up a chain, roll, watch it go off.
  - Bottom middle as the "root" support card everything grows from. Players start thinking in shapes.
  - Fire the chain ONE CARD AT A TIME with a short pause (glow, then the next) so it looks like something you built, not just a big number.
  - Watch for loops (A buffs B, B buffs A forever). Rule options: each card can only be affected once per turn, or effects only flow one direction.

- **Resolve order.** Some fixed order IS needed once cards affect each other (a buff has to land before the buffed card fires).
  - Leaning: bottom row first, then top row, left to right within each row. Support (back) resolves before attacks (front), which matches the root -> front row chains.
  - Bonus: also solves loops if effects mostly flow upward/forward.
  - Alternative: two phases. Phase 1 all buffs/modifiers apply, phase 2 all cards fire. Order matters less, but chains feel less like a sequence.
  - Fixed order is easy to code (loop rows, then columns) AND easy for players to predict.

## Turn phases (agreed 2026-12-06)
1. Draw: draw up to hand size
2. Roll: first roll
3. Place your bets: spend energy to put cards on the grid
4. Reroll: chase your triggers
5. Resolve: cards fire, bottom row first
6. Enemy phase: the enemy does the same thing
- Each phase decides: what's on screen (phase card/banner), what input is allowed, what moves to the next phase.
- Replaces the current ui.current_button "next"/"end" + enemy_turn_pending.

## Energy (decided 2026-12-07, subject to change)
- The FIRST roll's combo sets your energy for the turn (RNG budget).
- Energy cards add strategy on top: zero-cost cards that give energy when they trigger, combo cards ("on a full house, +3 energy").
- Energy gained during resolve can only be spent next turn, so energy carries over (up to max_energy). This turn's bets fund the next one.
- Watch in playtests: a bad first roll leaving nothing affordable. Fix if needed with a minimum energy floor.
- Code impact: check_combo + calc_energy move from the attack button to right after the first roll, before bets.
- Placing a card in bets only PAYS the cost. activate_card moves into a resolve loop that checks each card's trigger against the final dice.
- Cards need a trigger attribute (pair, full house, a 6 showing, etc.).

## Cards use the dice (decided 2026-12-07)
- A card only fires if its synergy is in the roll (combo_dict: a full house counts as full house, 3 of a kind, two pair, pair).
- When it fires, it uses the DICE that make its combo, not just the combo name.
  - e.g. Fireball (3 of a kind): damage = sum(combo dice) + 5. Three 3s = 14, three 6s = 23.
  - Big dice = big hits, so rerolling for higher numbers matters.
  - card.value becomes the flat bonus (+5). Replaces the old card.value *= 2 doubling (which was also a bug: it doubled the card forever).
- If the combo can be made more than one way, always use the BEST (highest) dice. Pair card on [6,6,6,2,2] uses the 6s.
- Code: new Character method get_combo_dice(synergy) returns the dice for that synergy. Counter(rolls) already counts each number.
- Start with the "of a kind" combos (pair, 3, 4, 5). Two pair, full house and straights after.

### Rolling low as a strategy
- Each card has a FORMULA for how it uses its dice. Sum is just one:
  - highest die (high-roller cards)
  - lowest die, or 7 minus each die (low rolls hit hard)
  - count, not sum: "+4 per die in the combo" (a pair of 1s = a pair of 6s)
  - conditions: "if every die is 3 or lower, double this"
- A low-roll deck is just a deck of low-roll cards. The rules don't change.

### Next steps (in order)
1. get_combo_dice for pair, 3, 4 and 5 of a kind
2. damage = combo dice + bonus, then test it
3. a formula option per card (sum, highest, low)

## Tension and feedback (right now everything happens instantly)
- Resolve should play out OVER TIME, one beat at a time: announce the combo -> each card fires -> damage/buff -> hit animation.
- Tech idea: an event QUEUE. Resolve doesn't apply everything at once. It fills a list of beats, then plays one at a time, moving on when each one finishes (same "is it done yet?" idea as cutscene scripts).
- Feedback pieces:
  - combo announcement (banner/card: "FULL HOUSE!")
  - the firing card glows/lifts
  - damage numbers that pop and float up
  - screen shake (ui.start_shake already exists)
  - portrait reacts: react("hurt") / react("healed")
  - will bar drains down instead of jumping (shown_health idea)
  - hit pause: freeze a few frames on a big hit
  - sound for each beat
- Bigger hits = bigger feedback (more shake, longer pause, bigger numbers).

## Todos
- [ ] Workshop the core: what do dice + cards + combos do together besides energy? (paper prototype with real dice + index cards)
- [ ] Prototype "energy places the card, the roll activates it"
- [ ] Prototype the 2x3 table grid on paper (index cards + real dice)
- [ ] Try a few chain cards on paper (root card in bottom middle, chain to the front row)
- [ ] Decide what the rows mean (front/back?) and whether the opponent's grid faces yours
- [ ] Make synergy/activation VISIBLE when it happens (feedback: number pop, shake, sound)
- [ ] Later: emotion mechanic, once the core feels fun

### Added 2026-12-08 (core loop works: bets -> reroll -> showdown -> enemy, with phase cards)
- [ ] Move phase_card() + the showdown check below draw_played_cards() so the phase card draws on top
- [ ] Hover on PLAYED cards too (loop self.slots / self.grid with enumerate, skip None, reuse the hand hover drawing). Draw it last so nothing covers it.
- [ ] Show cards FIRING vs FIZZLING during showdown (glow/shake vs grey out/crumble? undecided)
- [ ] get_combo_dice + damage = combo dice + bonus (see "Cards use the dice")
- [ ] Card formulas for different strategies (sum, highest, low, count, conditions)
- [ ] Make cards that do interesting things
- [ ] Animate cards so they feel HEAVY (glide into slots with lerp, impact on fire)
- [ ] Polish pass on phase card timing/position (works, looks rough)
- Meanwhile: art time on maps, characters and dialogue.

## Approach
- Don't do everything. Pick ONE experiment, build the smallest version, and play it.
- Best first candidates: dice-in-slots, or reroll-as-a-gamble (each changes every single turn).
- Once a turn has a real decision in it, synergies have something to stack on.
