#!/usr/bin/env python
# =============================================================================
# setup_aspa.py - setup helper for this repository
#
# WHAT THIS FILE IS
#   This helper was written in 2026 for the public release of this repository,
#   only to make setting it up easier. It is NOT part of the original analysis
#   and it produced none of the published data. Nothing in the analysis code
#   depends on it; you can do by hand everything it does (see "Paths you must
#   set" in docs/REFERENCE.md).
#
# WHAT IT DOES
#   The scripts in this repository contain PLACEHOLDERS such as
#   <path-to-this-repo> where a folder of your own computer has to be written.
#   This helper
#     1. asks you where your working folder should be (one question; every
#        other folder gets a default inside it),
#     2. creates the folders the scripts expect,
#     3. writes your folders in place of the placeholders - changing nothing
#        else on those lines,
#     4. remembers what it wrote in aspa_setup.json, so that it can be run
#        again later to change the folders, or undone with --undo,
#     5. checks that the programs and files you need are present, and
#     6. prints what to do next.
#
# HOW TO RUN IT (from the top folder of the repository)
#     python setup_aspa.py             ask the questions, then set up
#     python setup_aspa.py --defaults  no questions (saved or default folders)
#     python setup_aspa.py --dry-run   show what would happen, change nothing
#     python setup_aspa.py --check     only run the checks
#     python setup_aspa.py --undo      put the placeholders back
#
#   It uses only the Python standard library, so it runs before anything from
#   requirements.txt is installed. Everything it prints is plain ASCII.
# =============================================================================

import importlib.util
import json
import os
import re
import shutil
import sys

# -----------------------------------------------------------------------------
# THE TABLE. Everything the helper knows about the placeholders is here.
#
# One row per placeholder:
#   key          short name used in aspa_setup.json
#   placeholder  the exact text that stands in the files
#   kind         "auto"     = never asked: it is the folder this script is in
#                "folder"   = a folder of yours; created if it does not exist
#                "optional" = only needed for an optional feature; LEFT AS IT IS
#                             unless you say yes to the optional extras
#   default      folder name inside the working folder ("" = no default)
#   create       True = the helper creates the folder
#   question     the question asked (only if you do not accept the defaults)
#   files        the files in which this placeholder is filled in
#
# TO ADD A SCRIPT that uses an existing placeholder: add its path to "files"
# in that row. TO ADD A NEW PLACEHOLDER: add one row. Nothing else changes.
# Files that are not listed here are never modified (README.md and
# video_cropper/README.txt keep their placeholders on purpose: they are
# instructions, not settings).
# -----------------------------------------------------------------------------
_TRAIN_CFG = "dlc_model/dlc-models/iteration-0/MSA - V1Mar3-trainset95shuffle1/train/pose_cfg.yaml"
_TEST_CFG = "dlc_model/dlc-models/iteration-0/MSA - V1Mar3-trainset95shuffle1/test/pose_cfg.yaml"

