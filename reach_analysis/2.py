"""# Imports"""

import os
import time
import random
import cv2 as cv
import skvideo.io
import numpy as np
import pandas as pd
from glob import glob
import skvideo.datasets
from tqdm import tqdm
cv2_imshow = cv.imshow

"""# Helper Variables

## shorthand dict
"""

cols_dict = {
    'Reference':  ['Reference_x', 'Reference_y', 'Reference_likelihood'],
    'Pellet':     ['Pellet_x', 'Pellet_y', 'Pellet_likelihood'],
    'Pillar':     ['Pillar_x', 'Pillar_y', 'Pillar_likelihood'],
    'RightHand':  ['RightHand_x', 'RightHand_y', 'RightHand_likelihood'],
    'Nose':       ['Nose_x', 'Nose_y', 'Nose_likelihood'],
    'LeftEar':    ['LeftEar_x', 'LeftEar_y', 'LeftEar_likelihood'],
    'RightEar':   ['RightEar_x', 'RightEar_y', 'RightEar_likelihood'],
    'LeftFoot':   ['LeftFoot_x', 'LeftFoot_y', 'LeftFoot_likelihood'],
    'TailBase':   ['TailBase_x', 'TailBase_y', 'TailBase_likelihood'],
}

"""# Helper Functions

### Thresholding
"""

cv.THRESH_BINARY

def simple_thresh(img):
  ret, thresh = cv.threshold(img,1,255,cv.THRESH_BINARY+cv.THRESH_OTSU)
  thresh = cv.dilate(thresh ,np.ones((3,3),np.uint8), iterations=2)
  return thresh

def get_thresh(img,
               show=False,
               apply_opening=True,
               apply_erosion=True,
               mask = None,
               kernel_opn=np.ones((5,5),np.uint8),
               kernel_cls = np.ones((4,4),np.uint8)
               ):
  
  # Convert to grayscale
  gray = cv.cvtColor(img,cv.COLOR_BGR2GRAY)
  

  # Apply Otsu's Binary Thresholding
  ret, thresh = cv.threshold(gray,0,255,cv.THRESH_BINARY+cv.THRESH_OTSU)
  if mask is not None:
    thresh = np.subtract(thresh, mask)
  #thresh = cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,11,2) # Adaptive Thresholding is also an option
  #thresh = cv2.bitwise_not(thresh)

  # Noise Removal
  if apply_opening:
    thresh = cv.morphologyEx(thresh, cv.MORPH_OPEN, kernel_opn , iterations = 1)
  if apply_erosion:
    thresh = cv.erode(thresh ,kernel_cls, iterations=1)
  
  # Display Results
  if show:
    cv2_imshow(thresh)
  
  return thresh

"""### Save Image"""

def save_img(img, filename='img.png', directory='./', cv_correct=True):
  if cv_correct:
    img = img[:,:,[2,1,0]].copy()
  if not os.path.exists(directory):
    try:
      os.mkdir(directory)
    except:
      print (f'Couldn\'t make directory {directory} for saving image {filename}')
      return False
  try:
    cv.imwrite(os.path.join(directory,filename), img )
  except:
    print (f'Couldn\'t save image {filename}')
    return False
  return True

"""### fetch all file paths"""

def fetch_paths(directory = './', extension='.mp4'):
  paths = []
  for root, dirs, files in os.walk(directory):
    for file in files:
      if file.endswith(extension):
        paths += [os.path.join(root, file)]
  return paths

"""### Get CVProc CSV Data"""

def get_cvpdat(mp4_file, roll_length=1):
  # csv file will be named after the mp4, and will be in the same directory
  csv_file = glob( mp4_file.replace('.mp4', '*.cvpcsv') )[0]

  # get data
  data = pd.read_csv(csv_file, sep='\t')

  # Take rolling mean to reduce data jitter
  if roll_length>1:
    data = pd.concat([ data.iloc[:roll_length,], data.rolling(roll_length).mean().iloc[roll_length:,] ])
  return data

"""### Get CSV Data"""

def get_dat(mp4_file, roll_length = 7, comb=' '):
  # csv file will be named after the mp4, and will be in the same directory
  # WARNING! Post CV proc this will return both files if created with .csv extension
  csv_file = glob( mp4_file.replace('.mp4', '*.csv') )[0]
  
  # Create headers from first 3 rows, 1st is unused, 2nd is part name, 3rd is x/y/likelihood
  cols = [x+comb+y for x,y in list(zip(  pd.read_csv(csv_file, nrows=2).values.tolist()[0], pd.read_csv(csv_file, nrows=2).values.tolist()[1]  ))]

  # get actual data
  data = pd.read_csv(csv_file, skiprows=3, header=None)

  # add headers
  data.columns = cols

  # Take rolling mean to reduce data jitter
  data = pd.concat([ data.iloc[:roll_length,], data.rolling(roll_length).mean().iloc[roll_length:,] ])
  return data

"""### List unpacking"""

def unpack(listlike_points, try_num):
  Xs = []
  Ys = []
  ts = []
  for ele in listlike_points:
    Xs += [ele[0]]
    Ys += [ele[1]]
    ts += [try_num]
  return Xs, Ys
unpacked_trajs = []

"""### Save image after verifying directory existence

"""

def save_img(img, filename='img', directory='./', cv_correct=True):
  if cv_correct:
    img = img[:,:,[2,1,0]].copy()
  if not os.path.exists(directory):
    try:
      os.mkdir(directory)
    except:
      print (f'Couldn\'t make directory {directory} for saving image {filename}')
      return False
  try:
    cv.imwrite(os.path.join(directory,filename+'.png'), img )
  except:
    print (f'Couldn\'t save image {filename}')
    return False
  return True

"""### Assign clustered numbering"""

def number_clusters(col_vals, verbose=False):
  count = 0
  cluster_num = 1
  numbering_col = [0] # first value always indicates no match
  try:
    indices = col_vals.index
    idx_iterator = range(1, len(indices))
  except:
    indices = list(range(len(col_vals)))
    idx_iterator = range(1, len(indices))
  #for i in range(1, len(col_vals)):col_vals.index
  for j in range(1, len(indices)):
    i = indices[j]
    i_prv = indices[j-1]
    if col_vals[i] != col_vals[i_prv]:

      # only when going true to false
      if not col_vals[i]: 
        if verbose:
          print(f'Count for num {cluster_num} is {count}')
        count = 0
        cluster_num += 1
    
    if col_vals[i]:
      count += 1
      # if nose is in range, add try num
      numbering_col += [cluster_num]
    else:
      # else indicate non-significant
      numbering_col += [0]
  
  return numbering_col

