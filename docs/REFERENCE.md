# Reference

Detail that would interrupt the main guide. Start with
[../README.md](../README.md); come here when it sends you.

## What is in the repository

```
README.md                   the guide
requirements.txt            Python packages (see the comments inside)
setup_aspa.py               setup helper (added for the release)
docs/REFERENCE.md           this file
App/                        the ASPA App
  aspa.py                   GUI entry point (the window)
  aspa.ui                   Qt Designer layout loaded by aspa.py
  video_dict.txt            group letter -> group folder name map, read by aspa.py at start-up
  core/
    frame_processor.py      reach detection driver; also the batch entry point
    action_detector.py      groups frames into swipes, tray movement, pellet numbering
    swipe_info.py           per-swipe measures and per-video summary
    frame_info.py           reads the DeepLabCut csv
    stats.py                GUI plots and filters
    video_player.py         GUI video display
    df_viewer.py            table viewer
    progressbar.py          GUI progress bar
  usercontrols/
    checkable_combobox.py   GUI widget
Data/                       one example video with its DeepLabCut csv (a pre-injury session)
  20220217_D03_P2.mp4                                             (23 MB)
  20220217_D03_P2DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv   (20 MB)
Summaries/
  summary_X.xlsx            TEMPLATE of the batch run's summary table; two fictitious rows (animal "X01", year 2000)
Human observed/Others/
  Test Type Date Ranges.xlsx   TEMPLATE of the test-date table the GUI reads; two fictitious rows (group "X", year 2000)
build/                      everything needed to build the conveyor, boxes and trays
  README.md                 index of the folder, with a table of every printable part
  Build_Guide.pdf           step-by-step build guide with photos (Build_Guide.docx is its editable source)
  Parts_List.xlsx           parts to buy, with sizes and links
  Conveyor_Build_Diagram.png   baseboard drilling diagram (dimensions in mm)
  3d_models/
    stl/                    print files, one per part
    fusion360/              editable Fusion 360 design files (.f3d, .f3z)
    renders/                rendered pictures of the Flat, Recessed and Pillar trays
conveyor_arduino/           Arduino sketches that drive the pellet conveyor (one folder per sketch, as the Arduino IDE requires)
  DM542_Behavior_Pattern_Working_Rack1/    testing pattern, step counts calibrated for rack 1
  DM542_Behavior_Pattern_Working_Rack2/    testing pattern, step counts calibrated for rack 2
  DM542_training_pattern_working/          training pattern
  DM542_short_training_pattern_working/    training pattern with shorter, more frequent pellet presentations
  Wiring_Diagram.fzz                       Fritzing wiring diagram
obs/
  8_Animal_Profile/basic.ini        OBS Studio profile: 1920 x 1080 canvas and output, 60 frames per second
  8_Animal_Scene_Collection.json    OBS Studio scene collection: 8 camera sources in a 4 x 2 layout
  MouseBackground.jpg               the alignment grid image used as the scene background (1920 x 1080)
video_cropper/
  crop.py                   cuts an 8-animal recording into 8 single-animal videos, once
  modified_crop.py          the later, scheduled version: crops daily, then moves the results on
  README.txt                original install and use notes for crop.py
dlc_runner/
  MSA.py                    scheduled runner: moves new videos in, runs DeepLabCut, moves the results out, every day
  analysis_video.py         the same DeepLabCut call, run once
dlc_model/                  DeepLabCut project, trimmed to what analysis needs, plus the training and evaluation records
  config.yaml
  dlc-models/iteration-0/MSA - V1Mar3-trainset95shuffle1/
    train/pose_cfg.yaml
    train/snapshot-1030000.data-00000-of-00001   (96 MB)
    train/snapshot-1030000.index
    train/snapshot-1030000.meta
    train/learning_stats.csv                     training log: iteration, loss, learning rate
    test/pose_cfg.yaml
  evaluation-results/iteration-0/
    CombinedEvaluation-results.csv               training iterations and mean error on training and test frames
    MSA - V1Mar3-trainset95shuffle1/DLC_resnet50_MSA - V1Mar3shuffle1_1030000-results.csv   the same row
  training-datasets/iteration-0/UnaugmentedDataSet_MSA - V1Mar3/
    CollectedData_LF.csv                         positions labeled by hand
    Documentation_data-MSA - V1_95shuffle1.pickle   which frames were for training and which for testing
reach_analysis/
  1.py                      step 1: finds the pellet in the video images, writes <video>.cvpcsv
  2.py                      step 2: reads csv + cvpcsv, writes <video>.xlsx and the verification files
  ExcelMergeTool.py         combines the per-video .xlsx files of a folder into one table (output.xlsx)
```

Not included: the images of the labeled frames, and videos other than the
one example. How the network was trained and evaluated is in the README,
"Model training and evaluation".

