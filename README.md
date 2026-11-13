# SPRT - automated single pellet reaching: conveyor, recording and analysis

![Animation of the device: a conveyor carries trays of pellets past the slits of four reaching boxes, each with a camera above it](build/Device_Animation.gif)

*The device in motion (shown at double speed). The full-quality one-minute
video is [build/Device_Animation.mp4](build/Device_Animation.mp4), and how to
build it is in [build/](build/).*

This repository holds everything needed to run the automated single pellet
apparatus (ASPA): the programs for the pellet conveyor, the recording setup,
and the code that turns overhead videos of mice reaching for pellets into
tables of results. You get one row per reach (its outcome, size, speed and
duration), one row per session, and what happened to each pellet (eaten,
displaced or untouched). You need the conveyor hardware with eight cameras, and
a Windows PC with Python, FFmpeg, DeepLabCut, the Arduino IDE and OBS Studio
(all free; installing them is described below).

A note on words: this guide says **reach**. The programs and their tables call
the same thing a **swipe**.

Extra detail that would interrupt this guide (the full file list, every folder
setting, the inner workings of the window) is in
[docs/REFERENCE.md](docs/REFERENCE.md).

---

## The whole process at a glance

| # | Stage | Tool (folder) | What comes out |
|---|---|---|---|
| 1 | Build and program the conveyor | `build\` (build guide, parts list, 3D-print files), Arduino IDE, `conveyor_arduino\` | a conveyor that presents pellets when you press its button |
| 2 | Set up recording | OBS Studio, `obs\` | a recording layout with eight camera views in a 4 x 2 grid |
| 3 | Record a session | OBS Studio | one video of eight animals (`.mkv`) |
| 4 | **Name the recording by hand** | you, in File Explorer | `20220217_D01,D02,D03,D04,D05,D06,D07,D08_P1.mkv` |
| 5 | Crop into single-animal videos | `video_cropper\crop.py` | eight videos such as `20220217_D03_P1.mp4` |
| 6 | Track body parts | DeepLabCut, `dlc_runner\`, `dlc_model\` | one `...DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv` beside each video |
| 7 | Score the pellets | `reach_analysis\1.py`, then `2.py` | `<video>.cvpcsv`, then `<video>.xlsx` (one per video) |
| 7b | Combine the per-video tables into one | `reach_analysis\ExcelMergeTool.py` | `output.xlsx`: every video's rows in one table, with date, group, animal and tray columns |
| 8 | Measure the reaches | `App\core\frame_processor.py` (many videos) or `App\aspa.py` (one video, in a window) | `swipe_info_<group>.xlsx` and `summary_<group>.xlsx` |
| 9 | Look at the results | Excel, or the window of `App\aspa.py` | tables and plots |

Stages 7 and 8 are two separate programs that both start from the output of
stage 6. Neither needs the other.

---

## Before you start (one time)

Some words used below:

- A **command prompt** is a window in which you type a line of text and press
  Enter to run a program.
- A **csv** file is a table saved as plain text; Excel can open it.
- A **placeholder** is a stand-in such as `<path-to-this-repo>`. Wherever you
  see text in `<angle brackets>`, type your own folder or name instead,
  without the brackets.
- An **environment** is a separate, named installation of Python. This guide
  uses three, because the programs need different versions of the same
  packages.

### 1. Get the files

Download this repository (on its web page: **Code > Download ZIP**), unzip it,
and put the folder somewhere with a simple name, without `#`, quotes or
brackets in it. That folder is called "the top folder" below. It is the one
that contains `App`, `Data` and `README.md`.

### 2. Install Python (Miniconda)

Install Miniconda from <https://docs.conda.io/en/latest/miniconda.html> with
the default choices. It gives you Python and a command prompt called
**Anaconda Prompt**, which you will find in the Windows Start menu. Use that
prompt for every command in this guide.

To work in the top folder, open Anaconda Prompt and type `cd /d` followed by
the folder in quotes. To get the folder text, click the address bar in File
Explorer and copy it.

```
cd /d "<path-to-this-repo>"
```

### 3. Install the packages for the App

The tests for this repository used Python 3.10. No package versions were
recorded for the original work.

```
conda create -n aspa python=3.10
conda activate aspa
python -m pip install -r requirements.txt
```

Each later session starts with `conda activate aspa`.

### 4. Install the packages for pellet scoring (`reach_analysis`)

