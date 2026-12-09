import cv2, subprocess
from pathlib import Path
import imageio_ffmpeg

def extract_audio(video_path, output_path):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[ffmpeg,"-y","-i",str(video_path),"-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",str(output_path)]
    proc=subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        msg=proc.stderr[-1200:] if proc.stderr else "FFmpeg não conseguiu extrair áudio."
        raise RuntimeError(msg)
    return str(output_path)

def read_video(video_path, sample_seconds=2, max_frames=180):
    cap=cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError("Não foi possível abrir o vídeo. Experimente MP4 com H.264.")
    fps=float(cap.get(cv2.CAP_PROP_FPS) or 0)
    count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    duration=count/fps if fps>0 else 0.0
    if fps<=0: fps=25.0
    step=max(1,int(fps*sample_seconds))
    frames=[]
    idx=0
    while len(frames)<max_frames:
        ok, frame=cap.read()
        if not ok: break
        if idx % step == 0:
            frames.append({"time":idx/fps,"frame":frame})
        idx+=1
    cap.release()
    if not frames: raise RuntimeError("O vídeo não forneceu quadros legíveis.")
    return {"frames":frames,"duration_seconds":duration,"fps":fps,"width":width,"height":height,"frame_count":count}
