
install directions:

*Note: This process requires administrator privileges to execute*

--install supporting programs--
1.  download and install 7zip or WinZip

--install python--
2.  download and install Anaconda (which gives you python and a lot of packages including pypi which enables pip installs)

--install ffmpeg--
3.  download ffmpeg for proper system type (usually Windows 10 64x)
4.  navigate to the download location with file explorer
5.  locate the ffmpeg download (this will be a compressed or "zipped" file with the .7z file extension - click view, then tick the "file extensions" option to check this if interested)
6.  right click the compressed file and then use 7zip or WinZip to extract to the current directory
7.  right click the new extracted folder and rename it "ffmpeg"
8.  copy the folder (click or use arrow keys to select the folder, then press [Ctrl + C] or right click the folder and left click copy)
9.  use the file explorer to navigate to the system drive (usually C://)
10. paste the folder [Ctrl + v] (which creates the path 'C'://ffmpeg/) {may need to allow admin here by clicking the botton on a pop-up window}
11. click into the ffmpeg folder and then the folder labeled "bin"
12. click into the navigation bar, press [Ctrl + A], then press [Ctrl + C]
13. press [windows key + S]
14. type "system env" then hit enter
15. click "Environment Variables..."
16. use the lower scroll box to scroll down until "Variable: 'Path'" is visible on the left column of the table
17. click to select this row, then click the "Edit..." botton below the "System Variables" scroll box
18. click "New"
19. type: "C:\\ffmpeg\bin\" then press [enter]
20. click "OK"
21. click "OK"
22. click "OK"

--confirm working install of ffmpeg--
23. to confirm your install is successful: press [windows key + R], type "/cmd", press [enter], click into the command window, and type "ffmpeg - version"
24. if output is produced, the install was successful
25. if output is only an error, reread the instructions to look for errors; other problems may be with the version or OS choice downloaded




use directions:

1.  if not performing this opperation on freshly recorded videos for the conveyor behavioral paradigm, locate and copy videos to be cropped then paste them in the "Single_Animal" folder (if renaming, do so now to save time later)
2.  ensure the disk/drive directory letter of the parent file of this program are the same as the location of the videos to be cropped using the file explorer
3.  locate the crop.py file and copy the directory line of the folder it resides within using the file explorer (for example: "<drive>:\Video Cropper")
4.  locate "Anaconda Powershell Prompt" program and right click it, then click "run as administrator"
5.  click into the prompt window and type [cd "], press [Ctrl + v], then type ["], and press [Enter]
6.  the prompt should output "(base) PS {the directory where crop.py is located}>"
7.  type [python crop.py] and press [Ctrl + Enter]
8.  click to the bottom-right most section of the window and press [Enter]
9.  wait for the process to occur
10. check the output file and add individual names to each frame
11. empty the input folder to avoid needing to make "y/n" responses on next use
12. move any files in the output folder to their resting place - probably the "analyzing" folder






























