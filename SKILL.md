---
name: design-eye
description: Pre-send design review for an image. Use when the user shares a poster, slide, social post, banner, packaging mockup, product render, web page screenshot or photo edit and asks "is this good?", "what's wrong with it?", "does it look cheap / AI-generated / off-colour / too empty?", "can I send this to my client?", or wants a critique before delivering. Produces a review sheet (full view, phone-width view, four 100% crops), measured numbers for empty areas, colour cast, highlights and edge crowding, and a written verdict with the top fixes. Also use for "why does my render look fake" and "which of these two versions is better".
---

# design-eye: look at a design the way the client will, before you send it

Clients and art directors spot problems in a second that the designer missed
after hours of work: an empty corner after something was enlarged, a green cast
from the floor, a title that cannot be read on a phone, a promo image that
screams template. This skill makes the agent find those first.

It has two parts:
1. `scripts/eye_check.py` measures the image and makes one review sheet.
2. `references/checklist.md` holds 20 questions drawn from real client reviews.
   You answer the ones that apply, each with a judgment and a reason.

## When to use it

- The user shares a finished or nearly finished design and asks if it is good,
  what is wrong, or whether it can go to the client.
- The user has two versions and asks which is better.
- A render or photo edit "looks fake" or "looks off" and the user wants to know why.

## When not to use it

- Judging a person's face or body. This is a design review, not a beauty rating.
  Comment on lighting, retouching quality and composition only.
- Detecting whether an image is AI-generated as a fact. You can say "this reads as
  AI-made because...", never "this was made by AI".
- The user wants the design made, not reviewed. Review first only if they ask.

## Step by step

1. Run the script on the image. It needs Python 3 and Pillow.
   ```bash
   python3 scripts/eye_check.py <image> --out <image>_eye.jpg
   # add --json for machine-readable numbers
   ```
   It prints the size, a 3 by 3 grid (hue, saturation, lightness, detail per cell,
   with EMPTY on low-detail cells), mean colour with G/R and B/R, luminance
   (median, p95, % near white, % near black), how busy a thin band along each
   edge is (its busiest part versus the inner area, and how much of its length
   has strong edges), and FLAG lines for likely problems. It saves one sheet: the whole image at
   1280 px, the same at phone width (390 px), and the 4 most detailed 100% crops.
2. Look at the sheet once. Do not open the full-size original repeatedly; the
   sheet has the whole view, the phone view and the close-ups.
3. Ask who will see it, from how far, on what. If the user did not say, assume a
   client opening it on a phone in a chat app, and say that you assumed it.
4. Read `references/checklist.md`. Answer every question that applies, one line
   each: judgment plus reason. Skip ones that do not apply (no reference image
   means skip question 19).
5. Treat the script's numbers as hints. A FLAG is a place to look, not a verdict.
   Warm evening light should have a low B/R; a white web page should be mostly
   near-white. Say when a flag is expected.
6. If you cannot decide between two fixes, say what an A/B test would be: same
   framing, change one thing, put both side by side.

## Output format

Always answer in plain text in the chat (Markdown is fine). The sheet image is
extra, not the answer.

```
Verdict: Send / Fix first / Rework (one line why)

Top fixes (most important first, at most 5):
1. <what is wrong> → <what to do>, <where in the image>
2. ...

What works (1 to 3 lines)

Measured: size, empty cells, G/R and B/R, luminance median and p95, edge flags

Checklist notes: one line per question you answered, numbered as in the checklist
```

## What good looks like

For a product landing-page hero (white background, one headline, a preview card):
- Verdict: Fix first. The bottom-right ninth is nearly empty.
- Fix 1: the headline still reads in the 390 px view, but the paragraph under it
  and the small note under the buttons turn into grey lines. Enlarge them or cut
  them from the image and keep them on the page.
- Measured: 1200x630, row 2 col 2 EMPTY, G/R 1.03, B/R 1.04, median 241. The high
  near-white share is expected for a white page, not a highlight problem.

Specific, located, measured, and honest about which flags are expected.

## Most likely ways this goes wrong

1. Generic praise or generic advice ("improve hierarchy"). Every fix must say
   what, where and how. If you cannot point at it on the sheet, drop it.
2. Reporting a FLAG as a defect without checking intent. Explain expected flags.
3. Judging only the full view. Half the problems in client reviews show up at
   phone width or at 100%. Check both parts of the sheet before you answer.

## Check your own work

- Every top fix names a location (row and column of the grid, or a crop on the sheet).
- Every number you quote matches the script output.
- You answered question 1 (phone-width readability) every time.
