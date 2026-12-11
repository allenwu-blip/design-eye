# design-eye

A pre-send design review skill for AI agents. Give it a poster, slide, banner,
product render, web page screenshot or photo edit. It measures the image, makes
one review sheet, and has your agent answer 20 questions that come from real
client reviews. You get a verdict, located fixes, and the numbers behind them.

[中文说明](README.zh.md)

![Review sheet: full view, phone-width view, four 100% crops](examples/kettle_cast_sheet.jpg)

A real run, a fresh agent session with only this skill installed (shortened, full text in
[examples/kettle_review.md](examples/kettle_review.md)):

```
Verdict: Fix first. The kettle and the background are both tinted green, and the kettle
has no shadow. That makes it look like a sickly cutout floating on a backdrop of almost
the same colour.

1. The kettle itself is green, not just the background. The dial face should be cream,
   but it measures G/R 1.12, B/R 0.74 ... Fix: set white balance on the dial face, or
   lower the green channel in Curves until G/R is about 1.0.
2. The background is the same hue as the kettle ... use a neutral off-white or light grey.
3. There's no shadow, and the kettle sits low. The bottom margin is 90 px against 210 px
   at the top ... add a contact shadow, move the kettle up about 60 px.
4. The edges show it's a 3D model ... add subdivision on the rim, handle and knob.
5. The thermometer dial is wrong. It says °C, but the numbers are Fahrenheit.

Measured: 1500x1500, G/R 1.15, B/R 0.82, one EMPTY cell (top-left, normal space around
a centred product).
```

## Why

Clients spot some problems in a second: an empty corner left after something
was enlarged, a green cast from the floor, a title nobody can read on a phone,
a promo image that looks like a template. Designers miss them after hours of
work because they look at the full-size file on a big screen. design-eye makes
the agent look the way the client will: at phone width, at 100%, and with numbers.

## What is in it

| File | What it does |
|---|---|
| `SKILL.md` | Instructions the agent follows. Loaded automatically by Claude Code and other agents that read `SKILL.md`. |
| `scripts/eye_check.py` | Measures the image and saves the review sheet. Python 3 and Pillow only. No network. |
| `references/checklist.md` | The 20 questions, in English and Chinese. |
| `examples/` | Our own sample images with the script output, the sheet, and one full agent review. |

The script prints:

- a 3 by 3 grid with hue, saturation, lightness and detail per cell, marking low-detail cells `EMPTY`
- mean colour with G/R and B/R ratios, for colour casts
- luminance median, 95th percentile, near-white and near-black shares
- how busy a thin band along each edge is, for content crowding the frame
- `FLAG` lines for places worth a look

It saves one sheet: the whole image at 1280 px, the same at phone width (390 px),
and the four most detailed 100% crops.

## Install

Needs Python 3.8 or newer and Pillow.

**Claude Code**

```bash
git clone https://github.com/allenwu-blip/design-eye ~/.claude/skills/design-eye
python3 -m pip install -r ~/.claude/skills/design-eye/requirements.txt
```

Then just ask: "Can I send this poster to my client? ./poster.png"

**Other agents that read SKILL.md** (Codex, OpenClaw and similar): clone the
folder into that agent's skills directory.

**Any other agent**: clone it anywhere and tell the agent "read design-eye/SKILL.md and follow it".

**Script only**

```bash
python3 scripts/eye_check.py poster.png --out poster_eye.jpg
python3 scripts/eye_check.py poster.png --json     # numbers as JSON
```

Tested on macOS 27 with Python 3.15 and Pillow 13. The script is plain Python
with Pillow, so it should run wherever Pillow runs, but we have not tested
Windows or Linux yet.

## For AI agents

This section is for the agent that will run the skill. `SKILL.md` has the same
rules in the form your harness loads.

### When to use it

- The user shares a finished or nearly finished design and asks if it is good,
  what is wrong, or whether it can go to the client.
- The user has two versions and asks which is better. Run the script on both and
  compare them with the same questions.
- A render or photo edit "looks fake" or "looks off" and the user wants to know why.

### When not to use it

- Rating a person's face or body. Comment on light, retouching and composition only.
- Stating as fact that an image was made by AI. You may say "this reads as AI-made because ...".
- The user wants the design made, not reviewed.

### Step by step

1. Run `python3 scripts/eye_check.py <image> --out <image>_eye.jpg`. Keep the printed lines.
2. Open the sheet once. It already has the full view, the phone view and four
   100% crops, so do not keep reopening the original.
3. Decide who will see it, from how far, on what. If the user did not say,
   assume a client opening it on a phone in a chat app, and say you assumed it.
4. Read `references/checklist.md`. Answer every question that applies in one
   line: a judgment and a reason. Always answer question 1 (phone-width readability).
5. Treat `FLAG` lines as places to look, not verdicts. Warm evening light should
   have a low B/R. A white web page should be mostly near-white. Say when a flag is expected.
6. If two fixes compete, describe an A/B test: same framing, change one thing, compare side by side.

### Output

Answer in the chat as text. The sheet is extra.

```
Verdict: Send / Fix first / Rework (one line why)
Top fixes (most important first, at most 5):
1. <what is wrong> → <what to do>, <where in the image>
What works (1 to 3 lines)
Measured: size, empty cells, G/R and B/R, luminance median and p95, edge flags
Checklist notes: one line per question answered, numbered as in the checklist
```

### What good looks like

Weak: "Improve the hierarchy and make the colours pop."

Good: "Fix first. Row 2 col 2 is EMPTY (detail 3.4). The note under the buttons
turns into a grey line at 390 px; set it 1.5x larger or cut it. G/R 1.03 and
B/R 1.04 mean no cast. The 14% near-white share is the white page, not blown highlights."

Every fix says what, where and how. Every number comes from the script output.

### Most likely ways this goes wrong

1. **Generic advice.** "Improve hierarchy" helps nobody. If you cannot point at it on the sheet, drop it.
2. **Reporting a FLAG as a defect.** Check intent first and explain flags that are expected.
3. **Judging only the full view.** Many client complaints only show at phone width or at 100%. Look at both before you answer.
4. **Inventing numbers.** Quote only what the script printed.

### Check your own work

- Every top fix names a location: a grid cell or a crop on the sheet.
- Every number you quote matches the script output.
- You answered question 1.
- Your verdict matches your fixes: a "Send" with three serious fixes is wrong.

## Privacy

Everything runs on your machine. The script reads the image file and writes the
sheet next to it. It makes no network requests.

## Credits

The kettle in `examples/` is the "Vintage Electric Kettle" model from [Poly Haven](https://polyhaven.com) (CC0). The tint is ours.

## License

MIT. See [LICENSE](LICENSE).
