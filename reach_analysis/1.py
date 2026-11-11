"""# Imports"""

import os
import cv2
import skvideo.io
import numpy as np
import pandas as pd
from tqdm import tqdm
from glob import glob
cv2_imshow = cv2.imshow

"""# Finalized Functions (Dynamic Settings)

### fetch all file paths
"""

def fetch_paths(directory = './', extension='.mp4'):
  paths = []
  for root, dirs, files in os.walk(directory):
    for file in files:
      if file.endswith(extension):
        paths += [os.path.join(root, file)]
  return paths

"""### Get CSV Data"""

def get_dat(mp4_file, roll_length = 7):
  # csv file will be named after the mp4, and will be in the same directory
  # WARNING! Post CV proc this will return both files if created with .csv extension
  csv_file = glob( mp4_file.replace('.mp4', '*.csv') )[0]
  
  # Create headers from first 3 rows, 1st is unused, 2nd is part name, 3rd is x/y/likelihood
  cols = [x+' '+y for x,y in list(zip(  pd.read_csv(csv_file, nrows=2).values.tolist()[0], pd.read_csv(csv_file, nrows=2).values.tolist()[1]  ))]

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

"""### Template Matching"""

def find_match(img, template, offset_x=0, offset_y=0, show=False):
  # For most of the videos, offset_x is 150 and offset_y is 10
  
  # Pick a single color channel (instead of grayscale, to save computation)
  img = img[:,:,0].copy()
  template = template[:, :,0]

  # Select template matching method
  method = eval('cv2.TM_CCOEFF')

  # Apply template Matching
  res = cv2.matchTemplate(img, template, method)
  min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

  # If the method is TM_SQDIFF or TM_SQDIFF_NORMED, take minimum, otherwise take maximum point
  # Taking min/max matches only one instance, we can take threshold for multiple instances
  if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
      top_left = min_loc
  else:
      top_left = max_loc
  
  if show:
    # Display image with bounded box on matched location 
    w, h = template.shape[::-1]
    bottom_right = (top_left[0] + w, top_left[1] + h)
    img2 = cv2.rectangle(img,top_left, bottom_right, 255, 2)
    cv2_imshow(img2)
  
  return top_left[0]-offset_x, top_left[1]-offset_y

"""### Foreground extraction via Thresholding and Morphological Ops"""

def get_thresh(img,
               show=False,
               apply_opening=True,
               apply_erosion=True,
               kernel_opn=np.ones((6,6),np.uint8),
               kernel_cls = np.ones((5,5),np.uint8)
               ):
  
  # Convert to grayscale
  gray = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)

  # Apply Otsu's Binary Thresholding
  ret, thresh = cv2.threshold(gray,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
  #thresh = cv2.adaptiveThreshold(gray,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,11,2) # Adaptive Thresholding is also an option
  #thresh = cv2.bitwise_not(thresh)

  # Noise Removal
  if apply_opening:
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel_opn , iterations = 1)
  if apply_erosion:
    thresh = cv2.erode(thresh ,kernel_cls, iterations=1)
  
  # Display Results
  if show:
    cv2_imshow(thresh)
  
  return thresh

"""### Extract Current Pellet Area"""