PLACEHOLDERS = [
    dict(key="repo", placeholder="<path-to-this-repo>", kind="auto", default="", create=False,
         question="",
         files=["dlc_model/config.yaml", _TRAIN_CFG, "dlc_runner/analysis_video.py",
                "dlc_runner/MSA.py", "video_cropper/modified_crop.py",
                "obs/8_Animal_Scene_Collection.json"]),
    dict(key="recording", placeholder="<path-to-recording-folder>", kind="folder",
         default="1_recordings", create=True,
         question="Folder where OBS Studio saves the 8-animal recordings",
         files=["obs/8_Animal_Profile/basic.ini"]),
    dict(key="waiting", placeholder="<path-to-videos-waiting-for-analysis>", kind="folder",
         default="2_waiting_for_deeplabcut", create=True,
         question="Folder where cropped single-animal videos wait for DeepLabCut",
         files=["dlc_runner/MSA.py", "video_cropper/modified_crop.py"]),
    dict(key="dlc_input", placeholder="<path-to-dlc-input-folder>", kind="folder",
         default="3_deeplabcut_input", create=True,
         question="Folder that DeepLabCut analyzes",
         files=["dlc_runner/MSA.py", "dlc_runner/analysis_video.py"]),
    dict(key="analyzed", placeholder="<path-to-analyzed-videos>", kind="folder",
         default="4_analyzed_videos", create=True,
         question="Folder for analyzed videos and their csv files",
         files=["dlc_runner/MSA.py", "App/core/frame_processor.py"]),
    dict(key="archive", placeholder="<path-to-cropped-recordings-archive>", kind="folder",
         default="5_cropped_recordings_archive", create=True,
         question="Folder where 8-animal recordings are kept after cropping",
         files=["video_cropper/modified_crop.py"]),
    dict(key="summary", placeholder="<path-to-summary-folder>", kind="folder",
         default="6_results_tables", create=True,
         question="Folder for collected results tables",
         files=["App/core/frame_processor.py"]),
    dict(key="manual_scores", placeholder="<path-to-manual-scores>", kind="optional",
         default="manual_scores", create=True,
         question="Folder that holds your hand-scored spreadsheet (optional comparison)",
         files=["App/core/frame_processor.py"]),
    dict(key="deeplabcut", placeholder="<path-to-deeplabcut>", kind="optional",
         default="", create=False,
         question="Folder of the installed deeplabcut package (only for training the network)",
         files=[_TRAIN_CFG, _TEST_CFG]),
]

# Folders inside the repository that the scripts expect but that a fresh copy
# may lack (empty folders are not stored by git). crop.py reads Multi-Animal
# and writes Single_Animal; the GUI reads Data, Summaries and Human observed/Others.
REPO_FOLDERS = ["video_cropper/Multi-Animal", "video_cropper/Single_Animal",
                "Data", "Summaries", "Human observed/Others"]

# Files that must exist for the GUI and for pose estimation (used by --check).
NETWORK_GLOB_DIR = os.path.dirname(_TRAIN_CFG)
NETWORK_SUFFIX = ".data-00000-of-00001"
NETWORK_MIN_BYTES = 90 * 1000 * 1000        # the real file is about 96 MB
EXAMPLE_VIDEO = "Data/20220217_D03_P2.mp4"
EXAMPLE_CSV = "Data/20220217_D03_P2DLC_resnet50_MSA - V1Mar3shuffle1_1030000.csv"
TEMPLATES = ["Summaries/summary_X.xlsx", "Human observed/Others/Test Type Date Ranges.xlsx"]

# Where package names in requirements.txt differ from the name Python imports.
IMPORT_NAMES = {"opencv-python": "cv2", "scikit-learn": "sklearn", "ffmpeg-python": "ffmpeg"}

STATE_FILE = "aspa_setup.json"          # what was written, so a second run is safe
WORK_FOLDER_NAME = "ASPA_work"          # default working folder, BESIDE the repository

# Characters that would break a quoted string, a YAML value or a command line
# if they were part of a folder name. A folder containing one is refused, with
# an explanation, rather than written into a file where it would cause an
# error that is hard to trace later.
FORBIDDEN = "\"'#<>|?*{}"

REPO = os.path.dirname(os.path.abspath(__file__))


# -----------------------------------------------------------------------------
# Printing and asking
# -----------------------------------------------------------------------------
def say(text=""):
    """Print ASCII only: some consoles stop the program on any other character."""
    sys.stdout.write(str(text).encode("ascii", "backslashreplace").decode("ascii") + "\n")
    sys.stdout.flush()


def ask(question, default=""):
    """Ask one question; pressing Enter accepts the default shown in [brackets]."""
    prompt = "%s [%s]: " % (question, default) if default != "" else "%s: " % question
    sys.stdout.write(prompt.encode("ascii", "backslashreplace").decode("ascii"))
    sys.stdout.flush()
    line = sys.stdin.readline()
    if line == "":                       # no keyboard (input ended): use the default
        say("(no answer available - using the default)")
        return default
    line = line.strip()
    return line if line else default


