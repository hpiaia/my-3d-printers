# Models

Everything in this folder except this guide is ignored by Git: models, exports and G-code stay on the owner's machine, with **no copy on GitHub**. Back them up separately if they matter.

One folder per part, in kebab-case, for example `models/blender-knob/`:

| File | What it is |
|---|---|
| `part.ofb` | ClassCAD source with its features. **Always save it**: it is the file to edit later. |
| `part.stl` | Mesh for slicing, already in the print orientation |
| `part.step` | Exact geometry, for other CAD programs (optional) |
| `part-s1-petg.gcode` | Sliced file: part, printer, material |
| `something-fit-test.*`, `something-gauge.*` | Small test pieces for the fit |

## ClassCAD MCP
Parts are modelled with the [ClassCAD MCP](https://github.com/awv-informatik/classcad-ai), which runs on this machine and exports STL, STEP and OFB. It needs Node.js 20+ and a free classcad.ch account.

- **Claude Code:** `.claude/settings.json` enables the `classcad` plugin (MCP server and skill). Accept it when Claude Code asks to trust the folder.
- **Codex:** `.codex/config.toml` starts the server with `npx`. Codex only reads it once the project is trusted.
- **Sign-in:** once per machine. If a tool answers "Sign-in required", call `login` and show the owner the link.

Do not add a `.mcp.json` for ClassCAD as well: Claude Code would then have the server twice.

## From request to STL
1. **Get the measurements.** Photos show the shape, but not dimensions precise enough for a fit. Ask for the few that matter, in simple words, with a letter for each and a small drawing of where to measure. The owner has a caliper. Measure the part that is still whole, such as the shaft, not the broken hole.
2. **Use every detail the owner mentions.** If one seems unnecessary or unclear, ask; do not leave it out. State what was estimated.
3. **Read the docs in one call:** `recipes/verification` always, the recipe for the job (`recipes/parametric-part` for most parts), `DATA` and the methods needed.
4. **Model with named expressions** (`shaftD`, `clearance`), so a dimension can change without a rebuild. Pass `drawing: "new"` first, then reuse the id it returns.
5. **Check it.** Compare the volume with the expected value, look at a section through the inside, and send the owner a render.
6. **Export.** Set fine facets before the STL, then save OFB and STL with absolute paths:
   ```js
   await api.v1.common.setFacetingParameters({ angleTol: 0, chordHeightTol: 0.01 })
   ```
   Check that the mesh is closed and sits in the print orientation. `slice.py` does not rotate it.
7. **Render the thumbnail** with `snapshot`, using `outDir`. Every G-code needs one.

Save the OFB after every change. The ClassCAD session can restart and close all drawings; load the OFB to continue. The app link changes too, and anyone who has it can edit the model, so do not write it in this repository.

## Fits
- **Test the fit first.** Before a long print, make a small piece with only the part that has to fit. For a hole, put several clearances in one piece and mark them with dots. Print only the area in question.
- Starting point for a shaft in a hole: 0.1, 0.2 and 0.3 mm on the diameter. No result has been recorded yet; write it here when there is one.
- A curved wall relief taken from photos needs a printed gauge, and probably a second one. The first switch cover gauge (2026-12-29) looked good at a glance, but zooming in showed gaps of up to about 1.5 mm in the valleys and one ripple missing. Do not add clearance to a relief that is meant to touch: the 0.5 mm added there only opened gaps.
- To correct such a gauge, photograph it held against the wall from both sides, close up. Its known outline gives the scale: straighten the photo with it and measure from its edge to the contact shadow. Zoom in before saying that something fits.
- Make a relief gauge a full side view of the final part: same length, same front height. The second switch cover gauge fitted better, but it was shorter and deeper than the cover, so it could not show whether the cover hides the hole or how far it stands out. Check small ripples with the owner: one that was read from the photos (0.65 mm) did not exist.
- If the owner gives an exact size "without clearance", use that size and say what it may cause.
- Prefer shapes that need no support, and put the visible face on the bed when it is flat.
- Put walls around a loaded hole: the knob uses 5.

Next step: [slice and print](../docs/printing.md).
