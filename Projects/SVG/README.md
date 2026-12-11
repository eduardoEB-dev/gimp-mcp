# Keychain art (source side)

One folder per design, same layout as the SVG Creation workflow (`G:\gimp-mcp\Projects\Workflow\SVG Creation\SVG_Creation_Workflow.md`):

```
Keychain\
  <Name>\
    Images\            source pictures (png/jpg)
    Drafts\<Name>_vN\  layer sets (one SVG per color + layers.json + _check.png)
    Final\<Name>\      approved layer set  <- input for the 3D build
    PROJECT.md         goal, colors, versions
  Scripts\flatten_keychain.py   old helper: photo -> flat 3-color PNG for Bambu image-to-keychain (not part of the SVG flow)
```

3D build (3MF / STL / Blender): `G:\Blender\blender-mcp\Projects\Workflows\SVG Keychain\Project.md` → outputs `G:\Blender\blender-mcp\Projects\Keychain\<Name>\vN\`.

| Design | State |
|---|---|
| BushLeague | Final = Drafts v2. 3D v1 built (2026-12-02) |
| ShowStoppers | `Images\ShowStoppers.png` + flat PNG drafts (`Drafts\ShowStoppers_flat_v1`, from flatten_keychain.py). No SVG layer set yet → SVG Creation first |