def ask_yes(question, default_yes):
    answer = ask(question + (" [Y/n]" if default_yes else " [y/N]")).lower()
    if answer == "":
        return default_yes
    return answer.startswith("y")


def clean_path(text):
    """Turn what was typed into a full path (quotes around it are removed)."""
    text = text.strip().strip('"').strip("'").strip()
    return os.path.abspath(os.path.expanduser(text)) if text else ""


def path_problem(path):
    """Return a sentence if the path cannot be written safely, else ''."""
    bad = sorted(set(c for c in path if c in FORBIDDEN or ord(c) < 32))
    if bad:
        return "it contains %s, which would break the scripts" % " ".join(bad)
    return ""


def ask_folder(question, default):
    """Ask for a folder until the answer is one that can be written safely."""
    while True:
        path = clean_path(ask(question, default))
        problem = path_problem(path) if path else "no folder was given"
        if not problem:
            return path
        say("  That folder cannot be used: %s. Please choose another." % problem)
        if not sys.stdin.isatty():       # answers come from a file: do not loop forever
            return clean_path(default)


# -----------------------------------------------------------------------------
# Writing a folder into a file
#
# The same folder has to be WRITTEN DIFFERENTLY depending on where it goes:
#   - Python raw string r"..."   : as it is (backslashes are kept literally)
#   - ordinary Python string     : with forward slashes, because a backslash
#                                  before some letters (\t, \n, \v ...) would
#                                  silently turn into another character
#   - YAML, OBS .ini             : forward slashes (both accept them on Windows)
#   - JSON                       : forward slashes, special characters escaped
#   - a comment                  : as it is
# -----------------------------------------------------------------------------
def python_context(line, pos):
    """Say what surrounds position pos on a Python line: raw/plain/comment/code."""
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        if ch == "#":
            return "comment" if pos > i else "code"
        if ch in "\"'":
            j = i                         # letters just before the quote: r, b, f, u ...
            while j > 0 and line[j - 1].isalpha():
                j -= 1
            raw = "r" in line[j:i].lower()
            quote = line[i:i + 3] if line[i:i + 3] in ('"""', "'''") else ch
            k = i + len(quote)
            while k < n and line[k:k + len(quote)] != quote:
                k += 2 if line[k] == "\\" else 1
            if i < pos < k or k >= n and pos > i:
                return "raw" if raw else "plain"
            i = k + len(quote)
            continue
        if i >= pos:
            return "code"
        i += 1
    return "code"


def text_for(path, rel_file, line, pos):
    """The text to write for folder `path` at this place in this file."""
    forward = path.replace("\\", "/")
    ext = os.path.splitext(rel_file)[1].lower()
    if ext == ".py":
        return path if python_context(line, pos) in ("raw", "comment") else forward
    if ext == ".json":
        return json.dumps(forward)[1:-1]  # escaped as JSON, without the outer quotes
    if ext in (".yaml", ".yml", ".ini"):
        return forward
    return path


def read_lines(rel_file):
    """Read a file as a list of lines, keeping every byte (line endings too)."""
    with open(os.path.join(REPO, rel_file), "rb") as handle:
        return handle.read().decode("utf-8").split("\n")


def write_lines(rel_file, lines):
    with open(os.path.join(REPO, rel_file), "wb") as handle:
        handle.write("\n".join(lines).encode("utf-8"))


def put_placeholders_back(lines, records, rel_file, notes):
    """Undo what an earlier run wrote, using the record in aspa_setup.json.

    WHY: a second run must be able to replace a folder it wrote before. Going
    back to the placeholder first, and then filling it again, means there is
    only one way of writing a value and nothing can be written twice.
    """
    for rec in sorted(records, key=lambda r: (r["line"], r["col"]), reverse=True):
        idx, col, old = rec["line"] - 1, rec["col"], rec["text"]
        if idx < len(lines) and lines[idx][col:col + len(old)] == old:
            lines[idx] = lines[idx][:col] + rec["placeholder"] + lines[idx][col + len(old):]
        elif idx < len(lines) and lines[idx].count(old) == 1:
            lines[idx] = lines[idx].replace(old, rec["placeholder"])
        else:
            notes.append("[SKIPPED] %s line %d was edited by hand since the last setup; "
                         "it is left as it is." % (rel_file, rec["line"]))


