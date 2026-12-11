# Kettle Bell

Started 2026-11-30. Workflow: SVG Creation.

## Goal

- Create aligned two-color SVG layers for the Citadel Strength & Wellness kettlebell logo.
- Working height: 70 mm, the workflow default for a project without a specified size.
- Black: kettlebell silhouette, center disk, and lettering. White: badge ring, castle, and lettering counters.
- Keep the logo and its lettering. Remove the exterior background and the white fill in the handle opening.

## Versions

| Version | Date | What changed | Command |
|---|---|---|---|
| KettleBell_v1 | 2026-11-30 | Initial 50.69 x 70 mm trace. Checker showed a residual white edge. | `python -I 'Projects/Workflow/SVG Creation/image_to_layers.py' 'Projects/SVG/Kettle Bell/Images/KettleBell.jpg' 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v1' --name KettleBell --colors 'Black=#1B191A,White=#FEFCFD' --height-mm 70 --bg color --cut-hole '375,275' --debug 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v1/_labels.png'` |
| KettleBell_v2 | 2026-11-30 | Pure black and white at 50.58 x 70 mm. Removed the white edge. The checker flagged a gap in the A counter. | `python -I 'Projects/Workflow/SVG Creation/image_to_layers.py' 'Projects/SVG/Kettle Bell/Images/KettleBell.jpg' 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v2' --name KettleBell --colors 'Black=#000000,White=#FFFFFF' --height-mm 70 --bg color --cut-hole '375,275' --bg-tol 45 --flat 2 --flat-skip Black --debug 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v2/_labels.png'` |
| KettleBell_v3 | 2026-11-30 | Raised background tolerance and preserved the letter counters. Verified at 50.64 x 70 mm with a transparent exterior and handle opening. Checker found zero slivers, 0.07% overlap, and four details under 0.3 mm². | `python -I 'Projects/Workflow/SVG Creation/image_to_layers.py' 'Projects/SVG/Kettle Bell/Images/KettleBell.jpg' 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v3' --name KettleBell --colors 'Black=#000000,White=#FFFFFF' --height-mm 70 --bg color --cut-hole '375,275' --bg-tol 54 --debug 'Projects/SVG/Kettle Bell/Drafts/KettleBell_v3/_labels.png'` |

## Final

Approved and finalized on 2026-11-30 from Drafts/KettleBell_v3 to Final/KettleBell. The aligned black and white layers measure 50.64 x 70 mm. The exterior and handle opening are transparent.