These two scripts need an older numpy (below 1.24), because the scikit-video
package they use relies on names that newer numpy removed. Keep them in their
own environment so that the App's packages are not changed:

```
conda create -n aspa_reach python=3.10
conda activate aspa_reach
python -m pip install "numpy<1.24" opencv-python scikit-video pandas tqdm openpyxl
```

### 5. Install FFmpeg

FFmpeg is a free program that cuts and converts video. The cropper and the
pellet scoring both call it. Download a Windows build from
<https://ffmpeg.org/download.html>, unzip it, and add its `bin` folder to the
Windows PATH (the list of folders Windows searches for programs).
[video_cropper/README.txt](video_cropper/README.txt) has click-by-click
instructions. Then open a NEW Anaconda Prompt and check:

```
ffmpeg -version
ffprobe -version
```

Both must print a version. If you see "not recognized", the `bin` folder is
not on the PATH yet.

### 6. Install DeepLabCut

DeepLabCut is a separate program that finds body parts in video. It has its
own installation and its own environment. Follow its official instructions:
<https://deeplabcut.github.io/DeepLabCut/docs/installation.html>.

The network in `dlc_model\` was trained and run with **DeepLabCut 2.2.0.3 on
Python 3.8**. It has also been run with DeepLabCut 2.3.9, which gave the
same tracking apart from rounding differences in a few frames. Inside the DeepLabCut environment, also install the small
package the daily scheduler uses:

```
python -m pip install schedule
```

A graphics card is not required, but DeepLabCut is much slower without one.

### 7. Install the Arduino IDE and OBS Studio

- Arduino IDE: <https://www.arduino.cc/en/software>. Then, in the IDE,
  **Sketch > Include Library > Manage Libraries...**, search for
  `AccelStepper` and click **Install**.
- OBS Studio: <https://obsproject.com>.

### 8. Run the setup helper

The scripts contain placeholders where your own folders belong. The helper
asks where you want to keep your videos, creates the folders and writes them
into the scripts for you. In Anaconda Prompt, in the top folder:

```
conda activate aspa
python setup_aspa.py
```

It asks four questions. Pressing Enter accepts the answer shown in brackets.

```
Working folder [<a folder named ASPA_work beside the top folder>]:
Use these folders? [Y/n]:
Set these up too? [y/N]:
Create the folders and write these settings now? [Y/n]:
```

Pressing Enter four times is the normal choice. You should then see:

- **FOLDERS** - a list of folders marked `created`. Inside your working folder
  these are `1_recordings`, `2_waiting_for_deeplabcut`, `3_deeplabcut_input`,
  `4_analyzed_videos`, `5_cropped_recordings_archive` and `6_results_tables`.
  Inside the top folder it creates `video_cropper\Multi-Animal` and
  `video_cropper\Single_Animal`.
- **FILES** - one line for each placeholder it filled in.
- `Settings saved in aspa_setup.json (run this helper again to change them).`
- **CHECKS** - one line per needed program or file, marked `[OK]` or
  `[MISSING]`. Every `[MISSING]` line is followed by the command that fixes
  it. In the `aspa` environment, `package deeplabcut` and `package schedule`
  are expected to be `[MISSING]`: they live in the DeepLabCut environment.
- **WHAT TO DO NEXT** - a short list of the stages. It names sections of an
  older version of this guide; the table below says where they are now.

| The helper says | Look here |
|---|---|
| 'Workflow', step 0 to step 3 | "Step by step with your own animals", stages 1 to 6 |
| 'How to name your videos' | stage 4 |
| 'Using the GUI' | "Try it with the example first" and stage 8 |
| 'Paths you must set', 'Requirements' | [docs/REFERENCE.md](docs/REFERENCE.md) and "Before you start" |

Other ways to run the helper:

```
python setup_aspa.py --check     only run the checks; changes nothing
python setup_aspa.py --dry-run   show what would happen; changes nothing
python setup_aspa.py --defaults  set up without asking questions
python setup_aspa.py --undo      put the placeholders back (folders are kept)
```

---

## Try it with the example first (10 minutes)

Do this before recording anything. It proves that the installation works. The
repository includes one example session (a single mouse before injury) in
`Data\`.

1. Open Anaconda Prompt in the top folder (it must be the top folder; the
   program finds its files from there) and type:

   ```
   conda activate aspa
   python App\aspa.py
   ```

2. Wait. Nothing appears for a while (about half a minute), because
   the whole DeepLabCut file is read first.
3. A window opens with the example video `20220217_D03_P2.mp4` loaded. Click
   the **Swipe Analysis** tab. Its table has **173 rows**: the
   program found 173 reaches in this session of about 10.7 minutes, and each
   row is one reach with its outcome, breadth, length, area, speed and
   duration. Click a row and the picture jumps to that reach.
4. Click **Save**. A file named `swipe_analysis.xlsx` appears in the top
   folder. Open it in Excel: it holds the same table.

Messages are printed in the Anaconda Prompt window while you work. One error
message ending in `does not match format '%Y%m%d'` is printed every time
reaches are detected. It is a known fault that does not affect the table or
the saved file (see "Known limitations").

If no window opens, read the last lines in the prompt. `No module named ...`
means a package is missing: run `python setup_aspa.py --check` and follow the
`[MISSING]` lines.

---

## Step by step with your own animals

### Stage 1. Build and program the conveyor

**Build it first.** Everything for the build is in the `build\` folder;
[build/README.md](build/README.md) lists every file. Work in this order:

1. Read the build guide, `build\Build_Guide.pdf`. It goes through the
   conveyor and its electronics step by step, with photos, and then the
   assembly of the reaching box.
2. Buy the parts in `build\Parts_List.xlsx`, and order the acrylic panels
   for the boxes from the cut list in [build/README.md](build/README.md).
3. Print the parts in `build\3d_models\stl\` on a 3D printer. The table in
   [build/README.md](build/README.md) says what each file is.
4. Wire the electronics as the guide shows. The same wiring is drawn in
   `conveyor_arduino\Wiring_Diagram.fzz`.
5. Put the program on the Arduino, as described below.

**You need:** the conveyor with two stepper motors on DM542 drivers, a buzzer,
a push button and an Arduino board that has pins 42 to 52 (an Arduino Mega
has them; the sketches do not name a board). The wiring is drawn in
`conveyor_arduino\Wiring_Diagram.fzz`, which opens in the free program
Fritzing.

**Do this:**

1. In the Arduino IDE, **File > Open** and choose the sketch (the Arduino word
   for a program) for your kind of session:
   - testing: `DM542_Behavior_Pattern_Working_Rack1` or `..._Rack2` (the same
     program, calibrated for two different conveyors);
   - training: `DM542_training_pattern_working`, or
     `DM542_short_training_pattern_working` for shorter, more frequent
     pellet presentations.
2. Choose your board under **Tools > Board** and its connection under
   **Tools > Port**.
3. Click **Upload**.
4. Press the push button on the conveyor to start one run.

**You should see** (with the testing sketch): a short beep, then the tray moves on 20 times. At each
position there is a beep and a 30 second wait. After the last position there
is a long beep, a 60 second wait, and the tray returns to the start.

**If it goes wrong:**

- `AccelStepper.h: No such file` when uploading: the AccelStepper library is
  not installed (see "Before you start", part 7).
- The tray stops between pellet positions: the step counts in `moveForward()`
  and `moveBackward()` at the top of the sketch are the calibration for the
  original conveyors. Change them for yours.

What each sketch does in detail is in [docs/REFERENCE.md](docs/REFERENCE.md).

### Stage 2. Set up recording (once)

**You need:** OBS Studio, eight USB cameras, and the setup helper already run
(it writes your folders into the two OBS files, so import them afterwards).

**Do this:**

1. In OBS Studio: **Profile > Import**, choose the folder
   `obs\8_Animal_Profile`.
2. **Scene Collection > Import**, choose `obs\8_Animal_Scene_Collection.json`.
3. Select both: **Profile > 8 Animal Profile**, and the imported scene
   collection in the **Scene Collection** menu.
4. The camera sources are named `1` to `8`. They still point to the cameras
   of the original PC. Double-click each source and choose your own camera.
5. Move each camera until its animal sits inside its own cell of the grid
   picture (`obs\MouseBackground.jpg`, the source named `Alignment Grid`).
   The cropper cuts exactly along that grid.
6. Make every box look the same. The camera has to be in the identical
   position on each box (the camera holder and its locks are there to keep
   it from being moved by accident), and each view has to be set up in OBS
   Studio so that the box sits in the same place in its cell as in every
   other cell. The analysis treats all boxes alike, so a view that is
   shifted or scaled differently gives measurements that do not compare.

**You should see:** a 1920 x 1080 picture, 60 frames per second, with eight
camera views in four columns and two rows. Under **Settings > Output**, the
recording path is the `1_recordings` folder the helper created.

**If it goes wrong:**

- The grid picture is missing: you imported before running the setup helper.
  Run the helper, then import the scene collection again.
- Recording will not start: the profile asks for the NVIDIA video encoder
  (`nvenc`). On a PC without an NVIDIA graphics card, choose another encoder
  under **Settings > Output**.

### Stage 3. Record a session

**You need:** stages 1 and 2 done, animals in place, pellets loaded.

**Do this:** click **Start Recording** in OBS Studio, press the conveyor's
push button, and click **Stop Recording** after the long beep and the wait
that follows it.

**You should see:** a new `.mkv` file in `1_recordings`, named by OBS with the
date and time of recording.

**If it goes wrong:** if the file has a different ending than `.mkv`, set the
recording format to `mkv` under **Settings > Output**. The cropper expects
`.mkv`.

### Stage 4. Name the recording

**You need:** the recording, and a note of which animal was in which position
and which tray this was.

**Do this:** rename the file by hand, exactly as described below, then move it
into `video_cropper\Multi-Animal\`.

#### How to name your videos (the tools will not work otherwise)

Every later stage reads information out of the FILE NAME by counting
characters, so the name must follow this pattern exactly.

```
YYYYMMDD_A01,A02,A03,A04,A05,A06,A07,A08_P1.mkv
```

| Part | Rule | Example |
|---|---|---|
| Date | exactly 8 digits, year month day | `20220217` |
| `_` | one character | `_` |
| Eight animal ids | each exactly 3 characters, with one character (a comma) between them | `D01,D02,D03,D04,D05,D06,D07,D08` |
| `_` | one character | `_` |
| Tray label | 2 characters: tray type letter and the number of that tray run on that day | `P1` |
| Extension | `.mkv` | `.mkv` |

The ORDER of the eight ids says where each animal is in the picture. The
cropper cuts the 1920 x 1080 picture into eight cells of 480 x 540 and gives
each cell the id in the matching position:

```
+------+------+------+------+
| 1st  | 2nd  | 3rd  | 4th  |   top row, left to right
+------+------+------+------+
| 5th  | 6th  | 7th  | 8th  |   bottom row, left to right
+------+------+------+------+
```

If a position is empty, still write a 3-character id there. Otherwise every id
after it is read from the wrong characters.

The first character of an animal id names the animal's group. The App looks
the group up in `App\video_dict.txt`, which has one line per group in the form
`letter;group` (for example `D;OptD`). If your ids start with a letter that is
not in that file, open it in Notepad and add a line.

**You should see:** a name of exactly this shape, for example
`20220217_D01,D02,D03,D04,D05,D06,D07,D08_P1.mkv`.

**If it goes wrong:** nothing checks the name at this stage. A wrong name
shows up later as single-animal videos with odd names (stage 5). Count the
characters again.

### Stage 5. Crop into single-animal videos

**You need:** named recordings in `video_cropper\Multi-Animal\`, an empty
`video_cropper\Single_Animal\`, and FFmpeg.

**Do this - simple option (crop now, once):**

```
conda activate aspa
cd /d "<path-to-this-repo>\video_cropper"
python crop.py
```

**Do this - automatic option (crop every day):**

```
conda activate aspa
python -m pip install schedule
cd /d "<path-to-this-repo>\video_cropper"
python modified_crop.py
```

Leave that window open; closing it stops the schedule. Every day it crops
everything in `Multi-Animal` at 13:00, moves the single-animal videos to
`2_waiting_for_deeplabcut` at 16:00, and moves the original recordings to
`5_cropped_recordings_archive` at 17:30. The times are written near the end of
the file.

**You should see:** eight `.mp4` files per recording in
`video_cropper\Single_Animal\` (simple option), each named like this:

```
YYYYMMDD_A01_P1.mp4        for example  20220217_D03_P2.mp4
```

That is an 8-digit date, `_`, a 3-character animal id, `_` and a 2-character
tray label: 15 characters before `.mp4`. Later stages use exactly those 15
characters, so do not rename these files.

**If it goes wrong:**

- `'ffmpeg' is not recognized`: FFmpeg is not on the PATH ("Before you
  start", part 5).
- FFmpeg asks `Overwrite? [y/N]`: a recording from last time is still in
  `Multi-Animal`. With the simple option, move recordings out of
  `Multi-Animal` once they are cropped.
- The new files have odd names: the recording was not named as in stage 4.
- Automatic option: if a move fails, the script says nothing. Check the
  folders.

### Stage 6. Track body parts with DeepLabCut

**You need:** the single-animal videos, and the DeepLabCut environment.

**Do this - simple option (analyze now, once):**

1. Move the videos from `video_cropper\Single_Animal\` into
   `3_deeplabcut_input`.
2. In Anaconda Prompt:

   ```
   conda activate <your DeepLabCut environment>
   cd /d "<path-to-this-repo>\dlc_runner"
   python analysis_video.py
   ```

**Do this - automatic option (analyze every day):**

```
conda activate <your DeepLabCut environment>
cd /d "<path-to-this-repo>\dlc_runner"
python MSA.py
```

Leave that window open. Every day at 17:00 it moves everything from
`2_waiting_for_deeplabcut` into `3_deeplabcut_input`, at 17:35 it analyzes
that folder, and at 12:00 it moves everything from `3_deeplabcut_input` to
`4_analyzed_videos`. Together with the automatic cropper, a recording put in
`Multi-Animal` before 13:00 is in `4_analyzed_videos` by noon the next day if
the analysis has finished by then.

**You should see:** beside
each video, a file whose name is the video name followed by
`DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv`, plus `.h5` and `.pickle`
files that DeepLabCut writes for itself. Do not rename the csv.

**Then sort the results into group folders.** The next stages expect this
layout, which you make by hand in File Explorer:

```
4_analyzed_videos\
    <group>\                 one folder per group, for example OptD
        Single_Animal\       the videos and their csv files, side by side
