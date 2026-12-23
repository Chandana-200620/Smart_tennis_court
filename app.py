"""Streamlit front end: streamlit run app.py"""
import subprocess, tempfile
from pathlib import Path
import imageio_ffmpeg
import streamlit as st
from main import run, video_pairs
import simulator

st.set_page_config(page_title="Smart Tennis Court", page_icon="🎾")
st.title("🎾 Smart Tennis Court")
st.caption("AI ball detection and automated line calls")

def process(folder, files):
    if files:
        paths = []
        for name, f in zip(("top.mp4", "side.mp4", "calib.json"), files):
            paths.append(str(folder / name))
            (folder / name).write_bytes(f.getvalue())
        ref = run(video_pairs(paths[0], paths[1]), paths[2], out=str(folder))
    else:
        ref = run(simulator.frames(), out=str(folder))
    web = folder / "web.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
                    "-i", str(folder / "annotated.mp4"), "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(web)], check=True)
    return dict(score=ref.score.text(), events=ref.events, video=web.read_bytes(),
                csv=(folder / "decisions.csv").read_bytes())

mode = st.radio("Input", ["Demo match", "Upload videos"], horizontal=True)
files = None
if mode == "Upload videos":
    st.info("Upload synchronised 60 fps videos from fixed cameras, plus their calibration file.")
    files = [st.file_uploader("Overhead video", type=["mp4", "mov", "avi"]),
             st.file_uploader("Side video", type=["mp4", "mov", "avi"]),
             st.file_uploader("calibration.json", type=["json"])]

if st.button("Run analysis", type="primary", disabled=bool(files) and not all(files)):