"""### Get Frame from video"""

def get_frame(mp4_file, frame_num=100):
  videogen = skvideo.io.vreader(mp4_file)
  frame_idx = 0
  for frame in videogen:
    frame_idx += 1
    if frame_idx >= frame_num:
      break
  return frame[:,:,[2,1,0]]

def get_frames(mp4_file, frame_num_list = [100,200], show_progress = False):
  videogen = skvideo.io.vreader(mp4_file)
  last_idx = np.max(frame_num_list)
  frame_list = []
  frame_idx = 0
  if show_progress:
    print('Scanning Video File...')
    videogen = tqdm(videogen, total=last_idx)
  for frame in videogen:
    frame_idx += 1
    if (frame_idx) in frame_num_list:
      frame_list += [frame]
    if frame_idx >= last_idx:
      break
  return frame_list

"""### Handling confidence thresholds and conf-based column melt"""

def confidence_meltdown(df_slice, conf_thresh=0.8, ref_col = None, limit_melt = 30):
  if ref_col is None:
    # if no reference column specified then take last one
    ref_col = df_slice.columns[-1]
  df_slice.loc[df_slice[ref_col]<conf_thresh, :] = np.nan
  df_slice.fillna(method ='ffill', limit = limit_melt, inplace = True)
  return df_slice

"""### Column change counting function, essential for results"""

def column_change_counter(col_vals, col_name=None):
  # be careful to only give one column, or give a dataframe with the first column to be used as input
  if col_name is None:
    try:
      col_vals = col_vals.to_frame()
    except:
      pass
    col_name = col_vals.columns[0]
  temp_df = col_vals.copy()
  temp_df['change_count'] = 1
  temp_df['sub'] = np.nan
  temp_df['all_count'] = temp_df['change_count'].cumsum()
  temp_df.loc[temp_df[col_name].diff(1)!=0, 'sub'] = temp_df.loc[temp_df[col_name].diff(1)!=0, 'all_count']
  temp_df['sub'] = temp_df['sub'].fillna(method='ffill')
  temp_df['change_count'] = np.subtract(temp_df['all_count'], temp_df['sub'])
  return temp_df['change_count']

"""# Computation Algorithms

## Extract ref xy and median pellet xy from csv
"""

def get_ref_pellet_xy(data):
  ref_x, ref_y = int(np.mean(data.Reference_x)), int(np.mean(data.Reference_y))
  ref_xy = (ref_x,ref_y)
  data = data[data['Pellet_x']!=-1]
  data = data[data['Pellet_likelihood']>0.9]
  pellet_x, pellet_y = int(np.median(data.Pellet_x)), int(np.median(data.Pellet_y))
  
  if (pellet_y-ref_y) < -6:
    pellet_y = ref_y-6
  if (pellet_y-ref_y) > 6:
    pellet_y = ref_y+6
  if (pellet_x-ref_x) < 40:
    pellet_x = ref_x+40
  if (pellet_x-ref_x) > 100:
    pellet_x = ref_x+100
  pellet_xy = (pellet_x,pellet_y)
  return ref_xy, pellet_xy

"""## Extract Confident Pillar XY"""

def get_conf_pillar_xy(data):
  print('Going with pillar xy instead of pellet xy')
  data = data[data['Pillar_likelihood']>0.9]
  #assert len(data) > 400
  pillar_x, pillar_y = int(np.median(data.Pillar_x)), int(np.median(data.Pillar_y))
  pillar_xy = (pillar_x,pillar_y)
  return pillar_xy

"""## Get Pellet Distances per swipe (4 disp algorithms)"""