def fill_placeholders(lines, rel_file, values):
    """Replace each placeholder that has a value. Returns (records, changes)."""
    wanted = [p["placeholder"] for p in PLACEHOLDERS
              if rel_file in p["files"] and values.get(p["key"])]
    key_of = dict((p["placeholder"], p["key"]) for p in PLACEHOLDERS)
    records, changes = [], []
    if not wanted:
        return records, changes
    pattern = re.compile("|".join(re.escape(w) for w in wanted))
    for idx, line in enumerate(lines):
        new, last = "", 0
        for match in pattern.finditer(line):
            text = text_for(values[key_of[match.group(0)]], rel_file, line, match.start())
            new += line[last:match.start()]
            records.append(dict(file=rel_file, line=idx + 1, col=len(new),
                                placeholder=match.group(0), text=text))
            changes.append((idx + 1, match.group(0), text))
            new += text
            last = match.end()
        if last:
            lines[idx] = new + line[last:]
    return records, changes


# -----------------------------------------------------------------------------
# Remembering the settings between runs
# -----------------------------------------------------------------------------
def load_state():
    try:
        with open(os.path.join(REPO, STATE_FILE), "r") as handle:
            state = json.load(handle)
        if isinstance(state.get("settings"), dict) and isinstance(state.get("written"), list):
            return state
    except (OSError, ValueError):
        pass
    return None


def save_state(settings, written):
    state = {"about": "Written by setup_aspa.py. It records the folders you chose and the "
                      "exact places they were written, so the helper can change or undo "
                      "them. Safe to delete only after 'python setup_aspa.py --undo'.",
             "settings": settings, "written": written}
    with open(os.path.join(REPO, STATE_FILE), "w") as handle:
        json.dump(state, handle, indent=1)


def default_settings(work):
    """Every folder that has a default gets one inside the working folder."""
    settings = {"work": work}
    for p in PLACEHOLDERS:
        if p["kind"] == "folder":
            settings[p["key"]] = os.path.join(work, p["default"])
    return settings


def find_deeplabcut():
    """Folder of the deeplabcut package if it is installed here, else ''."""
    try:
        spec = importlib.util.find_spec("deeplabcut")
        return os.path.dirname(spec.origin) if spec and spec.origin else ""
    except Exception:
        return ""


def show_settings(settings):
    say("  %-46s %s" % ("working folder", settings.get("work", "")))
    for p in PLACEHOLDERS:
        if p["kind"] == "auto":
            continue
        value = settings.get(p["key"]) or "(not set - optional, placeholder is kept)"
        say("  %-46s %s" % (p["placeholder"], value))


def ask_settings(old):
    """The conversation. Returns the settings, or None if the user stops."""
    # WHY the default working folder is BESIDE the repository and not inside:
    # videos are large and are your data, not part of the code. Kept outside,
    # they cannot be committed by accident, and deleting, re-downloading or
    # updating the repository cannot delete them.
    first_default = os.path.join(os.path.dirname(REPO), WORK_FOLDER_NAME)
    if old:
        say("This repository was set up before. Current settings:")
        show_settings(old)
        if not ask_yes("Change them?", False):
            return dict(old)
    say("")
    say("All videos and results go into one working folder. It is best kept")
    say("outside the repository, so your data never mixes with the code.")
    work = ask_folder("Working folder", (old or {}).get("work", first_default))
    settings = default_settings(work)
    say("")
    say("These folders will be used (created if they do not exist):")
    show_settings(settings)
    if not ask_yes("Use these folders?", True):
        for p in PLACEHOLDERS:
            if p["kind"] == "folder":
                settings[p["key"]] = ask_folder(p["question"], settings[p["key"]])
    say("")
    say("Two optional extras are normally left alone: the folder of a hand-scored")
    say("spreadsheet (manual-versus-automatic comparison) and the folder of the")
    say("deeplabcut package (only needed to TRAIN the network, not to use it).")
    if ask_yes("Set these up too?", False):
        for p in PLACEHOLDERS:
            if p["kind"] != "optional":
                continue
            default = os.path.join(work, p["default"]) if p["default"] else find_deeplabcut()
            answer = clean_path(ask(p["question"] + " (leave empty to skip)", default))
            if answer and path_problem(answer):
                say("  Not used: %s." % path_problem(answer))
                answer = ""
            if answer:
                settings[p["key"]] = answer
    return settings


