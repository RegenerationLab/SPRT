import os 
import pandas as pd
video_file_extension = (".mkv",'.xlsx','.mp4')

i = 0
Date = []
Group = []
Animal_ID = []
Tray = []
Run = []

df3 = pd.DataFrame()

path = os.getcwd()
dir_list = os.listdir(path)
for i in dir_list:
    if i.endswith(video_file_extension):
        words= i.split('_')
        Date.append(words[0])
        Group.append(words[1][0])
        Animal_ID.append(words[1][1:3])
        Tray.append(words[2][0])
        Run.append(words[2][1])
        df2 = pd.read_excel(i)
        df2.insert(0, "Date", Date * len(df2.index))
        df2.insert(1, "Group", Group * len(df2.index))
        df2.insert(2, "Animal ID", Animal_ID * len(df2.index))
        df2.insert(3, "Tray", Tray * len(df2.index))
        df2.insert(4, "Run", Run* len(df2.index))
        df3 = pd.concat([df3,df2],axis=0)
        Date = []
        Group = []
        Animal_ID = []
        Tray = []
        Run = []

df3.to_excel('output.xlsx',index=False)