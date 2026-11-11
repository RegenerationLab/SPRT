# Build files

Everything needed to build the pellet conveyor, the boxes and the trays.

**Open `Build_Guide.pdf` first.** It goes through the build step by step,
with photos. The other files are what the guide refers to.

## What is in this folder

| File or folder | What it is |
|---|---|
| `Build_Guide.pdf` | the build guide: baseboard, pulley, rollers, belt, motor, Arduino shield, electronics enclosure, first power-on |
| `Build_Guide.docx` | the same guide as an editable Word file |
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
3. Print the parts in `3d_models\stl\`.
4. Build the conveyor and wire the electronics as the guide shows.
5. Put the program on the Arduino (main guide, Stage 1).

## The parts to print

All files are in `3d_models\stl\`. The "Note" column repeats what the file
name itself says; an empty cell means the name carries no note.

### Conveyor

| File | What it is | Note |
|---|---|---|
| `Timing Gear Pipe Fitting (Print in HQ).stl` | the fitting that joins the timing gear to the pulley pipe | print in high quality |

### Box

| File | What it is | Note |
|---|---|---|
| `Box Stand.stl` | stand for a box; print it as is | |
| `Box Reference Indicator (print in HQ).stl` | reference indicator for a box | print in high quality |
| `Backstop (optional).stl` | backstop for a box | optional |
| `Camera Box Mount.stl` | mount that holds the camera on a box | |
| `Camera Box Mount Lock.stl` | lock for the camera box mount | |
| `Camera Box Mount Lock with Backstop Clip.stl` | the same lock with a clip for the backstop | |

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