# -----------------------------------------------------------------------------
# Doing the work
# -----------------------------------------------------------------------------
def apply_settings(settings, old_state, dry_run):
    """Create the folders and fill the placeholders. Returns True if all went well."""
    will = "would be " if dry_run else ""
    values = dict(settings)
    values["repo"] = REPO
    notes = []

    say("")
    say("FOLDERS")
    folders = [values["work"]]
    folders += [values[p["key"]] for p in PLACEHOLDERS if p["create"] and values.get(p["key"])]
    folders += [os.path.join(REPO, *f.split("/")) for f in REPO_FOLDERS]
    for folder in folders:
        if os.path.isdir(folder):
            say("  exists            %s" % folder)
            continue
        say("  %-17s %s" % (will + "created", folder))
        if not dry_run:
            try:
                os.makedirs(folder)
            except OSError as err:
                say("  [MISSING] could not create it (%s). Create it by hand, or run the" % err)
                say("            helper again and choose another folder.")
                return False

    say("")
    say("FILES (only the placeholder text on each line is replaced)")
    old_written = (old_state or {}).get("written", [])
    files = []
    for p in PLACEHOLDERS:
        for rel_file in p["files"]:
            if rel_file not in files:
                files.append(rel_file)
    all_records = []
    for rel_file in files:
        if not os.path.isfile(os.path.join(REPO, rel_file)):
            say("  [MISSING] %s is not in this copy of the repository; skipped." % rel_file)
            continue
        lines = read_lines(rel_file)
        before = list(lines)
        put_placeholders_back(lines, [r for r in old_written if r["file"] == rel_file],
                              rel_file, notes)
        records, changes = fill_placeholders(lines, rel_file, values)
        all_records += records
        for line_no, placeholder, text in changes:
            say("  %s line %d: %s -> %s" % (rel_file, line_no, placeholder, text))
        if lines != before and not dry_run:
            write_lines(rel_file, lines)
        # Whatever placeholder is still there is reported, never left unexplained.
        for idx, line in enumerate(lines):
            for found in re.findall(r"<path-to-[A-Za-z0-9-]+>|<drive>", line):
                known = [p for p in PLACEHOLDERS if p["placeholder"] == found]
                if known and known[0]["kind"] == "optional":
                    why = "optional feature; left as it is (answer yes to the optional extras to set it)"
                elif known:
                    why = "this file is not listed for it in the table at the top of setup_aspa.py"
                else:
                    why = "an example in a comment; nothing to set"
                notes.append("%s line %d: %s - %s" % (rel_file, idx + 1, found, why))
    if not dry_run:
        save_state(settings, all_records)
        say("")
        say("Settings saved in %s (run this helper again to change them)." % STATE_FILE)

    # Scripts added to the repository later may contain placeholders that the
    # table does not list yet. Say so, instead of leaving them unnoticed.
    for rel_file in unlisted_files_with_placeholders(files):
        notes.append("%s contains placeholders but is not in the table at the top of "
                     "setup_aspa.py; it was not changed." % rel_file)
    if notes:
        say("")
        say("LEFT AS THEY ARE")
        for note in notes:
            say("  " + note)
    if os.sep != "\\":
        say("")
        say("NOTE: the original scripts were written for Windows and join folder names")
        say("with a backslash; on other systems some lines need editing by hand.")
    return True


