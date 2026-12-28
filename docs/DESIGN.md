---
name: Houtini product design
version: 1.0
updated: 2026-12-28
colors:
  brand: '#8B5CF6'
  primary: '#6D28D9'
  primary-hover: '#5B21B6'
  primary-wash: '#F3EEFF'
  on-primary: '#FFFFFF'
  canvas: '#FAFAFA'
  surface: '#FFFFFF'
  inset: '#F4F4F5'
  hairline: '#E4E4E7'
  control-border: '#8E8E99'
  text: '#18181B'
  body: '#3F3F46'
  muted: '#5B5B66'
  good: '#0B7350'
  bad: '#B42335'
  warn: '#855A0A'
  info: '#2A62A3'
typography:
  page-title: { fontFamily: Schibsted Grotesk, fontSize: 20px, fontWeight: 700, lineHeight: 28px }
  card-title: { fontFamily: Schibsted Grotesk, fontSize: 17px, fontWeight: 600, lineHeight: 24px }
  body: { fontFamily: Schibsted Grotesk, fontSize: 14px, fontWeight: 400, lineHeight: 21px }
  label: { fontFamily: Schibsted Grotesk, fontSize: 13px, fontWeight: 500, lineHeight: 18px }
  figure: { fontFamily: JetBrains Mono, fontSize: 14px, fontWeight: 400, lineHeight: 21px }
  headline-figure: { fontFamily: Schibsted Grotesk, fontSize: 28px, fontWeight: 600, lineHeight: 34px }
rounded: { control: 7px, card: 10px, chip: 6px }
spacing: { tight: 8px, standard: 16px, card: 20px, section: 24px, page: 32px }
---

# Houtini product design

For Houtini's own tools: SEO Audit Console, AI Detect, and whatever comes next. They should look like one family. This covers dashboards and apps, not the website or client documents, which have their own guides.

## 1. The idea

Calm, precise and plain. White cards on a quiet zinc background, thin lines, one purple, and numbers you can trust. A person should know what is wrong and what to do first within five seconds.

Four rules decide most arguments:

1. **Purple means Houtini, or "you can act here".** It never means good or bad.
2. **Green, amber and red mean a state.** They never decorate, and never mark a button or a menu.
3. **The answer comes first, the evidence second, the detail on request.**
4. **Say each thing once.** If a figure is in the sentence, it doesn't need a chip, a tile and a sidebar line too.

## 2. Colour

The brand purple is `#8B5CF6`, the middle of the wordmark's full stop. As small text on white it only reaches 4.23:1, so text and buttons use a deeper step of it.

### Copy this in

```css
:root {
  --brand: #8B5CF6;            /* marks and large shapes only, never small text */
  --accent: #6D28D9;           /* links, primary buttons, the selected item */
  --accent-button: #6D28D9;    /* button fill, with white text */
  --accent-hover: #5B21B6;
  --accent-wash: #F3EEFF;      /* behind the selected item */
  --accent-on: #FFFFFF;
  --focus: #6D28D9;

  --canvas: #FAFAFA; --surface: #FFFFFF; --inset: #F4F4F5; --hover: #F4F4F5;
  --line: #E4E4E7;             /* cards, table rows */
  --line-control: #8E8E99;     /* inputs and checkboxes: 3:1 on white */
  --text: #18181B; --body: #3F3F46; --muted: #5B5B66;

  --good: #0B7350; --good-bg: #E4F4EC;
  --bad:  #B42335; --bad-bg:  #FCEAEC;
  --warn: #855A0A; --warn-bg: #F9F0DC;
  --info: #2A62A3; --info-bg: #E7EFF9;

  --chart-1: #7C3AED; --chart-2: #0E8FA3; --chart-3: #C27C0E;
  --chart-4: #C2417F; --chart-5: #2F6FB5; --chart-6: #5E7A2E;
  --chart-context: #D4D4D8; --chart-grid: #EFEFF1; --chart-axis: #5B5B66;

  --heat-1: #FDF3D9; --heat-2: #FBDDA6; --heat-3: #F7BFA0; --heat-4: #EE9C97;
}
:root.dark {
  --brand: #8B5CF6;
  --accent: #B394FF;           /* links and the selected item, as on houtini.com */
  --accent-button: #7C3AED;    /* button fill, with white text */
  --accent-hover: #C9B3FF;     /* links only: buttons go to #6D28D9 on hover */
  --accent-wash: #1E1631;
  --accent-on: #FFFFFF;
  --focus: #B394FF;

  --canvas: #09090B; --surface: #141417; --inset: #1F1F23; --hover: #1F1F23;
  --line: #27272A; --line-control: #6B6B76;
  --text: #FAFAFA; --body: #C9C9D1; --muted: #A1A1AC;

  --good: #3ECF9A; --good-bg: #10271E;
  --bad:  #F4727E; --bad-bg:  #2F151A;
  --warn: #E9B44C; --warn-bg: #2B2414;
  --info: #6CB2F7; --info-bg: #13233A;

  --chart-1: #9A78F5; --chart-2: #16A391; --chart-3: #C98422;
  --chart-4: #D14F88; --chart-5: #3F8AD6; --chart-6: #7D9A3C;
  --chart-context: #3A3A41; --chart-grid: #1F1F23; --chart-axis: #A1A1AC;
}
```

