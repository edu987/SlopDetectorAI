from pathlib import Path
import warnings, wave
import numpy as np

def transcribe(video_path, whisper_size="base", device_mode="Auto (GPU se compatível, senão CPU)"):
    acoustic_fingerprint=[]
    try:
        import imageio_ffmpeg, subprocess, tempfile
        ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
        with tempfile.TemporaryDirectory(prefix="slop_audio_") as td:
            audio=Path(td)/"audio.wav"
            cmd=[ffmpeg,"-y","-i",str(video_path),"-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",str(audio)]
            proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            if proc.returncode != 0:
                return "", {"available":False,"reason":"Vídeo sem faixa de áudio legível ou falha FFmpeg."}
            acoustic_fingerprint=[]
            try:
                with wave.open(str(audio), "rb") as wf:
                    raw=wf.readframes(wf.getnframes())
                    rate=wf.getframerate()
                samples=np.frombuffer(raw,dtype=np.int16).astype(np.float32)
                if len(samples)>0:
                    # Coarse normalized spectral profile. This compares recording texture,
                    # not speaker identity and not voice cloning.
                    segment=samples[:min(len(samples),rate*30)]
                    spectrum=np.abs(np.fft.rfft(segment*np.hanning(len(segment))))
                    chunks=np.array_split(spectrum,12)
                    profile=np.array([float(np.mean(x)) if len(x) else 0.0 for x in chunks])
                    norm=float(np.linalg.norm(profile))
                    if norm>0: acoustic_fingerprint=(profile/norm).round(6).tolist()
            except Exception:
                acoustic_fingerprint=[]
            from faster_whisper import WhisperModel
            # Force a compatible PyAV path: Faster-Whisper versions use av.open(metadata_errors=...).
            # requirements pins PyAV to a compatible release to prevent the reported TypeError.
            use_cuda=False
            if device_mode.startswith("Auto"):
                try:
                    import ctranslate2
                    use_cuda=ctranslate2.get_cuda_device_count()>0
                except Exception:
                    use_cuda=False
            device="cuda" if use_cuda else "cpu"
            compute="float16" if use_cuda else "int8"
            try:
                model=WhisperModel(whisper_size, device=device, compute_type=compute)
            except Exception:
                if not (use_cuda and device_mode.startswith("Auto")):
                    raise
                # GPU was detected but CUDA runtime/model initialization failed: fall back to CPU.
                device="cpu"
                compute="int8"
                model=WhisperModel(whisper_size, device=device, compute_type=compute)
            segments, info=model.transcribe(str(audio), beam_size=3, vad_filter=True)
            segs=[]
            for seg in segments:
                segs.append({"start":round(float(seg.start),2),"end":round(float(seg.end),2),"text":seg.text.strip()})
            text=" ".join(x["text"] for x in segs).strip()
            return text, {"available":True,"language":getattr(info,"language","unknown"),
                           "language_probability":round(float(getattr(info,"language_probability",0)),3),
                           "device":device,"segments":segs,"acoustic_fingerprint":acoustic_fingerprint,"reason":"Transcrição local concluída."}
    except Exception as exc:
        return "", {"available":False,"reason":f"Whisper indisponível: {type(exc).__name__}: {exc}","acoustic_fingerprint":acoustic_fingerprint}