def get_perSwipe_pellet_distances(csv, ref_xy, pellet_xy, pellet_conf_thresh, dist_algo_frames):
  distances = {}
  last_pidx = -1
  swipes_num_list = csv['swipe_num'].unique()[1:].tolist()
  swipes_num_list.reverse()
  min_accumulative_dist = 500.0
  min_accumulative_dist_alt = 500.0
  base_xy_alt = list(pellet_xy)
  base_xy = [pellet_xy[0], pellet_xy[1]]

  for s_num in swipes_num_list:
    starting_idx = csv[csv['swipe_num']==s_num].index[0]
    ending_idx = csv[csv['swipe_num']==s_num].index[-1]
    swipe_csv = csv[csv['swipe_num']==s_num].copy().reset_index(drop=True)
    swipe_pidx = int(swipe_csv['Pellet_idx'].iloc[0])
    
    if np.max(swipe_csv['Pellet_likelihood']) >= 0.9:
      swipe_csv.loc[swipe_csv['Pellet_likelihood']<pellet_conf_thresh ,'Pellet_x'] = np.nan
      swipe_csv.loc[swipe_csv['Pellet_likelihood']<pellet_conf_thresh ,'Pellet_y'] = np.nan
      swipe_csv['Pellet_x'] = swipe_csv['Pellet_x'].fillna(method='ffill')
      swipe_csv['Pellet_x'] = swipe_csv['Pellet_x'].fillna(method='bfill')
      swipe_csv['Pellet_y'] = swipe_csv['Pellet_y'].fillna(method='ffill')
      swipe_csv['Pellet_y'] = swipe_csv['Pellet_y'].fillna(method='bfill')

    if (last_pidx != swipe_pidx):
      last_pidx = swipe_pidx
      min_accumulative_dist = 500.0
      min_accumulative_dist_alt = 500.0
      # update alt init xy for pellet as well
      base_xy_alt = csv.loc[csv[csv['Pellet_idx']==swipe_pidx].index[0], ['Pellet_x', 'Pellet_y']].values.tolist()
      base_xy = csv.loc[csv[(csv['Pellet_idx']==swipe_pidx)&(csv['swipe_num']!=0)].index[0], ['Pellet_x', 'Pellet_y']].values.tolist()

    initial_xy_alt = csv.loc[(starting_idx-dist_algo_frames), ['Pellet_x', 'Pellet_y']].values.tolist()
    #initial_xy_alt = swipe_csv.loc[:10, ['Pellet_x', 'Pellet_y']].mean().values.tolist() # same as initial xy
    if (ending_idx+dist_algo_frames)>= len(csv):
      final_xy_alt = csv.loc[(len(csv)-1), ['Pellet_x', 'Pellet_y']].values.tolist()
    else:
      final_xy_alt = csv.loc[(ending_idx+dist_algo_frames), ['Pellet_x', 'Pellet_y']].values.tolist()
    initial_dist_to_base_alt = np.round(np.sqrt(np.sum(np.power(np.subtract(base_xy_alt, initial_xy_alt), 2))), 2)
    if initial_dist_to_base_alt < min_accumulative_dist_alt:
      min_accumulative_dist_alt = initial_dist_to_base_alt
    else:
      initial_dist_to_base_alt = min_accumulative_dist_alt
    pellet_dist_alt = np.round(np.sqrt(np.sum(np.power(np.subtract(initial_xy_alt, final_xy_alt), 2))), 2)
    
    
    initial_xy = swipe_csv.loc[:10, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    final_xy = swipe_csv.loc[-10:, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    initial_dist_to_base = np.round(np.sqrt(np.sum(np.power(np.subtract(initial_xy, base_xy), 2))), 2)
    if initial_dist_to_base < min_accumulative_dist:
      min_accumulative_dist = initial_dist_to_base
    else:
      initial_dist_to_base = min_accumulative_dist
    pellet_dist = np.round(np.sqrt(np.sum(np.power(np.subtract(initial_xy, final_xy), 2))), 2)
    
    distances[s_num] = [pellet_dist,                	#5:'pellet_dist', 
                      pellet_dist_alt,            	#6:'pellet_dist_alt', 
                      initial_dist_to_base,       	#7:'pellet_dist_base', 
                      initial_dist_to_base_alt]   	#8:'pellet_dist_base_alt',

  return distances

"""## Generate Pixel-to-MM Conversion reference width"""

def get_estimated_ref_width(mp4_file, verbose = False, frame_nums_list = [0,500,1500,2000], offs=1000):
  widths = []
  frame_nums_list = [x+offs for x in frame_nums_list]
  (rx,ry), _ = get_ref_pellet_xy(get_dat(mp4_file, comb='_'))
  frames_list = get_frames(mp4_file, frame_nums_list)
  for img in frames_list:
    y_spec, x_spec = 10, 30
    img = img[ry-y_spec:ry+y_spec, rx-x_spec:rx+x_spec, :]
    
    gray = cv.cvtColor(img,cv.COLOR_BGR2GRAY)
    ret, thresh = cv.threshold(gray,0,255,cv.THRESH_BINARY_INV+cv.THRESH_OTSU)
    
    #define kernel size  
    kernel = np.ones((4,4),np.uint8)
    
    # Remove unnecessary noise from mask
    thresh = cv.morphologyEx(thresh, cv.MORPH_OPEN, kernel)
    if verbose:
      cv2_imshow(thresh)
    for row in range(thresh.shape[0]):
      th_slice = thresh[row, :]
      try:
        width = np.where(th_slice==0)[0][-1] - np.where(th_slice==0)[0][0]
      except:
        width = 2*x_spec
      if verbose:
        print(width)
      widths += [width]
  returned_width = np.median(widths)
  if returned_width>51.0:
    print('Scale_width limited to 51.0')
    returned_width = 51.0
  elif returned_width<39.0:
    print('Scale_width limited to 39.0')
    returned_width = 39.0
  return returned_width

"""# Result Pipeline Functions with Dynamic Settings

## Preprocess CVProc
Includes substituting the -1s mostly
"""

def preproc_cvpdat(cvp_dat):
  # fix the -1s
  idxs = cvp_dat['pellet_idx'].values.copy()
  starting_index, in_process = 0, False
  # Traverse over all values
  for i in range(len(idxs)):

    # Keep a look out for -1
    if not in_process:
      if idxs[i] == -1:
        # start process and store starting idx
        in_process = True
        starting_index = i
    else:
      # During process, look out for non -1 value
      if not (idxs[i]==-1):
        # When found, end the process
        in_process = False
        val_ = idxs[i]

        # Once found, rewrite all previous values from starting index
        for j in range(starting_index, i):
          idxs[j] = val_
  cvp_dat['pellet_idx'] = idxs

  # Add contours count
  # fix add modify delays
  # other future modifs
  return cvp_dat

"""## Integrating/Combining CVProc to CSV data
plus some preprocessing on the csv data itself. This should be moved to another function
"""

def integrate(csv_dat, cvp_dat, pellet_conf_thresh = 0.93, nose_range_thresh = 136, paw_range_thresh = 90, end_perturbation_frames = 40, verbose=False):
  assert len(cvp_dat) <= len(csv_dat), 'CSV data can not be less than CVProc data'

  # Add pellet_idx
  csv_dat['Pellet_idx'] = cvp_dat['pellet_idx'] # length mismatch will result in NaNs
  csv_dat['Pellet_idx'] = csv_dat['Pellet_idx'].fillna(-1)

  # Combine confident values of pellet location
  modif_counter = 0
  conf_px = csv_dat['Pellet_x'].values
  conf_py = csv_dat['Pellet_y'].values
  cv_px = cvp_dat['pellet_x'].values
  cv_py = cvp_dat['pellet_y'].values
  likelihoods = csv_dat['Pellet_likelihood'].values
  last_conf_xy = (conf_px[0], conf_py[0])
  for i in range(len(cvp_dat)):
    if likelihoods[i] <= pellet_conf_thresh:
      modif_counter += 1
      # can make use of pellet xy dists here
      # dist = get_dist(last_conf_xy, (cv_px[i], cv_py[i]) )
      # can also make use of number of contours found during cvproc
      # via roiCnt_list
      conf_px[i] = cv_px[i]
      conf_py[i] = cv_py[i]
      likelihoods[i] = 0.9 # MODIFY THIS INVERSELY WITH PRV DISTANCE
    else:
      last_conf_xy = (conf_px[i], conf_py[i])
  # Swap in finalized values
  csv_dat['Pellet_x'] = conf_px
  csv_dat['Pellet_y'] = conf_py
  csv_dat['Pellet_likelihood'] = likelihoods
  #print(f'Modified {modif_counter} pellet locations')

  # Add cv_pellet_x and cv_pellet_y
  csv_dat['cv_pellet_x'] = cvp_dat['pellet_x'].copy() # length mismatch will result in NaNs
  csv_dat['cv_pellet_x'] = csv_dat['cv_pellet_x'].fillna(-1)
  csv_dat['cv_pellet_y'] = cvp_dat['pellet_y'].copy() # length mismatch will result in NaNs
  csv_dat['cv_pellet_y'] = csv_dat['cv_pellet_y'].fillna(-1)

  # Add the change counter for cv x and y
  csv_dat['count_x'] = column_change_counter(csv_dat['cv_pellet_x'])
  csv_dat['count_y'] = column_change_counter(csv_dat['cv_pellet_y'])
  csv_dat['count'] = csv_dat[['count_x', 'count_y']].apply(np.min, 1)

  # Add some post processing columns for later use
  rf_xy, pl_xy = get_ref_pellet_xy(csv_dat)
  csv_dat['tplltx'] = pl_xy[0]
  csv_dat['tpllty'] = pl_xy[1]
  csv_dat = pd.eval("pllt_distance = ((csv_dat.Pellet_x-csv_dat.tplltx)**2+(csv_dat.Pellet_y-csv_dat.tpllty)**2)**0.5", target=csv_dat)
  csv_dat = pd.eval("cv_pllt_distance = ((csv_dat.cv_pellet_x-csv_dat.tplltx)**2+(csv_dat.cv_pellet_y-csv_dat.tpllty)**2)**0.5", target=csv_dat)
  
  

  # Process csv_dat as well
  #csv_dat = post_process_csv_dat(csv_dat, nose_range_thresh, paw_range_thresh)
  #csv_dat['swipe_num'] = number_clusters(csv_dat['in_range'])
  return csv_dat

def make_mouse_res_old(csv):
  results = {}
  for s_num in csv['swipe_num'].unique()[1:]:
    swipe_csv = csv[csv['swipe_num']==s_num].copy().reset_index(drop=True)
    initial_xy = swipe_csv.loc[:10, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    initial_pidx = int(swipe_csv['Pellet_idx'].iloc[0])
    final_xy = swipe_csv.loc[-10:, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    final_pidx = int(swipe_csv['Pellet_idx'].iloc[-1])
    pellet_dist = np.round(np.sqrt(np.sum(np.power(np.subtract(initial_xy, final_xy), 2))), 2)
    # tray_moved, no-pellet-swipe, pellet eaten, pellet moved, swipe missed, other
    swipe_breadth = round(np.max(swipe_csv['RightHand_x'])-np.min(swipe_csv['RightHand_x']), 2)
    swipe_reach = round(np.max(swipe_csv['RightHand_y'])-np.min(swipe_csv['RightHand_y']), 2)
    swipe_apex = round(np.max(swipe_csv['RightHand_y']), 2)

    distance_travelled = np.sum( (swipe_csv['RightHand_x'].diff(1).apply(lambda x: x*x).dropna()+swipe_csv['RightHand_y'].diff(1).apply(lambda x: x*x).dropna()).apply(lambda x: np.sqrt(x)) )

    if not (initial_pidx == final_pidx):
      res = 'Tray Moved'
    elif (initial_xy[0] == -1):
      res = 'Swiping with no Pellet'
    elif (final_xy[0] == -1):
      res = 'Pellet Eaten'
    elif (pellet_dist>2):
      res = 'Pellet Moved'
    elif (pellet_dist<=2):
      res = 'Swipe Missed'
    else:
      res = 'Other'

    results[s_num] = [initial_pidx, res, swipe_breadth, swipe_reach, distance_travelled, pellet_dist, swipe_apex]
  return results

"""## Swipes Function"""

attention_score = []

def add_swipes_col(csv_dat, rh_conf_thresh=0.7, ns_conf_thresh=0.7, paw_dist_thresh = 110, nose_dist_thresh = 110, cons_frames=8, ears_dist_thresh = 200, tail_dist_thresh = 170, adjacent_frames = 8):
  global cols_dict
  global attention_score

  filt_df = csv_dat.copy()
  # Filter by confidence thresholds
  for n,c in [('RightHand', rh_conf_thresh), ('Nose', ns_conf_thresh)]:
    filt_df.loc[:, cols_dict[n]] = confidence_meltdown(filt_df.loc[:, cols_dict[n]], c)
  filt_df = filt_df.dropna()

  # Filter by distance Thresholds
  ref_xy, pellet_xy = get_ref_pellet_xy(filt_df)
  filt_df = pd.eval("nose_distance = ((filt_df.Nose_x-filt_df.Reference_x)**2+(filt_df.Nose_y-filt_df.Reference_y)**2)**0.5", target=filt_df)
  attention_score = filt_df.nose_distance.copy()
  filt_df = pd.eval("paw_distance = ((filt_df.RightHand_x-pellet_xy[0])**2+(filt_df.RightHand_y-pellet_xy[1])**2)**0.5", target=filt_df)
  filt_df = pd.eval("tail_distance = ((filt_df.TailBase_x-pellet_xy[0])**2+(filt_df.TailBase_y-pellet_xy[1])**2)**0.5", target=filt_df)
  filt_df = pd.eval("l_ear_distance = ((filt_df.LeftEar_x-pellet_xy[0])**2+(filt_df.LeftEar_y-pellet_xy[1])**2)**0.5", target=filt_df)
  filt_df = pd.eval("r_ear_distance = ((filt_df.RightEar_x-pellet_xy[0])**2+(filt_df.RightEar_y-pellet_xy[1])**2)**0.5", target=filt_df)
  filt_df['m_ear_distance'] = (filt_df['l_ear_distance'] + filt_df['r_ear_distance'])/2
  
  filt_df = filt_df[filt_df['nose_distance']<nose_dist_thresh]
  filt_df = filt_df[filt_df['paw_distance']<paw_dist_thresh]
  filt_df = filt_df[filt_df['tail_distance']>tail_dist_thresh]
  filt_df = filt_df[filt_df['m_ear_distance']<ears_dist_thresh]

  csv_dat['swipe_num'] = 0
  try: 
    # Create a swipe index col and swap in the distance values
    swipe_col = pd.DataFrame([-1]*(np.max(filt_df.index)+1))
    swipe_col.loc[filt_df.index] = filt_df['paw_distance']

    # Process to fill all gaps using last true value
    swipe_col[swipe_col==-1] = np.nan
    swipe_col = swipe_col.fillna(method='ffill').fillna(0)

    # Get rates, negative rates indicate movement toward pellet
    swipe_col = swipe_col.diff(1)
    swipe_col[swipe_col<0] = -1
    swipe_col[swipe_col>0] = 1

    # Get rolling mean, where N continuous negative motions will generate Y avg rate for cutoff purposes
    swipe_col = swipe_col.rolling(cons_frames).mean()
    swipe_col[swipe_col>-0.5] = 0
    swipe_col[swipe_col<=-0.5] = 1
    # Now 1s indicate indexes where motion was consistently towards pellet

    # Taking a differntial will get starting and ending points
    #swipe_col = swipe_col.diff(1)
    #swipe_col[swipe_col<0] = 0
    # cumsum on only 1s will get total swipes
    #swipe_col = swipe_col.cumsum()

    #
    swipe_col[swipe_col==1] = True
    swipe_col[swipe_col==0] = np.nan
    swipe_col = swipe_col.fillna(method='ffill', limit=adjacent_frames).fillna(False)
    swipe_col = number_clusters(swipe_col.values)

    csv_dat.loc[ :len(swipe_col)-1 , 'swipe_num'] = swipe_col
  except Exception as e:
    print(f'Did not add swipes, due to conditions mismatch... ', end=' ')
  return csv_dat

"""## Add pellet eaten column"""

def pellet_eaten_DLC(csv_dat, verbose = False):
  pert_frms = 30
  csv_dat['dlc_eaten'] = False
  for pell_idx in range(1,21):
    try:
      temp_pellet_idx_x = csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx)&(csv_dat['swipe_num']==0) , :][['Pellet_x']]
      temp_pellet_idx_x['temp_change_counter'] = column_change_counter(temp_pellet_idx_x)
      eaten_index = np.min(temp_pellet_idx_x.loc[ (temp_pellet_idx_x['Pellet_x']==-1)&(temp_pellet_idx_x['temp_change_counter']>=pert_frms) , :].index)
      eaten_index -= (pert_frms+15)
      pellet_end_index = np.max(  csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx) , :].index  )
      csv_dat.loc[range(int(eaten_index), int(pellet_end_index)), 'dlc_eaten'] = True
    except Exception as e:
      if verbose:
        print(f'Pellet {pell_idx} encountered {e}')
        print(f'Pellet {pell_idx} was either not eaten or encountered an error')
  return csv_dat