**Measured on 28 December 2026.** Text, muted text and purple reach at least 4.5:1 on every background above, and each state colour does on its own tint. Control borders reach 3:1. Dark text on the light heat colours reaches 8:1. Dark heat colours are not set here: measure any you add. The six chart colours pass a colour-blindness check in this order, in both themes. Don't reorder them, and don't make up a seventh: group the rest as "Other".

### How to use it

| Use | Colour |
|---|---|
| Primary button, link, selected menu item, selected tab, focus ring | Purple |
| The main line or bar in a chart | `--chart-1`, purple |
| The bars that aren't the point | `--chart-context`, grey |
| Better, passed, fixed | Green, with a word or arrow |
| Needs attention soon | Amber, with a word |
| Broken, lost, failed | Red, with a word |
| "Free", "ready", "local only" | Muted text or a plain chip. They aren't results |

- At most one filled purple button per view. Everything else is an outlined button or a link.
- One score has one colour everywhere. If 31/100 is red in one place, it can't be green in another.
- Small movements stay grey. Colour a change only when it is big enough to matter: 0.1 of a position is not a loss.
- No gradients, glows, shadows or tinted page backgrounds. The only gradient is the full stop in the wordmark.

## 3. The wordmark

`Houtini.` with its purple full stop, then the product name in muted 13px: **Houtini.** SEO Audit, **Houtini.** AI Detect. Use the outlined SVG from the Houtini assets. Never redraw it, recolour it, shorten it to "H." in a header, or type it in another font. "H." is for favicons and app icons only.

## 4. Type

Schibsted Grotesk for words. JetBrains Mono for numbers in tables, addresses, code and chart axes. Bundle both with the product: nothing loads from the internet.

| Role | Size | Weight |
|---|---|---|
| Page title | 20px | 700 |
| Card title | 17px | 600 |
| Body, tables, buttons, inputs | 14px | 400 to 500 |
| Labels, table headers, chips, axis ticks | 13px | 500 |
| Headline number | 28px | 600, Schibsted Grotesk |
| Long reading text (AI Detect documents) | 17px on a 30px line, at most 70 characters | Newsreader 400 |

- **13px is the smallest size anywhere**, including badges, version numbers and chart ticks.
- Sentence case everywhere. No capitals with wide spacing for labels.
- Words are never in mono. "High", "ready" and "stale" are words. A date in a table is a figure, and all dates in a column match.
- Numbers line up on the right, with `font-variant-numeric: tabular-nums`.

## 5. Layout

- **Many sections (SEO Audit): left sidebar, 264px.** Few sections (AI Detect): top bar, 56px high. Same wordmark position, same selected style, same theme button at the far right.
- Page content up to 1240px wide. Forms and single-task pages up to 860px.
- 16px between cards, 20px inside them, 24px between sections. Cards have a 10px radius and a 1px line.
- **One level of box.** Inside a card, separate things with space or a thin line, not another bordered box.
- Cards in a row line up top and bottom. If one has much less to say, give it less width rather than an empty half.
- The page title appears once. A card doesn't repeat it.

**The order of a results page**
1. The verdict: one sentence in plain words.
2. What to do first.
3. The three or four numbers behind it.
4. Charts and tables.
5. Method, sources and dates.

What to do first must be visible without scrolling at 1440 x 900.

## 6. Components

**Buttons.** 36px high, 7px radius, 14px/500. Primary: `--accent-button` fill, white text. Secondary: `--surface` fill, `--line-control` border. Quiet: purple text. Destructive: outlined with red text, and it asks first. A button that can't be used says why beside it or on hover; fading it is not enough.

**Selected state.** One style everywhere: purple text on `--accent-wash`, with a 2px purple edge (left in a sidebar, bottom in tabs). This covers menus, tabs, date ranges and view switches. No black segments, no second style.

**Links.** Purple. Underlined inside sentences. In a table, underlined on hover.

**Inputs.** 38px high, `--surface` fill, `--line-control` border. The label sits above, help text below. Focus is a 2px purple outline with a 2px gap.

**Headline tile.** Label, number, then one line of context, always in that order. A change goes beside the number. A small chart is optional and grey. Four to a row at most.

**Chips.** 6px radius, 13px, at most three words, never cut off: they wrap or the tile grows. Use one only where rows differ. If nearly every row would say the same thing, group the rows or filter them instead.

**Severity.** Critical red, High amber, Medium blue, Low grey, always with the word. Keep Medium clearly blue (`--info`): anything near purple reads as a link. If most of a list is High, the scale isn't helping: sort by value and show the reason instead.