```

**If it goes wrong:**

- `No module named deeplabcut`: you are not in the DeepLabCut environment.
- DeepLabCut stops while loading the project: check that `project_path` in
  `dlc_model\config.yaml` is the full path of the `dlc_model` folder on your
  computer (the setup helper writes it for you).

### Stage 7. Score the pellets (`reach_analysis`)

This stage tells you what happened to each pellet and gives one table of
reaches per video.

**You need:** a folder with single-animal videos and their DeepLabCut csv
files side by side (for example one `Single_Animal` folder), the `aspa_reach`
environment, and FFmpeg. The two scripts have no folders to set: they work on
the folder you start them from, including its sub-folders.

**Do this:** go to the folder that holds the videos, then run step 1 and
step 2 from there:

```
conda activate aspa_reach
cd /d "<the folder with your videos and csv files>"
python "<path-to-this-repo>\reach_analysis\1.py"
python "<path-to-this-repo>\reach_analysis\2.py"
```

(Copying `1.py` and `2.py` into that folder and typing `python 1.py`, then
`python 2.py`, does the same.)

`1.py` reads every picture of every video, so it is slow. A video that
already has its `.cvpcsv` is skipped, so you can stop and start again.

**You should see:**

- after `1.py`: beside each video, a file `<video>.cvpcsv` (a table of where
  the pellet is in each picture, and the number of the pellet position);
- after `2.py`: beside each video, `<video>.xlsx` with one row per reach, and
  a new folder `verification` holding, for each video, a copy of that table,
  `<video>_summary.txt` (the status of each pellet: eaten, displaced or
  untouched), a picture `<video>_summary.png.png` showing every pellet
  position with its status, and `<video>_summary.csv`.

Look at the picture for a few videos: it is the quickest way to see whether
the pellets were scored sensibly.

**If it goes wrong:**

- `module 'numpy' has no attribute 'float'` (or `'int'`): numpy is too new.
  Use the `aspa_reach` environment ("Before you start", part 4).
- A video has no `.cvpcsv`: open `cvpLog.txt` in the same folder. `1.py`
  writes one line there for each video it could not process. The file only
  exists if something failed.
- `Failed to generate results for ...` from `2.py`: the message names the
  video and the reason. The most common one is a missing `.cvpcsv` or csv.

### Stage 7b. Combine the per-video tables into one (`ExcelMergeTool.py`)

Stage 7 leaves one spreadsheet per video. This tool puts them together into a
single table for a whole group or experiment, so the data can be opened,
filtered and exported in one piece.

**You need:** the per-video `.xlsx` files from stage 7, and the `aspa_reach`
environment.

**Do this:**

1. Make a new, empty folder and copy into it the `.xlsx` files you want to
   combine. The copies in the `verification` folder from stage 7 are the
   easiest to use, because that folder holds one `.xlsx` per video. The folder
   must hold ONLY these spreadsheets: no videos, and no `output.xlsx` from an
   earlier run.
2. Run the tool from inside that folder:

   ```
   conda activate aspa_reach
   cd /d "<the folder with the copied .xlsx files>"
   python "<path-to-this-repo>\reach_analysis\ExcelMergeTool.py"
   ```

**You should see:** a new file `output.xlsx` in that folder. It has every row
of every spreadsheet, one after another, and five new columns at the front
that the tool reads out of each file name: `Date`, `Group` (the first letter
of the animal id), `Animal ID` (the two digits after it), `Tray` (the tray
letter) and `Run` (the tray number). A video in which no reach was found adds
no rows.

**If it goes wrong:**

- An error that mentions a `.mp4` or `.mkv` file: a video is in the folder.
  The tool tries to open every `.xlsx`, `.mp4` and `.mkv` it finds as a
  spreadsheet. Use a folder that holds only the spreadsheets.
- `IndexError: list index out of range`: a file in the folder is not named
  `date_animal_tray` (stage 4). The usual cause is an `output.xlsx` left from
  an earlier run; move it out and run again.
- The `Group` or `Animal ID` column looks wrong: the tool expects a
  one-letter group followed by a two-digit animal number, as in `D03`.

### Stage 8. Measure the reaches (the App)

This stage gives the size, speed and duration of every reach, and one summary
row per session.

**You need:** the group folders from stage 6, and the `aspa` environment.

**Do this - many videos at once (batch):**

1. Open `App\core\frame_processor.py` in Notepad. Near the end, find the line

   ```
   folders = ['H', 'I', 'L', 'M', 'OptD', 'OptG', 'K']
   ```

   and replace the names with the names of your own group folders. Keep the
   quotes, commas and brackets. Save. (The line above it, the folder that
   holds the groups, was already filled in by the setup helper with
   `4_analyzed_videos`.)
2. In Anaconda Prompt, in the top folder:

   ```
   conda activate aspa
   cd /d "<path-to-this-repo>"
   python App\core\frame_processor.py
   ```

**Do this - one video at a time, in a window (GUI):** copy the video and its
csv into `Data\` (any sub-folder), then start the window as in "Try it with
the example first". Choose the video in the list at the top. **Detect swipes**
runs the detection again with the settings shown, and **Save** writes
`swipe_analysis.xlsx` into the top folder (each save replaces the last).

**You should see** (batch): in the `Summaries\` folder of the repository, two files per group,
`swipe_info_<group>.xlsx` (one row per reach) and `summary_<group>.xlsx` (one
row per video). `<group>` is the name of the folder that contains
`Single_Animal`. A file `log_<group>.txt` is written in the top folder.

**If it goes wrong:**

- Nothing is written: no video was found. The prompt may say
  `No DLC output in ...`, or nothing at all. Check the layout in stage 6
  (the folder must be named exactly `Single_Animal`) and the names in
  `folders`.
- A video is missing from the tables: look for `log_<video>.txt` in the top
  folder; it holds the error for that video.
- GUI: a video does not load. Its animal id starts with a letter that is not
  in `App\video_dict.txt` (stage 4), or its csv is not beside it.

### Stage 9. Look at the results

Open the `.xlsx` files in Excel. The next section says what the columns mean.

The window of `App\aspa.py` can also plot the session summaries: every
`summary_<group>.xlsx` in `Summaries\` is read when it starts, and the
**Statistics > Plots** tab draws them (choose **Swipe feature**, **Plot type**
and **Plot Group**). Before using it for real work:

- delete `Summaries\summary_X.xlsx` once your own tables are there. It is a template
  with two made-up rows, and they would be plotted with your data. `Summaries\` must
  always hold at least one table, or the window does not start;
- replace the two made-up rows in
  `Human observed\Others\Test Type Date Ranges.xlsx` with your own test days.
  [docs/REFERENCE.md](docs/REFERENCE.md) lists its columns.

---

## What the output columns mean

Lengths are in mm, areas in mm^2, speeds in mm/s and durations in seconds, as
written by the programs.

### Which file comes from which tool

| File | Written by | One row is |
|---|---|---|
| `<video>.cvpcsv` | `reach_analysis\1.py` | one picture of the video |
| `<video>.xlsx` | `reach_analysis\2.py` | one reach |
| `verification\<video>_summary.txt` | `reach_analysis\2.py` | one pellet |
| `swipe_info_<group>.xlsx` | App, batch | one reach |
| `summary_<group>.xlsx` | App, batch | one video (session) |
| `swipe_analysis.xlsx` | App, window, **Save** | one reach of the video on screen |

### `<video>.xlsx` (pellet scoring, `reach_analysis\2.py`)

| Column | Meaning |
|---|---|
| `Swipe_num` | number of the reach within the video |
| `Timestamp` | when the reach started, as minutes:seconds from the start of the video |
| `Swipe Duration (s)` | how long the reach lasted |
| `Pellet #` | number of the pellet position the reach was aimed at |
| `Reach Outcome` | one of: `Pellet Eaten`, `Pellet Displaced from Pillar`, `Swipe Missed`, `Swiping with no Pellet`, `pellet moved (post displacement)`, `pellet unmoved (post displacement)`, `Tray Moved`, `UncertainPellet`, `other` |
| `Swipe Breadth (mm)` | side-to-side extent of the paw's path |
| `Swipe Reach (mm)` | forward extent of the paw's path |
| `Swipe Distance (mm)` | total length of the paw's path |
| `Swipe Apex (mm, relative to reference Y)` | farthest forward point of the paw |
| `Swipe Right Bound ...`, `Swipe Left Bound (mm, relative to reference X)` | farthest right and left points of the paw |
| `Speed (mm/s)` | distance divided by duration |
| `Area (mm^2)` | breadth times reach |
| `swipe_reach_min`, `pellet_dist`, `pellet_dist_alt`, `pellet_dist_base`, `pellet_dist_base_alt`, `s_idx`, `e_idx`, `pillar_vis` | working values of the program: where the reach started, how far the pellet moved (measured in several ways), the first and last picture of the reach, and whether the pillar was visible at the end |

