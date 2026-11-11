import deeplabcut
import os

config = r"<path-to-this-repo>\dlc_model\config.yaml"
video_path = r"<path-to-dlc-input-folder>"
deeplabcut.analyze_videos(config,[video_path],videotype='.mp4',save_as_csv=True)