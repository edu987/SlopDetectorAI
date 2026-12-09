
import cv2, numpy as np

def _phash(frame):
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    resized=cv2.resize(gray,(32,32),interpolation=cv2.INTER_AREA).astype(np.float32)
    dct=cv2.dct(resized)
    low=dct[:8,:8].flatten()
    # Exclude DC component from threshold to reduce brightness sensitivity.
    median=float(np.median(low[1:]))
    bits=(low>median).astype(np.uint8)
    value=0
    for bit in bits:
        value=(value<<1)|int(bit)
    return value

def hash_distance(a,b):
    return int((int(a)^int(b)).bit_count())

def analyze_visual(frames):
    hashes=[]
    for item in frames:
        hashes.append(_phash(item["frame"]))
    distances=[hash_distance(hashes[i-1],hashes[i]) for i in range(1,len(hashes))]
    near=sum(1 for d in distances if d<=5)
    near_ratio=near/max(1,len(distances))
    unique=len(set(hashes))/max(1,len(hashes))
    mean_change=float(np.mean(distances))/64 if distances else 0.0
    repetition=round(100*near_ratio,1)
    low_diversity=round(max(0,min(100,(1-unique)*65+(1-min(1,mean_change*4))*35)),1)
    return {"sampled_frames":len(frames),"unique_frame_ratio":round(unique,3),
            "adjacent_near_duplicate_ratio":round(near_ratio,3),
            "visual_repetition":repetition,"low_diversity":low_diversity,
            "mean_adjacent_phash_distance":round(mean_change,4),
            "frame_hashes":[f"{h:016x}" for h in hashes],
            "timestamps":[round(x["time"],2) for x in frames]}