def pellet_eaten_CV(csv_dat, verbose = False):
  end_perturbation_frames = 30
  csv_dat['cv_eaten'] = False
  for pell_idx in range(1,21):
    try:
      eaten_index = np.min(csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx)&(csv_dat['count']>=end_perturbation_frames)&(csv_dat['cv_pellet_y']==-1) , :].index)
      eaten_index -= (end_perturbation_frames+15)
      pellet_end_index = np.max(csv_dat[csv_dat['Pellet_idx']==pell_idx].index)
      csv_dat.loc[range(int(eaten_index), int(pellet_end_index)), 'cv_eaten'] = True
    except Exception as e:
      if verbose:
        print(f'Pellet {pell_idx} encountered {e}')
        print(f'Pellet {pell_idx} was either not eaten or encountered an error')
  return csv_dat

"""## Add pillar sighting column"""

def pillar_sighting(csv_dat, verbose = False):
  end_perturbation_frames = 30
  csv_dat['pillar_sighted'] = csv_dat['Pillar_likelihood']>0.8
  csv_dat['pillar_count'] = column_change_counter(csv_dat['pillar_sighted'])
  csv_dat['pillar_visible'] = False

  for pell_idx in range(1,21):
    try:
      displd_index = np.min(
          csv_dat.loc[   (csv_dat['Pellet_idx']==pell_idx)     &     (csv_dat['Pillar_likelihood']>=0.8)   &   (csv_dat['pillar_count']>=1)     , :         ].index
          )
      displd_index -= (end_perturbation_frames+4)
      pellet_end_index = np.max(csv_dat[csv_dat['Pellet_idx']==pell_idx].index)
      if verbose:
        print(csv_dat.loc[   (csv_dat['Pellet_idx']==pell_idx)     &     (csv_dat['Pillar_likelihood']>=0.8)   &   (csv_dat['pillar_count']>=1)     , :         ].index)
        print(f'{pell_idx} has {displd_index} to {pellet_end_index}')
      csv_dat.loc[range(int(displd_index), int(pellet_end_index)), 'pillar_visible'] = True
    except Exception as e:
      if verbose:
        print(f'Pellet {pell_idx} encountered {e}')
        print(f'Pellet {pell_idx} was either not eaten or encountered an error')
  return csv_dat