`verification\<video>_summary.txt` has one line per pellet position with
`untouched`, `displaced` or `eaten`, a line `Attention` (a percentage), and
the pellet center the program used. The program keeps 25 position numbers;
the testing sketch presents 20 pellets.

### `swipe_info_<group>.xlsx` (reach measures, App)

| Column | Meaning |
|---|---|
| `Date`, `Animal ID`, `Tray` | read from the video's file name |
| `Reach outcome` | swipe successful, pellet displaced, or swipe missed (on or off the pillar) |
| `Swipe breadth`, `Swipe length` | side-to-side and forward extent of the reach |
| `Swipe area` | area covered by the reach |
| `Swipe speed` | speed of the paw |
| `Tray motion` | number of pictures within the reach in which the program judged the tray to be moving |
| `Swipe range` | first and last picture of the reach, and its duration |
| `Swipe distance` | total length of the paw's path |

`swipe_analysis.xlsx` from the window holds the same reach table for one
video.

### `summary_<group>.xlsx` (session summaries, App)

| Column | Meaning |
|---|---|
| `Date`, `Animal ID`, `Tray` | read from the video's file name |
| `Total swipes` | number of reaches in the video |
| `Attention` | percentage of the pictures the program counts as the animal attending |
| `Eaten`, `Displaced`, `Missed` | number of reaches with each outcome |
| `Missed(on pillar)`, `Missed(off pillar)` | the missed reaches, split into the two kinds the program labels |
| `Swipe length`, `Swipe breadth`, `Swipe area`, `Swipe speed`, `Swipe duration`, `Swipe distance` | mean over all reaches of the video |
| the same names followed by `S`, `D`, `M`, `M(on pillar)`, `M(off pillar)` | the mean over successful, displaced and missed reaches only |