def get_cur_pellet_roi(frame, ref_x, ref_y, show=False,
    # Estimated tray ROI must be specified for pellet ROI extraction
    left_of_x=-10,
    right_of_x=590,
    above_y=50,
    below_y=30,

    # pellet xy can be gotten from the same function
    get_xy=False,
    area_thresh = 10, # inidicative of what size can NOT be a pellet

    # check_rows indicates how many rows to consider when determining width of neck of swiping area
    check_rows=12  
    ):
  
  # Extract specified tray ROI, and take threshold
  tray_roi = frame[ref_y-above_y: ref_y+below_y  , ref_x-left_of_x: ref_x+right_of_x ,[2,1,0]]
  tray_thresh = get_thresh(tray_roi)
  if show:
    cv2_imshow(tray_roi)
    cv2_imshow(tray_thresh)
  
  # Calculate neck center by checking first few rows and taking their mean
  # Center is taken as mean of avg left/right extremes
  n_left_list = []
  n_right_list = []
  for i in range(0, check_rows):
    neck = np.where(tray_thresh[i,:]<1)
    try:
      n_left_list+=[np.min(neck)-6]
    except:
      neck = [0]
      n_left_list+=[np.min(neck)-6]
    n_right_list+=[np.max(neck)+6]
  n_left = int(np.mean(n_left_list))
  n_right = int(np.mean(n_right_list))
  n_center = int(np.mean([n_left, n_right]))

  # Block width is estimated as 1.5 times of neck width
  r = int((n_center-n_left)*1.5)

  # Starting points from joint of neck/block to end of block
  try:
    n_start_left = np.min(np.where(tray_thresh[:,n_left]<1))
  except:
    n_start_left = 0
  try:
    n_start_right = np.min(np.where(tray_thresh[:,n_right]<1))
  except:
    n_start_right = 0

  # ending points from joint of neck/block to end of block
  try:
    n_end_left = np.max(np.where(tray_thresh[:,n_left]<1))
  except:
    n_end_left = 0
  try:
    n_end_right = np.max(np.where(tray_thresh[:,n_right]<1))
  except:
    n_end_right = 0

  # start/end is taken as mean of both l/r values
  n_start = int(np.mean([n_start_left, n_start_right]))
  n_end = int(np.mean([n_end_left, n_end_right]))
  
  if show:
    cv2_imshow(tray_roi[n_start:n_end, (n_center-r):(n_center+r)])
    cv2_imshow(tray_thresh[n_start:n_end, (n_center-r):(n_center+r)])
  
  # Final output coeffs n_left, n_right, n_center, n_start_left, n_start_right, n_start, n_end, r
  # The above are for tray_roi, and need to be converted to img coords as top_left (x,y) with dims (w,h)
  x, y, h, w = (ref_x-left_of_x+n_center-r), (ref_y-above_y+n_start), (n_end-n_start), (2*r)

  # Verify conversion
  if show:
    cv2_imshow( frame[y:y+h, x:x+w] )
    cv2_imshow( get_thresh(frame[y:y+h, x:x+w]) )

  if get_xy:
    # Make all non-pellet regions black
    clean_tray_thresh = tray_thresh.copy()
    c, h = cv2.findContours(clean_tray_thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    for contour in c:
      if cv2.contourArea(contour) > area_thresh:
        cv2.drawContours(clean_tray_thresh, [contour], -1, color=(0, 0, 0), thickness=cv2.FILLED)
        #rect = cv2.boundingRect(contour)
        #rect[0]+y, rect[1]+x, rect[2], rect[3]
        #x, y = rect[1]+x+int(rect[3]/2) , rect[0]+y+int(rect[2]/2)
    cv2_imshow(clean_tray_thresh)
    cv2_imshow(clean_tray_thresh[n_start:n_end, (n_center-r):(n_center+r)] )
    return clean_tray_thresh

  return x,y,w,h

"""### Extract Confident Pillar XY"""

def get_conf_pillar_xy(data):
  print('Going with pillar xy instead of pellet xy')
  data = data[data['Pillar likelihood']>0.9]
  assert len(data) > 6000, "insufficient data"
  pillar_x, pillar_y = int(np.median(data['Pillar x'])), int(np.median(data['Pillar y']))
  pillar_xy = (pillar_x,pillar_y)
  return pillar_xy

"""### Get Ref & Pellet XY"""

def get_ref_pellet_xy(data):
  raw_data = data
  ref_x, ref_y = int(np.mean(data['Reference x'])), int(np.mean(data['Reference y']))
  ref_xy = (ref_x,ref_y)
  data = data[data['Pellet x']!=-1]
  data = data[data['Pellet likelihood']>0.9]
  pellet_x, pellet_y = int(np.median(data['Pellet x'])), int(np.median(data['Pellet y']))
  pellet_xy = (pellet_x,pellet_y)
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

"""### Get Mean ROI of given video across multiple frames at different times"""

def get_mean_ROI(video_path, ref_xy=None, verbose=False, tray_params=(-10, 590, 50, 30), check_frames=100, frames_spacing=30):
  temp_videogen = skvideo.io.vreader(video_path)
  left_of_x, right_of_x, above_y, below_y = tray_params
  
  if ref_xy is None:
    ref_xy, pellet_csv_xy = get_ref_pellet_xy(get_dat(video_path))
  else:
    _, pellet_csv_xy = get_ref_pellet_xy(get_dat(video_path))
  
  # Get expected params from data
  usual_width = 42
  usual_height = 52
  data_csv_x = int( pellet_csv_xy[0]-(usual_width/2) )
  data_csv_y = int( pellet_csv_xy[1]-(usual_height/2) )
  if verbose:
    print(data_csv_x, data_csv_y, usual_width, usual_height)

  rx, ry = ref_xy
  X,Y,W,H = [], [], [], []

  for frame in temp_videogen:
    break

  try:
    for _ in tqdm(range(check_frames)):
      try:
        x,y,w,h = get_cur_pellet_roi(frame, rx, ry, left_of_x = left_of_x, right_of_x = right_of_x, above_y = above_y, below_y = below_y, show=verbose)
        X += [x]
        Y += [y]
        W += [w]
        H += [h]
      except Exception as e:
        if verbose:
          print(f'Encountered {e} while processing ROI')

      fr_skip_counter = 0
      for frame in temp_videogen:
        fr_skip_counter += 1
        if fr_skip_counter == frames_spacing:
          break
      
      check_frames -= 1
    x,y,w,h = int(np.mean(X)), int(np.mean(Y)), int(np.mean(W)), int(np.mean(H))
    
    assert abs(data_csv_x - x) < 10, 'X is too inconsistent in inferred ROI'
    assert abs(data_csv_y - y) < 10, 'y is too inconsistent in inferred ROI'
    assert abs(usual_width - w) < 10, 'w is too inconsistent in inferred ROI'
    assert abs(usual_height - h) < 10, 'h is too inconsistent in inferred ROI'
  except Exception as e:
    if verbose:
      print(f'Encountered {e} while generating ROI instead of: ', end=''), print(x,y,w,h)
    print('Using alternate ROI estimation')
    x,y,w,h = data_csv_x, data_csv_y, usual_width, usual_height

  return x,y,w+w%2,h+h%2

"""### Get pellet location from ROI thresh"""

def get_pellet_xy_via_roi(frame, pellet_roi, area_thresh=20):
  x,y,w,h = pellet_roi
  try:
    c, h = cv2.findContours(get_thresh(frame[y:y+h, x:x+w]), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
  except:
    return -1,-1
  for contour in c:
    if cv2.contourArea(contour) < area_thresh:
      rect = cv2.boundingRect(contour)
      rect[0]+y, rect[1]+x, rect[2], rect[3]
      x, y = rect[1]+x+int(rect[3]/2) , rect[0]+y+int(rect[2]/2)
      return x, y
  return -1,-1

"""### Get pellet location using tray thresh and specified ROI"""

def get_pellet_xy(frame, ref_xy, roi_xywh, tray_params=(-10, 590, 50, 30), area_fill_thresh=20, margins_xywh=(5,0,5,0), show=False):
  x,y,w,h = roi_xywh
  ref_x, ref_y = ref_xy
  left_of_x, right_of_x, above_y, below_y = tray_params

  assert (ref_x-left_of_x) <= x, f'ROI x:{x} outside of tray area {(ref_x-left_of_x)}'
  assert (ref_y-above_y) <= y, f'ROI y:{y} outside of tray area {(ref_y-above_y)}'
  
  xp,yp,wp,hp = x-(ref_x-left_of_x)+margins_xywh[0],y-(ref_y-above_y)+margins_xywh[1],w+margins_xywh[2],h+margins_xywh[3]
  
  # Extract specified tray ROI, and take threshold
  tray_roi = frame[ref_y-above_y: ref_y+below_y  , ref_x-left_of_x: ref_x+right_of_x ,[2,1,0]]
  tray_thresh = get_thresh(tray_roi)

  if show:
    cv2_imshow(tray_roi)
    cv2_imshow(frame[y:y+h, x:x+w])
    cv2_imshow(tray_roi[yp:yp+hp, xp:xp+wp])
  
  c, hier = cv2.findContours(tray_thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
  for contour in c:
    if cv2.contourArea(contour) > area_fill_thresh:
      cv2.drawContours(tray_thresh, [contour], -1, color=(0, 0, 0), thickness=cv2.FILLED)
  
  if show:
    cv2_imshow(tray_thresh)
    cv2_imshow(tray_thresh[yp:yp+hp, xp:xp+wp])
  
  c, hier = cv2.findContours(tray_thresh[yp:yp+hp, xp:xp+wp], cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
  XY_size_tuples = [] # in (x,y,s) format
  for contour in c:
    rect = cv2.boundingRect(contour)
    s = rect[2]*rect[3]
    y, x = rect[1]+int(rect[3]/2)+y+margins_xywh[1] , rect[0]+int(rect[2]/2)+x+margins_xywh[0]
    if show:
      m=6
      cv2_imshow(frame[y-m:y+m, x-m:x+m, [2,1,0]])
    XY_size_tuples += [(x,y,s)]
    #return x,y,s
  if len(XY_size_tuples) < 1:
    XY_size_tuples += [(-1, -1, -1)]
  return XY_size_tuples

"""### Lag object"""

class lag_object:
  lag_check = 2
  last_idx = None
  lag_counter = 0
  def __init__(self, set_value=2):
    self.lag_check = set_value
  def __call__(self, cur_idx):
    if (cur_idx-1) == (self.last_idx):
      self.lag_counter += 1
    else:
      self.lag_counter = 0
    self.last_idx = cur_idx
    if self.lag_counter >= self.lag_check:
      return True
    else:
      return False
  
lag2 = lag_object(2)
lag4 = lag_object(4)

lag4(0), lag4(1), lag4(2), lag4(3), lag4(4), lag4(5)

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
    cv2.imwrite(os.path.join(directory,filename+'.png'), img )
  except:
    print (f'Couldn\'t save image {filename}')
    return False
  return True

"""### Get Pellet Locs and Numbering from frames CVProc"""

class pellet_numbering_framework:
  ref_x, ref_y = 0,0
  roi_x, roi_y, roi_w, roi_h = 0,0,0,0

  # Anchor points of template specifies template area within reference area patch
  # Matching a template from this anchor provides lateral displacement information
  anchor_x, anchor_y, anchor_w, anchor_h = 150, 10, 300, 50
  #anchor_x, anchor_y, anchor_w, anchor_h = rx+150, ry+10, 300, 50
  patch_w, patch_h = 600, 80

  

  cur_fr = 0
  cur_pellet_idx = 0  # This indicates which pellet is currently in front of the mouse
  same_counter_thresh = 70# This can be any reasonable number of frames
  x_delta_thresh = 15 # This is an empirically set value, as one complete shift is 40 pixels
  x_delta_accu_thresh = 30 # This is an empirically set value, as one complete shift is 40 pixels
  pellet_change_thresh = 250 # minimum frames before which another change in idx is considered
  
  x_delta_accumulated, x_delta = 0, 0

  update_template, update_pellet_number = False, False
  reference_patch, template = None, None
  x_dis, x_prv = 0,0

  verbose, loop_break = False, False

  same_counter, same_zero_counter, same_nonzero_counter = 0, 0, 0

  ret_cur_pidx = 0

  def __init__(self, ref_xy, anchor_xywh = None, patch_wh = None, verbose=False):
    self.ref_x, self.ref_y = ref_xy
    self.verbose = verbose
    if anchor_xywh is not None:
      self.anchor_x, self.anchor_y, self.anchor_w, self.anchor_h = anchor_xywh
    if patch_wh is not None:
      self.patch_w, self.patch_h = patch_wh
    # Verify that anchor values extract template within reference patch area
    assert self.patch_w > (self.anchor_x+self.anchor_w)
    assert self.patch_h > (self.anchor_y+self.anchor_h)
  
  def __call__(self, frame):
    return self.update(frame)
  
  def update(self, frame):
    if self.cur_fr == 0:
      self.reference_patch = frame[self.ref_y: self.ref_y+self.patch_h  , self.ref_x: self.ref_x+self.patch_w ,[2,1,0]]
      self.template = self.reference_patch[self.anchor_y: self.anchor_y+self.anchor_h  , self.anchor_x:self.anchor_x+self.anchor_w , :]
      same_counter = 0
      self.x_dis, _ = find_match(self.reference_patch, self.template, offset_x=self.anchor_x, offset_y=self.anchor_y, show=False)
      self.x_prv = self.x_dis
      self.change_counter = 300 # start at ready to change level
      self.x_delta_accumulated = 0

    # get displacement, with updated template if the flag is set
    # template before reference, because we still want displacement since last reference_patch
    if self.update_template:
      if self.verbose:
        print('updating template')
      self.template = self.reference_patch[self.anchor_y: self.anchor_y+self.anchor_h  , self.anchor_x:self.anchor_x+self.anchor_w , :]
      self.x_prv = 0
      self.update_template = False
    self.reference_patch = frame[self.ref_y: self.ref_y+80  , self.ref_x: self.ref_x+600 ,[2,1,0]]
    self.x_dis, _ = find_match(self.reference_patch, self.template, offset_x=self.anchor_x, offset_y=self.anchor_y, show=False)
    
    # check if displacement value consists of noise (threshold > x_delta_thresh)
    if abs(self.x_dis - self.x_prv) > self.x_delta_thresh:
      if self.verbose:
        print(f'Value {abs(self.x_dis - self.x_prv)} was noisy, with dis {self.x_dis}, prv {self.x_prv}')
      self.x_prv = 0
      self.x_dis = 0
      # This has the downside of resetting x_dis to zero
      self.update_template = True
    
    
    # Calculate delta, accumulated delta and update prv
    self.x_delta = abs(self.x_dis - self.x_prv)
    self.x_delta_accumulated += self.x_delta
    self.x_prv = self.x_dis

    # update same_counter, or reset if displacement is changing
    if self.x_delta == 0:
      self.same_counter += 1
    else:
      self.same_counter = 0

    
    # If same_counter threshold is reached, set update flag
    if self.same_counter > self.same_counter_thresh:
      self.update_pellet_number = True
    else:
      self.update_pellet_number = False
      

    # Update pellet number if all conditions are met
    if self.update_pellet_number:
      # check conditions
      if self.change_counter >= self.pellet_change_thresh:
        if self.x_delta_accumulated >= self.x_delta_accu_thresh:
          if self.cur_pellet_idx > 20:
            if not self.loop_break:
              self.loop_break = True
              if self.verbose:
                print('Should ideally break the loop at this point')
          # update idx and reset both counters
          self.cur_pellet_idx += 1
          self.x_delta_accumulated = 0
          self.change_counter = 0
          
          # clear flag
          self.update_pellet_number = False
          
          # set template to update, resetting x_dis in the process
          self.update_template = True    
    # update frame number and change counter
    self.cur_fr += 1
    self.change_counter += 1

    # counter for zero/nonzero state of same_counter
    if self.same_counter < 10:
      self.same_zero_counter += 1
      self.same_nonzero_counter = 0
      
    else:
      self.same_zero_counter = 0
      self.same_nonzero_counter += 1
      
    # sort of schmitt/hysteresis mechanism for identifying change period 
    if self.same_zero_counter > 40:
      self.ret_cur_pidx = -1
    elif self.same_nonzero_counter > 200:
      self.ret_cur_pidx = self.cur_pellet_idx

    return self.ret_cur_pidx, self.x_dis, self.x_delta_accumulated, self.same_counter, self.change_counter, self.loop_break

"""### make CV Proc DF"""

def get_cvprDF(mp4_file, break_at=999999, verbose=False, show=False):
  data = get_dat(mp4_file)
  rx, ry = int(data['Reference x'].mean()), int(data['Reference y'].mean())
  xywh = get_mean_ROI(mp4_file)
  videogen = skvideo.io.vreader(mp4_file)
  FC_handler = pellet_numbering_framework((rx, ry), verbose=verbose)
  x_dis_hist, pellet_idx_hist, pellet_x_hist, pellet_y_hist, XDH_hist, same_counter_hist, change_counter_hist, roiCnt_list_hist = [], [], [], [], [], [], [], []
  
  for frame in tqdm(videogen, total=len(data)):
    cur_pellet_idx, x_dis, x_delta_accumulated, same_counter, change_counter, loop_break = FC_handler(frame)
    if loop_break:
      break
    
    roiCnts = get_pellet_xy(frame, (rx,ry), xywh, show=show)
    pellet_xy = roiCnts[0][:2]

    x_dis_hist += [x_dis]
    pellet_idx_hist += [cur_pellet_idx]
    XDH_hist += [x_delta_accumulated]
    same_counter_hist += [same_counter]
    change_counter_hist += [change_counter]
    pellet_x_hist += [pellet_xy[0]]
    pellet_y_hist += [pellet_xy[1]]
    roiCnt_list_hist += [roiCnts]
    if FC_handler.cur_fr > break_at:
      break
  fullDF = pd.DataFrame({
      'x_dis'	:	x_dis_hist,
      'pellet_idx'	:	pellet_idx_hist,
      'pellet_x'	:	pellet_x_hist,
      'pellet_y'	:	pellet_y_hist,
      'accumulated_delta'	:	XDH_hist,
      'same_counter'	:	same_counter_hist,
      'change_counter'	:	change_counter_hist,
      'roiCnt_list'	:	roiCnt_list_hist},
      columns = ['x_dis', 'pellet_idx', 'pellet_x', 'pellet_y', 'accumulated_delta', 'same_counter', 'change_counter', 'roiCnt_list'])
  return fullDF

"""### Create cvpcsv files"""

def create_cvpcsvs(directory, overwrite = False):
  mp4_paths = fetch_paths(directory, '.mp4')
  tid=0
  for mp4_file in mp4_paths:
    tid += 1
    print(f'Processing file {tid} of {len(mp4_paths)}')
    try:
      cvpcsv_file = mp4_file.replace('.mp4', '.cvpcsv')
      if ((overwrite) | (not os.path.exists(cvpcsv_file))):
        print(f'File path: {mp4_file}')
        cvprDF = get_cvprDF(mp4_file)
        cvprDF.to_csv(cvpcsv_file, sep='\t', index=False)
    except Exception as e:
      with open('cvpLog.txt', 'a') as logfile:
        logfile.write(f'Error {e} occurred while processing file {mp4_file}\n')
        print(f'Error {e} occurred while processing file {mp4_file}\n')

"""# Run"""

create_cvpcsvs('./', False)
