# Smart Tennis Court: AI ball detection and automated decisions

## Run
    pip install -r requirements.txt
    python main.py            # simulated match
    python main.py --show     # with live window (q quits)
    python test_project.py    # checks the expected results
    python make_sample_videos.py && python main.py --top sample_top.mp4 --side sample_side.mp4 --calib calibration.example.json

Results: `output/annotated.mp4` and `output/decisions.csv`.

## How it works
1. Two cameras: overhead gives court position, side gives height.
2. Colour filtering proposes blobs; a small neural network picks the ball.
3. Hits are direction reversals, bounces are height minima (refined between frames).
4. The referee calls in/out, fault, net and double bounce, then updates the score.

## Your own videos
    python main.py --top top.mp4 --side side.mp4 --calib calibration.json
Both videos must be synchronised, fixed and 60 fps. Copy calibration.example.json and
enter the pixel positions of the four singles corners (top) and four known points (side:
along-court metres, height). Adjust HSV_LO/HSV_HI in config.py for your lighting.

## Limits
Tested on simulated footage only. The network is trained on synthetic shapes, so real
footage (blur, players, clutter) will likely need a trained model such as TrackNet or YOLO.
One side camera cannot correct for depth, and overhead height parallax is not corrected.
Not handled: let, volleys into the body, doubles, server rotation, deuce/ad service order, tiebreak.

## Web app
    streamlit run app.py

For live.py windows on your own computer, replace opencv-python-headless with opencv-python.

## Camera and video intake
    python live.py 0                  # webcam ball tracking; click the ball to set its colour
    python live.py match.mp4          # tracking on one video
    python live.py 0 1 --recalibrate  # top + side cameras with line calls
    python live.py top.mp4 side.mp4   # line calls on two synchronised videos
Calibration is saved to calibration.json; redo it if a camera moves or you change sources.
Needs `opencv-python<5` (not the headless build) for windows. Live two-camera frames are not
hardware-synchronised, so treat live calls as experimental.