def unlisted_files_with_placeholders(listed):
    found = []
    for root, dirs, names in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for name in names:
            rel = os.path.relpath(os.path.join(root, name), REPO).replace(os.sep, "/")
            # STATE_FILE is this helper's own record of what it wrote. It names the
            # placeholders it replaced, so it would otherwise be reported as a script
            # with placeholders left in it, which confuses a first-time user.
            if rel in listed or rel in (os.path.basename(__file__), STATE_FILE):
                continue
            if os.path.splitext(name)[1].lower() not in (".py", ".yaml", ".yml", ".ini", ".json",
                                                         ".bat", ".ps1", ".sh", ".ino"):
                continue
            try:
                with open(os.path.join(root, name), "rb") as handle:
                    data = handle.read(5000000)
            except OSError:
                continue
            if b"<path-to-" in data or b"<drive>" in data:
                found.append(rel)
    return found


def undo(old_state, dry_run):
    """Put every placeholder back and forget the settings."""
    if not old_state:
        say("Nothing to undo: no %s here. (If the files were changed without it," % STATE_FILE)
        say("'git checkout -- .' restores the placeholders in a git copy.)")
        return
    notes = []
    for rel_file in sorted(set(r["file"] for r in old_state["written"])):
        if not os.path.isfile(os.path.join(REPO, rel_file)):
            continue
        lines = read_lines(rel_file)
        put_placeholders_back(lines, [r for r in old_state["written"] if r["file"] == rel_file],
                              rel_file, notes)
        say("  placeholders %srestored in %s" % ("would be " if dry_run else "", rel_file))
        if not dry_run:
            write_lines(rel_file, lines)
    for note in notes:
        say("  " + note)
    if not dry_run:
        os.remove(os.path.join(REPO, STATE_FILE))
    say("Folders and their contents were not touched.")


# -----------------------------------------------------------------------------
# Checks: each line says [OK] or [MISSING], and for [MISSING] how to fix it.
# Nothing here imports a package (that can be slow or fail); it only looks
# whether Python could find it.
# -----------------------------------------------------------------------------
def can_import(name):
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def report(ok, what, fix=""):
    say("  %s %s" % ("[OK]     " if ok else "[MISSING]", what))
    if not ok and fix:
        for line in fix.split("\n"):
            say("            " + line)
    return 0 if ok else 1