"""## Pellet Pillar Displacment Algorithm"""

def pellet_displaced(csv_dat, verbose = False):
  pert_frms = 30
  disp_dist_thresh = 3.6
  csv_dat['cv_displaced'] = False
  csv_dat['dlc_displaced'] = False
  
  for pell_idx in range(1,21):
    try:
      temp_pellet_idx_displ = csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx)&(csv_dat['swipe_num']==0) , :][['cv_pllt_distance']]
      try:
        temp_pellet_idx_displ = temp_pellet_idx_displ - np.min(temp_pellet_idx_displ[:20])
      except:
        pass
      temp_pellet_idx_displ['temp_change_counter'] = column_change_counter(temp_pellet_idx_displ)
      disp_index = np.min(temp_pellet_idx_displ.loc[ (temp_pellet_idx_displ['cv_pllt_distance']>=disp_dist_thresh)&(temp_pellet_idx_displ['temp_change_counter']>=pert_frms) , :].index)
      disp_index -= (pert_frms+15)
      pellet_end_index = np.max(  csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx) , :].index  )
      csv_dat.loc[range(int(disp_index), int(pellet_end_index)), 'cv_displaced'] = True
    except Exception as e:
      if verbose:
        print(f'Pellet {pell_idx} encountered {e}')
        print(f'Pellet {pell_idx} was either not cv_displaced or encountered an error')
  for pell_idx in range(1,21):
    try:
      temp_pellet_idx_displ = csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx)&(csv_dat['swipe_num']==0) , :][['pllt_distance']]
      try:
        temp_pellet_idx_displ = temp_pellet_idx_displ - np.min(temp_pellet_idx_displ[:20])
      except:
        pass
      temp_pellet_idx_displ['temp_change_counter'] = column_change_counter(temp_pellet_idx_displ)
      disp_index = np.min(temp_pellet_idx_displ.loc[ (temp_pellet_idx_displ['pllt_distance']>=disp_dist_thresh)&(temp_pellet_idx_displ['temp_change_counter']>=pert_frms) , :].index)
      disp_index -= (pert_frms+15)
      pellet_end_index = np.max(  csv_dat.loc[ (csv_dat['Pellet_idx']==pell_idx) , :].index  )
      csv_dat.loc[range(int(disp_index), int(pellet_end_index)), 'dlc_displaced'] = True
    except Exception as e:
      if verbose:
        print(f'Pellet {pell_idx} encountered {e}')
        print(f'Pellet {pell_idx} was either not dlc_displaced or encountered an error')
  return csv_dat

"""
## Making results using swipe_num"""