---

## Model training and evaluation

The tracking network in `dlc_model\` was trained with DeepLabCut. The records
that DeepLabCut wrote while the network was trained and evaluated are in
this repository, unchanged, at the paths DeepLabCut uses.

| | |
|---|---|
| Network | ResNet-50, single animal |
| Body parts (9) | Reference, Pellet, Pillar, RightHand, Nose, RightEar, LeftEar, LeftFoot, TailBase |
| Frames used for training | 95% |
| Frames held out for testing | 5% |
| Training iterations | 1,030,000 |
| Mean error on the training frames | 1.92 pixels |
| Mean error on the held-out test frames | 3.43 pixels |
| The same, leaving out predictions with a likelihood below 0.6 | 1.92 pixels (training), 3.25 pixels (test) |

The error is the distance between the position the network predicted and
the position labeled by hand, averaged over all labeled body parts.

| File | What it holds |
|---|---|
| `dlc_model\evaluation-results\iteration-0\CombinedEvaluation-results.csv` | the iterations, the training share and the four error values above. The `-results.csv` file in the folder beside it holds the same row. |
| `dlc_model\training-datasets\iteration-0\UnaugmentedDataSet_MSA - V1Mar3\CollectedData_LF.csv` | the positions labeled by hand: one row per frame, an x and a y column for each body part |
| `dlc_model\training-datasets\iteration-0\UnaugmentedDataSet_MSA - V1Mar3\Documentation_data-MSA - V1_95shuffle1.pickle` | DeepLabCut's record of which frames were used for training and which were held out for testing |
| `dlc_model\dlc-models\iteration-0\MSA - V1Mar3-trainset95shuffle1\train\learning_stats.csv` | the training log: iteration, loss and learning rate, one line per 1,000 iterations |

The images of the labeled frames are not included, so the evaluation cannot
be run again from this repository alone.

---

## Known limitations

- Windows only. The batch code splits folder names on the backslash.
- The model can be used for analysis but cannot be retrained from this
  repository alone: the images of the labeled frames are not included.
  The labeled positions and the evaluation results are (see
  "Model training and evaluation" above).
- The model expects the setup it was trained on: black trays, a red
  reference print, mice with dark fur, and millet seed as the pellet. See
  [build/README.md](build/README.md).
- The batch run needs the `folders` line edited by hand first (stage 8).
- The App runs with qtpy 2.4.3 and PyQt5; the package versions it was first
  written with were not recorded.
- The folder names under `dlc_model\dlc-models\` must not be changed.
  DeepLabCut builds that path from the settings in `config.yaml`.
- Window, **Statistics > Plots**: the plot type `Line` and the plot group
  `Pellets` fail with an error printed in the prompt. The window stays open
  and the plot is not drawn. The plotting code was left as it was.
- Window, reach detection: after the **Swipe Analysis** table is filled, an
  error ending in `does not match format '%Y%m%d'` is printed on every
  detection. It comes from a step that adds the date, animal and tray to the
  result. The table and **Save** are not affected; a
  one-line summary is not printed. Left as it was.
- Three parts of `App\core\frame_processor.py` that nothing calls contain
  errors and were left exactly as they were:
  `update_summary_with_manual_recording()` (it contains `pd.pd.read_excel` and
  an undefined name `stats`) and `strip_swipe_info_files(..., mt=True)` (it
  calls the `tqdm` module as a function).
- The automatic DeepLabCut runner puts all finished videos into one folder.
  Sorting them into group folders (stage 6) is done by hand.
- The DeepLabCut project in `dlc_model\` is trimmed to what analysis needs,
  plus the records of training and evaluation:
  its list of training videos (`video_sets`) is empty, and `init_weights` in
  `test\pose_cfg.yaml` is a placeholder. DeepLabCut uses the trained network
  in `train\` for analysis and does not need either.

---

## About this repository

- The analysis scripts are the originals. Only private folder names were
  replaced by placeholders.
- The setup helper (`setup_aspa.py`) and the two template spreadsheets
  (`Summaries\summary_X.xlsx`, `Human observed\Others\Test Type Date Ranges.xlsx`)
  were added for this release. They produced none of the published data.

## License

This repository is open source, under two licenses:

- **The code** (everything in `App`, `reach_analysis`, `dlc_runner`,
  `video_cropper`, `conveyor_arduino`, and `setup_aspa.py`) is under the MIT
  License. See `LICENSE`. You may use, change and share it, including
  commercially, as long as the copyright notice stays with it.
- **Everything else** (the build guide, 3D model files, parts list and
  diagrams in `build`, the trained model in `dlc_model`, the recording
  setup in `obs`, the example data, the templates and the documentation) is
  under the Creative Commons Attribution 4.0 International license
  (CC BY 4.0). See `LICENSE-CC-BY-4.0.txt`. You may use, change and share
  it as long as you give credit (see "How to cite").

## How to cite

Friedrich L, Mendoza E, Huie JR, Rosas J, Wang Z, Mathew S, Schultz C, Chhikara N, Samburg N, Specht R, Antolak I, Tsoulfas P, Ferguson A, Blackmore M. bioRxiv, 2026.
