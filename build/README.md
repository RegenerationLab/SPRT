# Build files

Everything needed to build the pellet conveyor, the boxes and the trays.

**Open `Build_Guide.pdf` first.** It goes through the build step by step,
with photos. The other files are what the guide refers to.

## What is in this folder

| File or folder | What it is |
|---|---|
| `Build_Guide.pdf` | the build guide: baseboard, pulley, rollers, belt, motor, Arduino shield, electronics enclosure, first power-on, and assembling the reaching box |
| `Build_Guide.docx` | the same guide as an editable Word file |
| `Device_Animation.mp4` | a one-minute animation of the finished device: the conveyor, four boxes with their camera holders, and the trays passing the slits. Watch it first to see what you are building |
| `Device_Animation.gif` | a smaller, double-speed copy of the animation, shown at the top of the main page |
| `Parts_List.xlsx` | the parts to buy: item, quantity, price, size, retailer, catalog number, notes and a link. Items marked `*` are the Arduino electronics. The letters (A) to (E) in front of the bolts, nuts and washers match the hole letters in the guide and in the drilling diagram |
| `Conveyor_Build_Diagram.png` | the drilling diagram for the baseboard, dimensions in mm, holes lettered A to D |
| `3d_models\stl\` | the files to 3D print, one per part (table below) |
| `3d_models\fusion360\` | the editable design files (Autodesk Fusion 360, `.f3d` and `.f3z`) |
| `3d_models\renders\` | pictures of the Flat, Recessed and Pillar trays (`Flat.png`, `Recessed.png`, `Pillar.png`) |

The Arduino programs and the wiring diagram are not in this folder. They are
in [`..\conveyor_arduino\`](../conveyor_arduino/): one folder per program, and
`Wiring_Diagram.fzz`, which opens in the free program Fritzing. How to put a
program on the Arduino is in Stage 1 of the main guide,
[`..\README.md`](../README.md).

## Order of work

1. Read `Build_Guide.pdf`.
2. Buy the parts in `Parts_List.xlsx`.
3. Order the acrylic panels for the boxes (cut list below).
4. Print the parts in `3d_models\stl\`.
5. Build the conveyor, wire the electronics and assemble the boxes as the
   guide shows.
6. Put the program on the Arduino (main guide, Stage 1).

## The box panels to order

The reaching box is not printed. It is made of flat acrylic panels, bought
cut to size from any supplier of cut-to-order acrylic sheet. Every panel is
a plain rectangle of 1/4 in (6.35 mm) sheet: there are no holes, slots or
notches to cut. One box takes eight panels:

| Panel | How many | Size (in) | Size (mm) |
|---|---|---|---|
| Side | 3 | 8 x 6 | 203.20 x 152.40 |
| Rear | 1 | 8 1/4 x 3 1/2 | 209.55 x 88.90 |
| Bottom | 1 | 6 x 3 1/2 | 152.40 x 88.90 |
| Right front | 1 | 8 1/4 x 2 5/16 | 209.55 x 58.74 |
| Left front | 1 | 8 1/4 x 1 | 209.55 x 25.40 |
| Top | 1 | 3 1/2 x 2 1/4 | 88.90 x 57.15 |

The assembled box is 3 1/2 in wide, 6 1/2 in deep and 8 1/2 in high
(88.90 x 165.10 x 215.90 mm). How the panels go together (the same steps
are section 2 of the build guide):

- **Rear** stands upright at the back, the full width and height of the box.
- **Bottom** lies flat in front of the rear panel.
- **The three sides** stand on the bottom panel, against the rear panel,
  with their 6 in edge running front to back: one at the left edge, one at
  the right edge, and one as an inner divider 3/4 in (19.05 mm) in from the
  left edge. This leaves a narrow compartment 1/2 in (12.70 mm) wide on the
  left and the main chamber, 2 1/4 in (57.15 mm) wide, on the right. The
  divider is what restricts the mouse to reaching with one limb; built this
  way the box restricts reaching to the right limb.
- **Left front and right front** stand upright at the front, against the
  front edges of the bottom and side panels. The left front is flush with
  the left edge of the box. The gap between the two front panels is the
  reaching slit, about 4.6 mm wide, and its left edge lines up with the
  chamber face of the divider.
- **Top** is not joined to the box. It is a loose cover plate, laid across
  the top when a mouse jumps instead of doing the task.
- **For a left-limb box**, build the mirror image: front panels the other
  way around, the divider 3/4 in from the right edge, and a mirrored print
  of the camera holder (`Camera Box Mount.stl`).
- Optional: a small cube of plastic, cut by hand to about
  4.6 x 6.35 x 6.35 mm, can be pushed into the foot of the slit so that the
  slit starts at the level of the chamber floor.

How each printed piece goes onto the box is in section 2 of the build guide,
with pictures.

These sizes come from `3d_modelsusion360\Box Model v17.f3d`, which shows
the assembled box. The words engraved on the panels in that model (SIDE,
REAR and so on) are labels only and do not need to be cut.

## The parts to print

All files are in `3d_models\stl\`. The "Note" column repeats what the file
name itself says; an empty cell means the name carries no note.

### Conveyor

| File | What it is | Note |
|---|---|---|
| `Timing Gear Pipe Fitting (Print in HQ).stl` | the fitting that joins the timing gear to the pulley pipe | print in high quality |

### Box (the printed add-ons; the box itself is acrylic, see above)

| File | What it is | Note |
|---|---|---|
| `Box Stand.stl` | stand that the box sits on | |
| `Box Reference Indicator (print in HQ).stl` | the reference mark the analysis measures from; goes on the outside of the left front panel, beside the slit | print in high quality |
| `Backstop (optional).stl` | thin sheet that stands across the chamber and shortens it, to keep the mouse in the camera's view | optional |
| `Camera Box Mount.stl` | the camera holder; presses onto the tops of the two outer side panels | |
| `Camera Box Mount Lock.stl` | lock that keeps the camera holder from being moved by accident; it does not need to grip tightly | print 2 per box, or 1 if the backstop is used |
| `Camera Box Mount Lock with Backstop Clip.stl` | the same lock with a clip that holds the backstop | print 1 per box, only if the backstop is used |

### Trays

| File | What it is | Note |
|---|---|---|
| `Easy Tray.stl` | Easy tray | |
| `Flat Tray.stl` | Flat tray | |
| `Recessed Tray.stl` | Recessed tray | |
| `Pillar Tray.stl` | Pillar tray | |

### Tray loaders

| File | What it is | Note |
|---|---|---|
| `Easy Tray Loader - Millet Seed.stl` | loader for the Easy tray | for millet seed |
| `Flat Tray Loader - Millet Seed.stl` | loader for the Flat tray | for millet seed |
| `Flat Tray Loader - Pellets.stl` | loader for the Flat tray | for pellets |
| `Pillar Tray Loader - Millet Seed.stl` | loader for the Pillar tray | for millet seed |
| `Pellet Tray Loader - Millet Seed.stl` | tray loader | for millet seed |

There is no print file for a Recessed tray loader. Its design file is
`3d_models\fusion360\Recessed Loader v1.f3d`; export an STL from it in
Fusion 360.

### Electronics

| File | What it is | Note |
|---|---|---|
| `Electronics Enclosure.stl` | the enclosure for the Arduino and its shield | |

## Colors and pellets, if you use the supplied tracking model

The trained DeepLabCut model in `..\dlc_model\` learned from videos of one
setup, so it expects what that setup looked like:

- **Trays: print them in black.**
- **Reference print: red.** Print it in a reddish color, or paint it red
  (red nail polish works).
- **Mice: dark fur.**
- **Pellet: millet seed.** The tray loaders named "Millet Seed" are the
  ones for it.

With other colors or another pellet the model may not find the tray, the
reference mark, the pellet or the paw reliably.

## Print settings

The guide gives two instructions and no layer height or infill:

- "3D Print the included files in ABS. Higher quality settings are better."
  (`Build_Guide.pdf`, page 1)
- For the pipe fitting on the pulley: "Use a FDM 3D printer to print the
  pipe-cap model in the strongest material easily accessible to you."
  (`Build_Guide.pdf`, page 3)

## Changing a part

The files in `3d_models\fusion360\` are the editable sources of the print
files. Open one in Autodesk Fusion 360 (**File > Open > Open from my
computer**), change it, and export a new STL.