def make_mouse_res(csv, ref_xy, pellet_xy, scale_pixels = 45.0, pellet_conf_thresh = 0.9, eaten_algo = 'dlc_eaten', alt_distance = True, dist_algo_frames = 4, print_res=False):
  global attention_score
  # Get swipe distances arranged and computed in advance, to apply sweep corrections
  distances = get_perSwipe_pellet_distances(csv, ref_xy, pellet_xy, pellet_conf_thresh, dist_algo_frames)

  AT_score_counts = (attention_score>110).value_counts()
  AT_score = AT_score_counts.loc[False]/ (AT_score_counts.loc[True]+AT_score_counts.loc[False])
  AT_score = round(AT_score*100, 2)
  AT_score

  results = {}
  scale_pixels = scale_pixels/10
  displaced = [False]*25
  eaten = [False]*25
  # Make all pellets their default status
  pell_status_dict = {}
  for i in range(0,25):
    pell_status_dict[i] = 'untouched'
  
  # Swipe loop
  for s_num in csv['swipe_num'].unique()[1:]:
    #swipe_csv = csv[csv['swipe_num']==s_num].copy().reset_index(drop=True)

    starting_idx = csv[csv['swipe_num']==s_num].index[0]
    ending_idx = csv[csv['swipe_num']==s_num].index[-1]
    FPS = 60
    seconds = round((csv[csv['swipe_num']==s_num].index[0]/FPS)%60, 1)
    minutes = int((csv[csv['swipe_num']==s_num].index[0]/FPS)/60)
    minutes = str(minutes) if len(str(minutes))>1 else '0'+str(minutes)
    seconds = str(seconds) if len(str(int(seconds)))>1 else '0'+str(seconds)
    timestamp = f'{minutes}:{seconds}'
    
    swipe_csv = csv[csv['swipe_num']==s_num].copy().reset_index(drop=True)

    if np.max(swipe_csv['Pellet_likelihood']) >= 0.9:
      swipe_csv.loc[swipe_csv['Pellet_likelihood']<pellet_conf_thresh ,'Pellet_x'] = np.nan
      swipe_csv.loc[swipe_csv['Pellet_likelihood']<pellet_conf_thresh ,'Pellet_y'] = np.nan
      swipe_csv['Pellet_x'] = swipe_csv['Pellet_x'].fillna(method='ffill')
      swipe_csv['Pellet_x'] = swipe_csv['Pellet_x'].fillna(method='bfill')
      swipe_csv['Pellet_y'] = swipe_csv['Pellet_y'].fillna(method='ffill')
      swipe_csv['Pellet_y'] = swipe_csv['Pellet_y'].fillna(method='bfill')

    
    initial_xy_alt = csv.loc[(starting_idx-dist_algo_frames), ['Pellet_x', 'Pellet_y']].values.tolist()
    if (ending_idx+dist_algo_frames)>= len(csv):
      final_xy_alt = csv.loc[len(csv)-1, ['Pellet_x', 'Pellet_y']].values.tolist()
    else:
      final_xy_alt = csv.loc[(ending_idx+dist_algo_frames), ['Pellet_x', 'Pellet_y']].values.tolist()
    initial_dist_to_base_alt = distances[s_num][3]
    pellet_dist_alt = distances[s_num][1]
  
    initial_xy = swipe_csv.loc[:10, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    final_xy = swipe_csv.loc[-10:, ['Pellet_x', 'Pellet_y']].mean().values.tolist()
    initial_dist_to_base = distances[s_num][2]
    pellet_dist = distances[s_num][0]

    sel_pellet_dist = distances[s_num][2]
    #sel_pellet_dist = initial_dist_to_base_alt
    if sel_pellet_dist>400:
      sel_pellet_dist = 0
    
    initial_pidx = int(swipe_csv['Pellet_idx'].iloc[0])
    final_pidx = int(swipe_csv['Pellet_idx'].iloc[-1])
    
    # tray_moved, no-pellet-swipe, pellet eaten, pellet moved, swipe missed, other
    swipe_right_max = round(np.max(swipe_csv['RightHand_x'])-round(ref_xy[0], 2), 2)
    swipe_left_max = round(np.min(swipe_csv['RightHand_x'])-round(ref_xy[0], 2), 2)
    swipe_breadth = round(np.max(swipe_csv['RightHand_x'])-np.min(swipe_csv['RightHand_x']), 2)
    swipe_reach = round(np.max(swipe_csv['RightHand_y'])-np.min(swipe_csv['RightHand_y']), 2)
    swipe_apex = round(np.max(swipe_csv['RightHand_y']), 2)-round(ref_xy[1], 2)
    swipe_starting_depth = round(np.min(swipe_csv['RightHand_y']), 2)-round(ref_xy[1], 2)
    final_eaten_status = swipe_csv.loc[len(swipe_csv)-1, eaten_algo]
    final_pillar_vis_status = swipe_csv.loc[len(swipe_csv)-1, 'pillar_visible']
    swipe_apex = round(swipe_apex/scale_pixels, 2) # This is now in mm

    swipe_breadth = round(swipe_breadth/scale_pixels, 2) # This is now in mm
    swipe_reach = round(swipe_reach/scale_pixels, 2) # This is now in mm
    swipe_right_max = round(swipe_right_max/scale_pixels, 2) # This is now in mm
    swipe_left_max = round(swipe_left_max/scale_pixels, 2) # This is now in mm

    distance_travelled = np.sum( (swipe_csv['RightHand_x'].diff(1).apply(lambda x: x*x).dropna()+swipe_csv['RightHand_y'].diff(1).apply(lambda x: x*x).dropna()).apply(lambda x: np.sqrt(x)) )
    distance_travelled = round(distance_travelled/scale_pixels, 2) # This is now in mm

    if not (initial_pidx == final_pidx):
      res = 'Tray Moved'
  
    elif np.max(swipe_csv['Pellet_likelihood']) < 0.8:
      res = 'UncertainPellet'

    elif pell_status_dict[initial_pidx] == 'eaten':
      res = 'Swiping with no Pellet'
    
    elif final_eaten_status==True:
      res = 'Pellet Eaten'
      pell_status_dict[initial_pidx] = 'eaten'
    
    elif pell_status_dict[initial_pidx] == 'displaced':
      if (sel_pellet_dist>4):
        res = 'pellet moved (post displacement)'
      else:
        res = 'pellet unmoved (post displacement)'
      
    elif pell_status_dict[initial_pidx] == 'untouched':
      if (sel_pellet_dist>2)&(final_pillar_vis_status):
        res = 'Pellet Displaced from Pillar'
        pell_status_dict[initial_pidx] = 'displaced'
      else:
        res = 'Swipe Missed'
    
    else:
      res = 'other'
    
    # Additional computable parameters/ Auxiliary calculations
    swipe_duration = round(((ending_idx - starting_idx)/60), 2)
    speed = round((distance_travelled/swipe_duration), 2)
    area = round((swipe_breadth*swipe_reach), 2)

    # Add swipe Results
    results[s_num] = [timestamp, swipe_duration, initial_pidx, res, swipe_breadth, swipe_reach, distance_travelled, swipe_apex, swipe_starting_depth, swipe_right_max, swipe_left_max, speed, area, pellet_dist, pellet_dist_alt, initial_dist_to_base, initial_dist_to_base_alt, starting_idx, ending_idx, final_pillar_vis_status]
  initial_pidx              = 'Pellet #'
  res                       = 'Reach Outcome'
  swipe_breadth             = 'Swipe Breadth (mm)'
  swipe_reach               = 'Swipe Reach (mm)'
  distance_travelled        = 'Swipe Distance (mm)'
  pellet_dist               = 'pellet_dist'
  pellet_dist_alt           = 'pellet_dist_alt'
  initial_dist_to_base      = 'pellet_dist_base'
  initial_dist_to_base_alt  = 'pellet_dist_base_alt'
  swipe_apex                = 'Swipe Apex (mm, relative to reference Y)'
  starting_idx              = 's_idx'
  ending_idx                = 'e_idx'
  timestamp                 = 'Timestamp'
  swipe_right_max           = 'Swipe Right Bound (mm, relative to reference X)'
  swipe_left_max            = 'Swipe Left Bound (mm, relative to reference X)'
  swipe_starting_depth      = 'swipe_reach_min'
  swipe_duration            = 'Swipe Duration (s)'
  speed                     = 'Speed (mm/s)'
  area                      = 'Area (mm^2)'
  final_pillar_vis_status   = 'pillar_vis'

  # The column/index names line must match the above line where results are appended to the dict
  index_names = [timestamp, swipe_duration, initial_pidx, res, swipe_breadth, swipe_reach, distance_travelled, swipe_apex, swipe_starting_depth, swipe_right_max, swipe_left_max, speed, area, pellet_dist, pellet_dist_alt, initial_dist_to_base, initial_dist_to_base_alt, starting_idx, ending_idx, final_pillar_vis_status]

  # Set index name for swipe numbers
  result_DF = pd.DataFrame(results, index = index_names).T
  result_DF.index.name = 'Swipe_num'

  summary_dict = pell_status_dict
  summary_dict['Attention'] = AT_score

  if print_res:
    print(f'Attention score was {AT_score}%')
    for i in range(20):
      print(f'Pellet {i+1} was {pell_status_dict[i]}')
  return result_DF, summary_dict

"""# Annotate"""

def add_anno(frame, xy, color=(0, 255, 0), size=1, thickness=2):
  # the command modifies the input img
  cv.circle(frame, xy, size, color, thickness)
  return frame

"""# Generate Summary"""

[x+1 for x in [1,2,3,1]]

def gamma_corr(img):
  gamma = 0.36
  lookUpTable = np.empty((1,256), np.uint8)
  for i in range(256):
    lookUpTable[0,i] = np.clip(pow(i / 255.0, gamma) * 255.0, 0, 255)
  img = cv.LUT(img, lookUpTable)
  return img

def gen_summ(csv_dat, summ_dict, filename, overwrite = False, save_directory = './verification'):
  text_file_name = os.path.basename( filename.replace('.mp4', '_summary.txt') )
  summ_file_name = os.path.basename( filename.replace('.mp4', '_summary.png') )

  if overwrite == False:
    text_file = os.path.join(save_directory, text_file_name)
    png_file = os.path.join(summ_file_name, save_directory)
    csv_file = os.path.join(save_directory,text_file_name.replace('.txt', '.csv'))
    files_available = True
    for f in [text_file_name, summ_file_name+'.png', text_file_name.replace('.txt', '.csv')]:
      fp = os.path.join(save_directory, f)
      if not os.path.exists(fp):
        # print(f'{f} was missing')
        files_available = False
    if files_available:
      print('Summary overwrite skipped, all files already present')
      return None

  if -1 in csv_dat['Pellet_idx'].unique():
    summ_dict[-1] = 'NoPell'
  pell_to_frames_df = pd.DataFrame(
        [[pidx, 
          np.max(csv_dat[(csv_dat['Pellet_idx']==pidx)].index[ : -np.min([150, len(csv_dat[(csv_dat['Pellet_idx']==pidx)].index)-1])    ]),
          f'{pidx} - {summ_dict[pidx].upper()}',
          csv_dat.loc[np.max(csv_dat[(csv_dat['Pellet_idx']==pidx)].index[ :   -np.min([150, len(csv_dat[(csv_dat['Pellet_idx']==pidx)].index)-1])      ]), ['Pellet_x', 'Pellet_y']].values.tolist()
          ] for pidx in csv_dat['Pellet_idx'].unique()], columns = ['pellet', 'last_clear_frame', 'window_text', 'pell_loc']
    )
  # pell_to_frames_df = pell_to_frames_df[pell_to_frames_df['pellet']>0].reset_index(drop=True)
  # Generating summary data/frames
  _, pell_center_xy = get_ref_pellet_xy(csv_dat)
  #pill_xy = get_conf_pillar_xy(csv_dat)
  plcx = pell_center_xy[0]
  plcy = pell_center_xy[1]
  summ_dict['pellet_center_x'] = plcx
  summ_dict['pellet_center_y'] = plcy
  picking_frames = [(num_x if num_x>0 else 1) for num_x in pell_to_frames_df['last_clear_frame'].values.tolist()]
  summ_frames = get_frames(filename, picking_frames, show_progress = True)
  #assert (len(summ_frames) == len(np.asarray([pell_to_frames_df['pellet'].values.tolist()))), 'Length mismatch in gen_summ'
  pell_to_frames_df['Img'] = summ_frames
  pell_to_frames_df.to_csv(os.path.join(save_directory,text_file_name.replace('.txt', '.csv')), sep='\t')



  frame_DF = pell_to_frames_df.copy()

  w = 24
  h_up, h_down = 15, 60
  alpha, beta = 2.0, 0.0
  cut_to_dims = lambda img: img[plcy-h_up: plcy+h_down, plcx-w: plcx+w, :]
  add_center = lambda img: add_anno(img, pell_center_xy)
  #add_center2 = lambda img: add_anno(img, pill_xy, color=(255,255,0))
  gamma_correction = lambda img: cv.convertScaleAbs(img, alpha=alpha, beta=beta)
  cnt_text = lambda imgText: cv.putText(imgText[0], imgText[1], (4,10), fontFace = cv.FONT_HERSHEY_DUPLEX, fontScale = 0.2, color = (255,0,0))
  add_pell_anno = lambda imgPell: add_anno(imgPell[0], (int(imgPell[1][0]), int(imgPell[1][1])), color=(0,0,255))

  dubL = lambda img: get_thresh(cut_to_dims(img))

  thresh_n_mask = lambda img: get_thresh(img, mask=mean_map)

  frame_DF['Img'] = frame_DF['Img'].apply( gamma_correction )
  frame_DF['thresh'] = frame_DF['Img'].apply(dubL)
  mean_map = simple_thresh(np.mean(frame_DF['thresh'].apply(lambda x: x.astype(float)).values).astype(np.uint8))
  frame_DF['Img'] = frame_DF['Img'].apply(add_center)
  #frame_DF['Img'] = frame_DF['Img'].apply(add_center2)
  frame_DF['Img'] = frame_DF[['Img', 'pell_loc']].apply(add_pell_anno, axis=1)
  frame_DF['Img'] = frame_DF['Img'].apply(cut_to_dims)
  def cut_thresh_mask_point(img):
    c_img = cut_to_dims(img)
    mask = thresh_n_mask(c_img)
    

  #frame_DF['Img'] = frame_DF['Img'].apply(thresh_n_mask)
  frame_DF['Img'] = frame_DF[['Img', 'window_text']].apply(cnt_text, axis=1)


  frame_DF = frame_DF.sort_values('pellet').reset_index(drop=True)


  # Make stitched image
  per_row_spots = 8
  spots = len(frame_DF)
  rows = int(spots/per_row_spots)+1+1
  stitched_image = np.zeros((rows*80,per_row_spots*50,3))
  # stitched_image = np.zeros((rows*80,per_row_spots*50))
  spot = 0
  for patch in frame_DF.Img.values:
    row = int(spot/per_row_spots)
    col = spot%per_row_spots
    stitched_image [row*80:(row+1)*80-5,col*50:(col+1)*50-2,:] = patch
    # stitched_image [row*80:(row+1)*80-5,col*50:(col+1)*50-2] = patch
    spot += 1

  # Ready the text to be written
  text = ''
  for i in range (1, 21):
    if i <10: text+=' '
    text += str(i) + '-' + summ_dict[i].upper()[0:2]
    if ((i)%per_row_spots) == 0:
      text += '\n'
    else:
      text += ' '
  #print(text)

  # write the text on the input image
  text_offset = 0
  for t in text.split('\n'):
    cv.putText(stitched_image, t, (4,text_offset+(rows-1)*80+15), fontFace = cv.FONT_HERSHEY_DUPLEX, fontScale = 0.4, color = (255,170,20))
    text_offset += 20
  #cv2_imshow(stitched_image)

  #cv2_imshow(stitched_image)      
  save_img(stitched_image, summ_file_name, save_directory)
  with open(os.path.join(save_directory, text_file_name), 'w') as wF:
    for key in summ_dict.keys():
      wF.write(f'{key}: {summ_dict[key]}\n')

  return None

"""# Result Pipeline (Main Function)"""

def result_pipeline(file_path, rhct=0.7, nsct=0.9, pdst=90, ndst=90, const_=8, overwrite_summ = False, verbose=False, alt_distance = False, print_res = False, summ_dir = './verification'):
  if verbose:
    print([rhct, nsct, pdst, ndst, const_])
  if not os.path.exists(summ_dir):
    try:
      print('Creating summary directory')
      os.mkdir(summ_dir)
    except:
      print (f'Couldn\'t make summary directory {summ_dir}')
      raise
  #try:
  #except:
  #  raise f"Problem in finding csv or cvp file for {file_path}"
  t = time.time()
  print('Loading Data... ', end='')
  csv_data = get_dat(file_path, comb='_')
  cvp_data = get_cvpdat(file_path)

  rf_xy, pl_xy = get_ref_pellet_xy(csv_data)
  cvp_data = preproc_cvpdat( cvp_data )
  
  nl = lambda: f' ({round(time.time() - t, 3)} s)\n'
  print(f'Done{nl()}Integrating Dataframes... ', end='')
  csv = integrate(csv_data, cvp_data )
  print(f'Done{nl()}Eaten algorithm... ', end='')
  csv = pellet_eaten_CV(csv)
  print(f'Done{nl()}pillar algorithm... ', end='')
  csv = pillar_sighting(csv)
  print(f'Done{nl()}swipes detection... ', end='')
  csv = add_swipes_col(csv, rh_conf_thresh=rhct, ns_conf_thresh=nsct, paw_dist_thresh = pdst, nose_dist_thresh = ndst, cons_frames=const_)
  print(f'Done{nl()}eaten algorithm 2... ', end='')
  csv = pellet_eaten_DLC(csv)
  print(f'Done{nl()}displacement algorithm... ', end='')
  csv = pellet_displaced(csv)
  print(f'Done{nl()}Results Analysis... ', end='')

  results, summary = make_mouse_res(csv, rf_xy, pl_xy, get_estimated_ref_width(file_path), alt_distance = alt_distance)
  results.to_excel(os.path.join(summ_dir, os.path.basename(file_path.replace('.mp4', '.xlsx'))))

  print(f'Done. {nl()}Generating Summary... ', end='')
  
  AT_score = summary['Attention']
  gen_summ(csv, summary, file_path, save_directory = summ_dir, overwrite = overwrite_summ)
  if print_res:
    print(f'Attention score was {AT_score}%')
    for i in range(20):
      print(f'Pellet {i+1} was {summary[i]}')
  return results

def gen_all_res(dir = './', overwrite_summ = False, summ_dir = './verification'):
  files = fetch_paths(dir)
  for file in files:
    try:
      print('\n')
      print(f'Generating results for {file}...')
      ress_df = result_pipeline(
        file_path=file,
        rhct=0.41, 
        nsct=0.991, 
        pdst=90, 
        ndst=136, 
        const_=3,
        overwrite_summ = overwrite_summ,
        summ_dir = summ_dir
        )
      ress_df.to_excel(file.replace(".mp4", ".xlsx"))
    except Exception as e:
      print(f'Failed to generate results for "{file}" due to error: {e}')

"""# Run"""

gen_all_res('./')