The network is a ResNet-50, single animal, 9 body parts: Reference, Pellet,
Pillar, RightHand, Nose, RightEar, LeftEar, LeftFoot, TailBase.

## Paths you must set

The setup helper fills in every row marked "helper". Rows marked "by hand"
are yours to edit in Notepad. A placeholder is the text in angle brackets.

| File | Placeholder or variable | Set it to | Who |
|---|---|---|---|
| `dlc_model/config.yaml`, `dlc_runner/MSA.py`, `dlc_runner/analysis_video.py`, `video_cropper/modified_crop.py`, `obs/8_Animal_Scene_Collection.json`, `train/pose_cfg.yaml` | `<path-to-this-repo>` | the top folder of the repository | helper |
| `obs/8_Animal_Profile/basic.ini` | `<path-to-recording-folder>` | where OBS Studio saves recordings (`1_recordings`) | helper |
| `dlc_runner/MSA.py`, `video_cropper/modified_crop.py` | `<path-to-videos-waiting-for-analysis>` | where cropped videos wait (`2_waiting_for_deeplabcut`) | helper |
| `dlc_runner/MSA.py`, `dlc_runner/analysis_video.py` | `<path-to-dlc-input-folder>` | the folder DeepLabCut analyzes (`3_deeplabcut_input`) | helper |
| `dlc_runner/MSA.py`, `App/core/frame_processor.py` (`folder_path` in `generate_dlc_summary()`) | `<path-to-analyzed-videos>` | the folder that holds one sub-folder per group (`4_analyzed_videos`) | helper |
| `video_cropper/modified_crop.py` | `<path-to-cropped-recordings-archive>` | where recordings go after cropping (`5_cropped_recordings_archive`) | helper |
| `App/core/frame_processor.py` (`summary_path` in `update_summary_headers()`) | `<path-to-summary-folder>` | only used by that optional function, which is commented out (`6_results_tables`) | helper |
| `App/core/frame_processor.py` (`manual_scored_file` in `manual_ai_comparison()`) | `<path-to-manual-scores>` | only for that optional function, which is commented out | helper, only if you answer yes to the optional extras |
| `train/pose_cfg.yaml`, `test/pose_cfg.yaml` (`init_weights`) | `<path-to-deeplabcut>` | only needed to train the network; see "Known limitations" in the README | helper, only if you answer yes to the optional extras |
| `App/core/frame_processor.py` | `folders` in `generate_dlc_summary()` | the names of your group sub-folders (the list in the file is the original one) | by hand |
| `App/core/frame_processor.py` | `save_folder` in `generate_group_dlc_summary()` | where the two tables are written; it is `Summaries` under the folder you start the batch from; the folder must already exist | by hand, only if you want another folder |
| `App/video_dict.txt` | one line `letter;group` per group | your own group letters | by hand |

The batch run expects this layout under `folder_path`: any depth of folders,
with the videos and their csv files inside a folder named `Single_Animal`.
The `<group>` in the output file names is the name of the folder that
contains `Single_Animal`.

The helper records what it wrote in `aspa_setup.json` in the top folder, so
that it can be run again to change the folders, or undone with `--undo`. It
never changes `README.md`, `video_cropper/README.txt` or any file not listed
above.

## The conveyor sketches

Each sketch drives two stepper motors through DM542 drivers. The pins are
defined at the top of each sketch: 48 and 46 for the first driver, 44 and 42
for the second, 52 for the buzzer, 50 for the push button. The AccelStepper
library (third-party, not included) also provides `MultiStepper.h`, which the
sketches include. The conveyor has no program on the computer side: a press
of the push button starts one run. As written in the code:

- `DM542_Behavior_Pattern_Working_Rack1` / `_Rack2` (testing): a short beep,
  then the tray is advanced 20 times; at each position there is a beep and a
  30 second wait. After one more advance there is a long beep and a 60 second
  wait, and the tray is moved back 21 steps. The two files differ only in the
  step counts that calibrate each rack.
- `DM542_training_pattern_working`: 10 repetitions of a loop in which the
  same pellet is presented three times (25 second wait each), with the tray
  moved one step on to an empty position for 5 seconds between presentations;
  then a 60 second wait and the tray is moved back 21 steps.
- `DM542_short_training_pattern_working`: the same, but each loop presents
  the pellet five times and each wait is 15 seconds.

## Running DeepLabCut yourself

The two scripts in `dlc_runner/` make this call. You can also type it in a
Python session inside the DeepLabCut environment:

```python
import deeplabcut
deeplabcut.analyze_videos(r"<path-to-this-repo>/dlc_model/config.yaml",
                          [r"<folder-with-single-animal-videos>"],
                          videotype=".mp4", save_as_csv=True)
```