def run_checks():
    say("")
    say("CHECKS")
    missing = 0
    version = "%d.%d.%d" % sys.version_info[:3]
    missing += report(sys.version_info >= (3, 7), "Python %s" % version,
                      "Install Python 3.8 or newer from https://www.python.org/downloads/")

    packages = []
    try:
        with open(os.path.join(REPO, "requirements.txt"), "r") as handle:
            for line in handle:
                name = re.split(r"[#<>=!~;\[ ]", line.strip(), 1)[0].strip()
                if name:
                    packages.append(name)
    except OSError:
        missing += report(False, "requirements.txt", "The file is missing; download the repository again.")
    for name in packages:
        module = IMPORT_NAMES.get(name, name)
        missing += report(can_import(module), "package %s" % name,
                          "python -m pip install %s\n(or all at once: python -m pip install -r requirements.txt)" % name)

    missing += report(shutil.which("ffmpeg") is not None, "ffmpeg program on the PATH (needed to crop recordings)",
                      "Download it from https://ffmpeg.org/download.html and add its 'bin' folder\n"
                      "to the PATH, then open a new command prompt. Test with: ffmpeg -version")

    say("  DeepLabCut usually lives in its own environment (see README, 'Before you start', step 6).")
    say("  The next two lines matter only for the pose-estimation step, and only in")
    say("  the environment you run that step in.")
    missing += report(can_import("deeplabcut"), "package deeplabcut",
                      "conda activate <your DeepLabCut environment>, then run this check again there.\n"
                      "To install: https://deeplabcut.github.io/DeepLabCut/docs/installation.html\n"
                      "(the model was made with: python -m pip install deeplabcut==2.2.0.3)")
    missing += report(can_import("schedule"), "package schedule (only for the scheduled scripts MSA.py, modified_crop.py)",
                      "python -m pip install schedule")

    # The trained network is one large file. A copy of the repository made
    # without it (or with a small stand-in file) is a common cause of failure.
    network_dir = os.path.join(REPO, *NETWORK_GLOB_DIR.split("/"))
    networks = [n for n in (os.listdir(network_dir) if os.path.isdir(network_dir) else [])
                if n.startswith("snapshot-") and n.endswith(NETWORK_SUFFIX)]
    if not networks:
        missing += report(False, "trained network file (snapshot-...%s, about 96 MB)" % NETWORK_SUFFIX,
                          "It should be in %s\nDownload the repository again; if it uses Git LFS run:\n"
                          "git lfs install   and then   git lfs pull" % NETWORK_GLOB_DIR)
    for name in networks:
        size = os.path.getsize(os.path.join(network_dir, name))
        missing += report(size >= NETWORK_MIN_BYTES, "trained network file %s (%.1f MB)" % (name, size / 1e6),
                          "The file is too small to be the network (about 96 MB expected); the download\n"
                          "was incomplete. Download it again; if the repository uses Git LFS run:\n"
                          "git lfs install   and then   git lfs pull")
        for ext in (".index", ".meta"):
            partner = name[:-len(NETWORK_SUFFIX)] + ext
            missing += report(os.path.isfile(os.path.join(network_dir, partner)), "trained network file %s" % partner,
                              "Download the repository again; this file belongs beside the network file.")

    restore = "Restore it with: git checkout -- \"%s\"   (or download the repository again)"
    for rel, what in ((EXAMPLE_VIDEO, "example video"), (EXAMPLE_CSV, "example DeepLabCut csv")):
        missing += report(os.path.isfile(os.path.join(REPO, *rel.split("/"))), "%s %s" % (what, rel), restore % rel)
    for rel in TEMPLATES:
        missing += report(os.path.isfile(os.path.join(REPO, *rel.split("/"))),
                          "template spreadsheet %s (the GUI needs it)" % rel, restore % rel)
    say("")
    say("All checks passed." if not missing else
        "%d item(s) missing - see the lines marked [MISSING] above for the fix." % missing)


def what_next(settings):
    get = lambda key: settings.get(key, "<not set>")
    say("")
    say("WHAT TO DO NEXT (in this order; the README section is named for each step)")
    say(" 1. Conveyor. Open the sketch for your session type from conveyor_arduino/")
    say("    in the Arduino IDE, install the AccelStepper library, upload.")
    say("    README: 'Stage 1. Build and program the conveyor'.")
    say(" 2. Recording. In OBS Studio: Profile > Import > obs/8_Animal_Profile, then")
    say("    Scene Collection > Import > obs/8_Animal_Scene_Collection.json. Select")
    say("    your own cameras in sources 1 to 8. Recordings are saved in:")
    say("      %s" % get("recording"))
    say("    (If you imported before running this helper, import again.)")
    say("    README: 'Stage 2' and 'Stage 3' (recording).")
    say(" 3. Rename each recording BY HAND so its name holds the date and the eight")
    say("    animal ids, then move it into video_cropper/Multi-Animal/.")
    say("    README: 'Stage 4. Name the recording'.")
    say(" 4. Crop into single-animal videos:")
    say("      cd video_cropper")
    say("      python crop.py              (once; results in video_cropper/Single_Animal/)")
    say("      python modified_crop.py     (or: stays open, crops daily and moves the")
    say("                                   results into the waiting folder)")
    say("      cd ..")
    say("    README: 'Stage 5. Crop into single-animal videos'.")
    say(" 5. Pose estimation, in your DeepLabCut environment:")
    say("      cd dlc_runner")
    say("      python analysis_video.py    (once, every .mp4 in the folder below)")
    say("      python MSA.py               (or: stays open and runs daily)")
    say("      cd ..")
    say("    DeepLabCut analyzes: %s" % get("dlc_input"))
    say("    Finished videos go to: %s" % get("analyzed"))
    say("    README: 'Stage 6. Track body parts with DeepLabCut'.")
    say(" 6. Score the pellets. In the folder that holds the single-animal videos")
    say("    and their DeepLabCut csv files, run the two scripts in this order:")
    say("      python <path-to-this-repo>/reach_analysis/1.py")
    say("      python <path-to-this-repo>/reach_analysis/2.py")
    say("    README: 'Stage 7. Score the pellets'.")
    say(" 7. Measure the reaches and look at the results:")
    say("      python App/aspa.py                  (the GUI; opens the example video.")
    say("                                           README: 'Stage 8. Measure the reaches')")
    say("      python App/core/frame_processor.py  (batch; first edit the list 'folders'")
    say("                                           in that file to your group names.")
    say("                                           docs/REFERENCE.md: paths and placeholders)")
    say("")
    say("To check your installation at any time:  python setup_aspa.py --check")


