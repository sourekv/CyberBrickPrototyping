# How to request board changes

[Česky](CHANGE_REQUESTS_CS.md) | English

A way of asking that needs fewer rounds of changes.

1. **The final state, not the first step.** Say what must be true at the end: what must stay solid (holes, recess ledge), what must be free (pins below the PCB), where the cables run and what is not needed.
2. **What you know about the parts.** Facts that are not in the CAD models, for example that the switch connectors are on top or that the battery needs no channel.
3. **A drawing on the screenshot.** Add a dimension or a fixed point ("wall up to the top left hole") and say what may move and what is fixed.
4. **For a fix, what is wrong and how it should be**, not just "wrong".
   For corners, say whether it is the corner of a hole (a cut-out shape, "inner corner") or a corner of material that sticks out ("outer corner"), and which radius ("same as inside").
5. **Several independent remarks in one message.** Then Fusion needs to run only once.
6. **Preview first.** The images in `previews/` (`pozice_sloupky.png`, `rozlozeni.png`, `zaobleni_luzek.png`, `luzko_baterie.png`) are ready at once; run Fusion only for a shape that fits.
7. **A screenshot with a circle.** A circled spot and one sentence ("leave these walls out") are enough; give the reason too ("nothing leads off the remote"), so similar spots elsewhere are changed the same way.
8. **Send from Fusion:**
   - the version line from the final message,
   - one view from the top and one at an angle,
   - on an error, the full error text, especially the last line.
9. **At least one sentence with every screenshot.** "This is wrong" or "this is how it should be". A screenshot without text can be read either way.
10. **Tie a vague word to a face and a target.** "Flush", "continuous", "passable" can mean several things. Select the face or edge in Fusion (it turns blue), send a screenshot and say by how much or where to: "the blue face 1.6 mm higher", "up to the top surface of the board", "up to the neighbouring wall".
11. **The whole goal at once.** When a shape changes in several steps, state everything that must hold at the start, for example: "cable below the modules, blocks continuous up to the top, all corners 3 mm, no steps or cusps". Requirements added one by one change the earlier ones and the same spots get reworked several times.

## Vocabulary

| Word (Czech) | Meaning |
|---|---|
| slot (pozice) | universal place for a joystick, button, rocker or transmitter |
| bed, recess (lůžko) | shallow pocket for a PCB, battery or switch |
| test pieces (zkušební díly) | separate bodies `Zkusebni_dil_...` next to the board, one for each part used, for testing holes, clearances and the strap |
| strap (pásek) | velcro strap over the battery, slots next to the bed and a groove on the bottom |
| cavity (dutina) | space below the PCB for the pins |
| hole (díra) | place for an M2.5 screw in a screw block |
| channel (kanál) | the whole gap between slots cut out for cables; above and below the grid a channel along the outer row |
| open cavity (otevřená dutina) | slot cavity that opens up or down directly into a channel |
| screw block (blok s dírami) | solid material left and right of the cavity, carries the PCB and the screws |
| inner corner (vnitřní roh) | corner of a cut-out shape (bed, channel), rounded with BedRound |
| outer corner (vnější roh) | protruding corner of material (block between channels), rounded the same as the inner one |
| dead end (slepý konec) | piece of channel that leads nowhere (nothing leads off the remote) |
| switch (vypínač) | power switch, XA007 |
| rocker (kolébka, přepínač) | three-position switch XA010 |

## Template

```
Goal: (what it should look like in the end)
Must hold: (min. wall, what solid, what free)
Parts: (where the connectors are, where the cables run)
Not needed: (what to leave out)
May change: (what is fixed and what is not)
Reference: (screenshot with a drawing, link to a model, e.g. MalcTheOracle)
Check: preview / straight to Fusion
```