The GUI requires the csv name to end in exactly
`DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv`. The batch run and
`reach_analysis` take the first csv whose name starts with the video name.

## The GUI in detail

### What the GUI reads, and when

It finds every file relative to the folder it is started from, which must be
the top folder.

| What | When | If it is missing |
|---|---|---|
| `App/aspa.ui`, `App/video_dict.txt` | start-up | the program stops |
| `Human observed/Others/Test Type Date Ranges.xlsx` | start-up | an error is printed and the program stops (with no video in `Data/` a window may open, but nothing in it works) |
| `Summaries/` with at least one `.xlsx` table in it | start-up (every `.xlsx` in the folder is read) | the same |
| `Data/` and the `.mp4` files under it (any sub-folder depth) | start-up, to fill the video list | the window opens with an empty video list and a message is printed |
| `<video name>DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv` beside the video | when a video is chosen (the first one at start-up) | error printed; at start-up the program stops |

It writes `swipe_analysis.xlsx` (Save button) and `pellet_loc.txt` (every
swipe detection) into the folder it was started from. An error in one action
is printed in the command prompt as a "Traceback" and the window stays open.

### The parts of the window

- **Video list** (top): every `.mp4` found under `Data/`. Choosing one loads
  its csv, detects the swipes and opens the video.
- **Frame Viewer**: the video frames, the plot of the detected swipes, and
  the detection settings (Pellet pos thr, Min Frames, Std Frames, Std.
  Motion, Adjacent thr, RH Conf, Swipe threshold, Frame start, Frame End).
  **Detect swipes** runs the detection again with the settings shown.
- **Deep Lab Cut Results**: the DeepLabCut rows of the frames that belong to
  a swipe. Selecting a row shows that frame.
- **Swipe Analysis**: one row per swipe. Selecting a row shows that swipe's
  frame. **Save** writes this table to `swipe_analysis.xlsx`.
- **Statistics > Table**: the contents of `Test Type Date Ranges.xlsx`, with
  filter boxes above it.
- **Statistics > Plots**: plots of the summary tables in `Summaries/` (choose Swipe
  feature, Plot type, Plot Group).

### The example video

`Data/20220217_D03_P2.mp4` is a pre-injury session: date 17 February 2022,
animal D03, tray P2. It is 480 x 540 pixels, 60 frames per second, 38,513
frames (about 10.7 minutes). The example pair can be deleted; if `Data/`
holds no video the window still opens, with an empty list.

### The two template spreadsheets

Both hold fictitious rows only, so that the GUI can start. The batch run
needs neither.

- `Human observed/Others/Test Type Date Ranges.xlsx` - one sheet, one row per
  group per test day, with these column headers (spelled exactly so):
  `Animal Group` (the letters that animal ids start with), `Injury Type`,
  `Test Date` (a real Excel date), `Test Type`, `Test Number`, `Test Name`,
  `Test Phase`, `Tray Type`. Type your own rows over the two example rows.
  It must keep at least one row with a date.
- `Summaries/summary_X.xlsx` - has the columns of the `summary_<group>.xlsx` table
  that the batch run writes. Once the batch run has written your own tables
  into `Summaries/`, delete `summary_X.xlsx`. `Summaries/` must always hold at least one
  such table. Every `.xlsx` in `Summaries/` is read at start-up, so large tables
  there make the GUI slower to open.

### `video_dict.txt`

It maps the first character of the animal id in a video name to a group name
(`A;OptA` ... `M;M`, `ABS1;ABS1` ...). A video whose animal id starts with a
character not in this file cannot be loaded in the GUI.

## Files written by `reach_analysis`

| File | Where | Contents |
|---|---|---|
| `<video>.cvpcsv` | beside the video | tab-separated, one row per video frame: `x_dis`, `pellet_idx`, `pellet_x`, `pellet_y`, `accumulated_delta`, `same_counter`, `change_counter`, `roiCnt_list` |
| `cvpLog.txt` | the folder `1.py` was started from | one line per video that failed; only written when something fails |
| `<video>.xlsx` | beside the video | one row per reach (columns in the README) |
| `verification/<video>.xlsx` | the folder `2.py` was started from | the same table |
| `verification/<video>_summary.txt` | same | one line per pellet position (`untouched`, `displaced`, `eaten`), `Attention`, `pellet_center_x`, `pellet_center_y` |
| `verification/<video>_summary.png.png` | same | one small image per pellet position with its status written on it (the double ending is how the script names it) |
| `verification/<video>_summary.csv` | same | tab-separated: `pellet`, `last_clear_frame`, `window_text`, `pell_loc`, `Img` |

`1.py` skips a video that already has a `.cvpcsv`. `2.py` skips the three
summary files of a video when all three already exist, and always rewrites
the two `.xlsx` files.