**Tables.** 13px headers in full words ("Position", not "Pos"). 40px rows. Thin lines, no stripes. Sort arrows appear on hover and on the sorted column only. Long addresses shorten in the middle and show in full on hover. On phones, a table scrolls inside its card.

**Empty states.** One sentence saying what is missing, and the button that fixes it, in the same place. Never point to a button somewhere else on the page.

**Progress.** What is happening now, how far along, and roughly how long. A thin purple bar.

**Errors.** What happened, what it means, what to do next. Red text is for the first line only.

**Footer.** 13px, muted: "By Houtini.com", then the licence line and contact.

## 7. Charts

- One message per chart, said in the title. Source and dates in muted 13px below it.
- The point is purple, the rest is grey. Green and red are for charts that really show good and bad.
- Two measures with different scales get two charts, never two axes.
- Lines 2px. Bars at most 24px wide with a 4px rounded end. Grid lines barely visible, no chart border.
- Up to four series are labelled directly. More than that needs a legend.
- A bar's full width means something stated: 100% of pages, or "the largest here". Say which.
- Part-finished periods are outlined, not filled.
- Every chart has a tooltip and a table or download with the same numbers.

## 8. Words

- Short and plain, UK English, spaced hyphens rather than long dashes.
- No codes in the interface: not "XL", "D-G", "impr", "CTR / exp." or setting names from the code. If it needs a key to read, write the word.
- Say what was not measured. "Not checked" is different from zero.
- Never call a guess a fact. Give the confidence in words beside the number.

## 9. Accessibility and phones

- Contrast as in section 2. Colour is never the only signal: add a word, arrow or underline style.
- Everything works from the keyboard, with a visible focus ring. Targets are at least 24px, and 44px on phones.
- Respect reduced motion. Fades last at most 180ms and nothing bounces.
- Light is the default, and dark is a finished theme, not an inverted one.
- At 390px wide the page never scrolls sideways, and the first result shows without scrolling. Navigation takes one row; actions sit behind one button.

## 10. Showing a score (AI Detect)

A detector's score is evidence, not proof, and the design has to say so.

- **Verdict first**, in words: "Likely human". Then the score and the confidence, side by side and equally large.
- **Low confidence changes the verdict.** With too little text or models that disagree, say "Not enough text to tell", not "Likely AI" with "low" beside it. Keep the score, in smaller type, with the reason.
- **Say what each percentage is of.** "99% AI" for the document beside "9% AI" for its sentences looks like a mistake. Write "1 of 9 sentences look machine-written".
- **Human-like text is not "good", and AI-like text is not "bad".** Use grey for human-like, amber for uncertain and red-orange for AI-like in the split bar. Don't use green or purple in it.
- **Highlights** use `--heat-1` to `--heat-4`, light to strong, and each band has its own underline: none, dotted, dashed, solid. Text on a highlight stays `--text`.
- **Turn the lightest band off by default.** When half of a document that scores "Likely human" is highlighted, the page contradicts its own verdict. Offer "Show weak signals".
- **The selected sentence** has a 2px purple outline, so it can't be mistaken for a score.
- **The side panel explains the selected sentence**: its score, which models agree, and why. If there is no reason to give, say so rather than leaving a heading with nothing under it.
- **Words that tend to give AI away** (the "tells") get a thin dotted underline in `--muted`. Purple underlines look like links, and on top of a highlight they are one signal too many.
- **Show the key** to the colours beside the text, not only in the help.
- Documents stay in Newsreader. The interface around them is Schibsted Grotesk, including the verdict.
- "Runs on this computer" is a promise people care about. Show it as plain muted text in the header, not a green badge.

### What to change in AI Detect

| Now | Change to |
|---|---|
| Green accent in light, violet in dark | Purple in both, from section 2 |
| "H. ai-detect" in the header | The full wordmark, then "AI Detect" |
| Mono capitals at 10 to 12px for labels and table headers | Schibsted Grotesk 13px, sentence case |
| Version number at 11px | 13px muted, or move it to the footer |
| Black selected segment for Text / Sentences / Page | Purple text on `--accent-wash` |
| Green for "human" in the split bar | Grey |
| Green "ready" on every model | Muted text; colour only for a problem |
| Model table above the Scan button, so the button falls below the screen | One line, "Model: gpttrace-150m, change", with the table behind it |

## 11. Before you ship

- [ ] Can someone say what is wrong and what to do first in five seconds?
- [ ] Is purple only on things you can act on, the current place, and the main chart series?
- [ ] Does every green, amber or red come with a word?
- [ ] Is anything said twice, or boxed twice?
- [ ] Is all text 13px or larger, with nothing cut off, at 1440 and 390?
- [ ] Light and dark both looked at, not just switched?
- [ ] No codes, no unexplained abbreviations?
