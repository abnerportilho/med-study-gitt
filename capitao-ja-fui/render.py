import subprocess
from multiprocessing import Pool
from ep01 import render, TOTAL, FPS
def fr(i): return render(i / FPS).tobytes()
if __name__ == "__main__":
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(FPS),"-i","-","-i","audio.wav",
        "-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart","capitao_ja_fui_ep01.mp4"], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(fr, range(n), chunksize=8)):
            p.stdin.write(b)
            if k % 960 == 0: print(k, n, flush=True)
    p.stdin.close(); p.wait()
