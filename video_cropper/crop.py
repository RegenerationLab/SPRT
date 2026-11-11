import ffmpeg
import os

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

crop_video()