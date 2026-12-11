# Example review: product shot with a colour cast

Input: `kettle_cast.jpg`. The kettle is the CC0 "Vintage Electric Kettle" model render from Poly Haven (polyhaven.com). We put it on a light backdrop and added a green-yellow tint on purpose to test the skill.

Prompt: "This product shot of my kettle looks off and I can't tell why: ./kettle.jpg. What's wrong and how do I fix it?"

Agent: Claude Code (Opus 5.5) in a fresh session with only this skill installed. The text below is its answer, unedited.

---

**Verdict: Fix first.** The kettle and the background are both tinted green, and the kettle has no shadow. That makes it look like a sickly cutout floating on a backdrop of almost the same colour.

I assumed this is for a shop listing that people will mostly see on a phone.

**Top fixes (most important first)**

1. **The kettle itself is green, not just the background.** The dial face should be cream or off-white, but it measures G/R 1.12, B/R 0.74, which is green-yellow. The brightest highlights on the metal are about RGB (205, 236, 169), when they should be close to white. So the metal looks khaki instead of steel or nickel. Because the dial is a matte surface, this probably comes from the light colours or a colour grade, not from the backdrop reflecting. **Fix:** set white balance with the eyedropper on the dial face (dial is in the centre of the grid), or lower the green channel in Curves until G/R is about 1.0. If it's a render, check the light colours, the world/HDRI tint and any LUT.
2. **The background is the same hue as the kettle.** It's one flat RGB (219, 255, 185), with green maxed out and no gradient (std 0.6). Hue is about 90 for the background and 77 for the kettle, so the product doesn't stand out. **Fix:** use a neutral off-white or light grey backdrop, about (245, 245, 243). If you need a colour for the brand, pick one that clearly differs from the metal, like a warm grey or muted blue.
3. **There's no shadow, and the kettle sits low.** The pixels just below the base are exactly the background colour, so the kettle floats. The bottom margin is 90 px against 210 px at the top; left and right are balanced (196/197). **Fix:** add a tight dark contact shadow plus a softer cast shadow under the base (a shadow-catcher plane if it's a render). Then move the kettle up about 60 px.
4. **The edges show it's a 3D model.** At 100% you can see straight segments instead of smooth curves along the bottom rim, on the bulbs of the wooden handle, and on the lid knob (handle and knob crops on the sheet). **Fix:** add subdivision or more segments to those parts and re-render. This one can't be fixed in Photoshop.
5. **The thermometer dial is wrong.** It says °C, but the numbers are 77 / 122 / 157 / 212, which are Fahrenheit (212 °F is boiling). Customers will spot this. **Fix:** change the label to °F, or renumber the scale 25 / 50 / 70 / 100.

**What works**

The kettle is clearly the one hero, and it's centred left to right. You can still tell it's a kettle at phone width. The grime and wear textures are detailed, and the dial lettering is real, readable text.

**Measured**

- Size 1500×1500. The kettle covers about 30% of the frame.
- One EMPTY cell (top-left). That's normal space around a centred product, not a problem.
- Whole image: G/R 1.15, B/R 0.82. Kettle only: G/R 1.10, B/R 0.70. Dial face: G/R 1.12–1.13.
- Luminance median 236, p95 236. That's just the flat background. 0% of the image is near-white, so nothing in it is actually white.
- Edge scores are 0 on all four sides, so nothing crowds the frame.

**Checklist notes**

1. **Phone width:** you can still tell it's a kettle at 390 px. The dial shrinks to a dot, which is fine, and the green tint is just as obvious small.
3. **What the client asks first:** "Why is it green?", then "Is this new or used?" There's rust around the dial and chipping along the bottom rim.
4. **One hero:** yes, the kettle.
5. **Eye path:** handle → lid → dial. The dial works as a natural focal point.
6. **Accidental empty space:** none. The top-left is fine; the real problem is the tight bottom margin.
8. **Colour cast:** yes, and it isn't intended for steel and a cream dial. The cast matches the backdrop, which is why everything blends into one colour.
9. **Added colour:** the lime doesn't come from the product or the lighting. Keep it only if it's a brand colour.
11. **Real or toy:** the textures look real, but the angular edges and missing shadow give it away as a 3D model.
16. **Looks AI-made?** No. It reads as a game-style 3D render, not AI.
18. **Style fit:** the worn vintage look suits an antique listing or a game asset. In a shop selling new kettles it would look used.

If you can't decide between a white and a coloured backdrop, try an A/B test: colour-correct the kettle first, then make two versions that differ only in the backdrop and compare them side by side.

The review sheet is saved as `kettle.jpg_eye.jpg` next to your photo. I can make a quick version with the colour fixed, a neutral background and a shadow. The angular edges need the 3D file to fix.