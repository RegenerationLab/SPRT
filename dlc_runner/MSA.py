# Launch the correct anaconda environment "conda activate deeplabcut", type "cd <path-to-this-repo>\dlc_runner", type "python MSA.py", & press enter.
import os
import shutil
import schedule
import time
import deeplabcut

#clearing previous schedule for ease
schedule.clear()

# Move files from <path-to-videos-waiting-for-analysis> to <path-to-dlc-input-folder>
def move_file1():
    s1 = r"<path-to-videos-waiting-for-analysis>"
    dest1 = r"<path-to-dlc-input-folder>"
    for i in os.listdir(s1):
        src1 = f"{s1}\{i}"
        des1 = f"{dest1}\{i}"
        shutil.move(src1,des1)

# Time to move files files to be analyzed
schedule.every().day.at("17:00:00").do(move_file1)

# Analyze videos in <path-to-dlc-input-folder> with deeplabcut
def do_analysis():
    config = r"<path-to-this-repo>\dlc_model\config.yaml"
    video_path = r"<path-to-dlc-input-folder>"
    deeplabcut.analyze_videos(config,[video_path],videotype='.mp4',save_as_csv=True)

# Time to analyze files
schedule.every().day.at("17:35:00").do(do_analysis)

# Move analyzed files to archive
def move_file2():
    s2 = r"<path-to-dlc-input-folder>"
    dest2 = r"<path-to-analyzed-videos>"
    for i in os.listdir(s2):
        src2 = f"{s2}\{i}"
        des2 = f"{dest2}\{i}"
        shutil.move(src2,des2)

# Time to move analyzed files to archive
schedule.every().day.at("12:00:00").do(move_file2)



# Run script daily
while True:
    schedule.run_pending()
    time.sleep(1)