USAGE = """Usage: python setup_aspa.py [option]
  (no option)  ask a few questions, create the folders, fill in the paths
  --defaults   the same without questions (saved settings, else the defaults)
  --dry-run    show what would be created and changed; change nothing
  --check      only check that the needed programs and files are present
  --undo       put the placeholders back (folders are not removed)
  --help       show this text
--dry-run can be combined with --defaults or --undo."""


def main(argv):
    options = set(argv)
    unknown = options - set(["--defaults", "--dry-run", "--check", "--undo", "--help", "-h"])
    if unknown or "--help" in options or "-h" in options:
        if unknown:
            say("Unknown option: %s" % " ".join(sorted(unknown)))
        say(USAGE)
        return 2 if unknown else 0

    # WHY this must be started in the repository's top folder: the GUI and
    # crop.py find their files relative to the folder they are started from.
    # Starting the helper the same way makes sure you know where that is.
    here = os.path.normcase(os.path.realpath(os.getcwd()))
    if here != os.path.normcase(os.path.realpath(REPO)):
        say("Please start this helper from the top folder of the repository.")
        say("Type these two lines:")
        say('  cd %s"%s"' % ("/d " if os.name == "nt" else "", REPO))
        say("  python setup_aspa.py")
        return 1
    if not os.path.isfile(os.path.join(REPO, "App", "aspa.py")):
        say("setup_aspa.py is not in the top folder of the repository (App/aspa.py was")
        say("not found beside it). Put it back there, or download the repository again.")
        return 1

    say("ASPA setup helper (written for the public release; not part of the analysis)")
    if "--check" in options:
        run_checks()
        return 0

    dry_run = "--dry-run" in options
    if dry_run:
        say("DRY RUN: nothing will be created or changed.")
    old_state = load_state()
    if "--undo" in options:
        undo(old_state, dry_run)
        return 0

    problem = path_problem(REPO)
    if problem:
        say("The repository is in a folder that cannot be used: %s." % problem)
        say("Move the repository to a folder with a simpler name and start again:")
        say("  %s" % REPO)
        return 1

    old_settings = old_state["settings"] if old_state else None
    if "--defaults" in options:
        settings = dict(old_settings) if old_settings else default_settings(
            os.path.join(os.path.dirname(REPO), WORK_FOLDER_NAME))
        say("")
        say("Using the %s settings:" % ("saved" if old_settings else "default"))
        show_settings(settings)
    else:
        settings = ask_settings(old_settings)
        if not dry_run and not ask_yes("\nCreate the folders and write these settings now?", True):
            say("Nothing was changed.")
            return 0

    if not apply_settings(settings, old_state, dry_run):
        return 1
    run_checks()
    what_next(settings)
    if dry_run:
        say("")
        say("DRY RUN: nothing was created or changed.")
    else:
        say("To undo:  python setup_aspa.py --undo   (or, in a git copy: git checkout -- .)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        say("\nStopped. Nothing further was changed.")
        sys.exit(1)
