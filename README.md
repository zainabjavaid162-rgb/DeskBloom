# DeskBloom

A single-person desktop webcam assistant built with Python, Tkinter, OpenCV and MediaPipe Pose and Face Mesh.

## Windows quick start

1. Extract the entire ZIP into a writable folder. Install 64-bit Python 3.12 or 3.11 from python.org with the Python launcher and Tcl/Tk.
2. Double-click Start_DeskBloom.bat. The first launch downloads dependencies from PyPI into a local virtual environment. Keep the console open.
3. Select Try demo for simulated readings or Start camera for live monitoring. Allow desktop camera access. If opening fails, close video meeting apps and try camera 1.
4. Sit comfortably upright facing a fixed camera. Keep eyes open and both shoulders visible. Click Set seated position. Repeat if the camera moves.
5. Choose a reminder interval and break length. Minimize the app to continue working. Stop camera releases the device. Quitting clears totals.

## How it works

The app compares nose height, sideways displacement, shoulder slope and apparent shoulder width with the seated baseline. A sustained deviation for 15 seconds triggers a prompt. Eye opening below a fraction of baseline for 1.6 seconds or a wide mouth for 2.5 seconds can also prompt a rest. Talking, glasses, dim lighting and camera angles can cause errors. These rules cannot measure fatigue or diagnose health conditions.

The timer counts estimated seated time. Hip and knee positions help when visible. Otherwise shoulder height relative to calibration is a rough proxy. Standing at a similar height can fool it. Standing or moving out of frame continuously for the chosen break length resets the current stretch. Losing sight of the user can also count as a break. A manual break is a countdown and assumes you step away. Ending it early preserves the stretch. Snooze delays prompts by five minutes. The demo uses accelerated timings and separate totals.

Camera processing continues locally during a manual break with the preview hidden. No recordings, face identities or session data are saved or transmitted. Use Stop camera to turn the camera off.

## Development

With Python 3.12, Tk and a desktop display, activate a virtual environment and run

    python -m pip install -r requirements.txt
    python -m unittest
    python app.py

Tests include a local Matplotlib sample photo. The app uses the models bundled with MediaPipe. For a manual check, calibrate, move out of view for a minute with the break length set to one minute, then return and check that the current timer restarted while the session total remained.
