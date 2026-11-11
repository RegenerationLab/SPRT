import ffmpeg
import os
import shutil
import schedule
import time

#clearing previous schedule for ease
schedule.clear()

def crop_video():
    for f in os.listdir("Multi-Animal"):
        date = f[0:8]

        part1 = f[9:12]
        part2 = f[13:16]
        part3 = f[17:20]
        part4 = f[21:24]
        part5 = f[25:28]
        part6 = f[29:32]
        part7 = f[33:36]
        part8 = f[37:40]
        last = f[41:]

        ffmpeg_crop_1 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:0:0" -c:a copy Single_Animal/{}'.format(f, date+"_"+part1+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_1)

        ffmpeg_crop_2 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:480:0" -c:a copy Single_Animal/{}'.format(f, date+"_"+part2+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_2)

        ffmpeg_crop_3 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:960:0" -c:a copy Single_Animal/{}'.format(f, date+"_"+part3+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_3)

        ffmpeg_crop_4 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:1440:0" -c:a copy Single_Animal/{}'.format(f, date+"_"+part4+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_4)

        ffmpeg_crop_5 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:0:540" -c:a copy Single_Animal/{}'.format(f, date+"_"+part5+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_5)

        ffmpeg_crop_6 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:480:540" -c:a copy Single_Animal/{}'.format(f, date+"_"+part6+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_6)

        ffmpeg_crop_7 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:960:540" -c:a copy Single_Animal/{}'.format(f, date+"_"+part7+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_7)

        ffmpeg_crop_8 = 'ffmpeg -i Multi-Animal/{} -filter:v "crop=480:540:1440:540" -c:a copy Single_Animal/{}'.format(f, date+"_"+part8+"_"+last.replace(".mkv",".mp4"))
        os.system(ffmpeg_crop_8)

#moving file from one directory to another
def move_file1():
    s1 = r"<path-to-this-repo>\video_cropper\Multi-Animal"
    dest1 = r"<path-to-cropped-recordings-archive>"
    try:
        for i in os.listdir(s1):
            src1 = f"{s1}\{i}"
            des1 = f"{dest1}\{i}"
            shutil.move(src1,des1)
    except:
        pass

def move_file2():
    s2 = r"<path-to-this-repo>\video_cropper\Single_Animal"
    dest2 = r"<path-to-videos-waiting-for-analysis>"
    try:
        for i in os.listdir(s2):
            src2 = f"{s2}\{i}"
            des2 = f"{dest2}\{i}"
            shutil.move(src2,des2)
    except:
        pass   

#****Note***
# Consider the time takes to complete the video croping process. Give the move file time accordingly

#execution time of video croping
schedule.every().day.at("13:00:00").do(crop_video)
#time to move multi-animal files
schedule.every().day.at("17:30:00").do(move_file1)
#time to move single animal files
schedule.every().day.at("16:00:00").do(move_file2)


while True:
    schedule.run_pending()
    time.sleep(1)