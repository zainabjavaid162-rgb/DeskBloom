# DeskBloom

A single-person desktop webcam assistant built with Python, Tkinter, OpenCV and MediaPipe Pose Landmarker and Face Landmarker (Tasks API).

## Windows download

**[Download DeskBloom.exe for Windows x64](https://github.com/zainabjavaid162-rgb/DeskBloom/releases/latest/download/DeskBloom.exe)**

Python and both camera models are bundled. No installer or command prompt is needed. The first launch may take a moment while Windows extracts the app to a temporary folder.

1. Double-click **DeskBloom.exe**. Choose **Try demo** to explore the dashboard without a camera.
2. For live tracking, choose **Start camera**. Allow desktop camera access in Windows if prompted.
3. Sit upright with your eyes open and both shoulders in view. Click **Set seated position**.
4. Pick a reminder interval and break duration, then minimize the app while you work. Click **Stop camera** to release the webcam.

This is an unsigned build. Windows may show a reputation warning. Download only from the [official release page](https://github.com/zainabjavaid162-rgb/DeskBloom/releases/latest), which includes a SHA-256 checksum. The green Code button downloads the Python source.

## Running from source on Windows

1. Extract the entire ZIP into a writable folder. Install 64-bit Python 3.13 from python.org with the Python launcher and Tcl/Tk.
2. Double-click Start_DeskBloom.bat. The first launch downloads dependencies from PyPI into a separate local .venv313 environment. Keep the console open.
3. Select Try demo for simulated readings or Start camera for live monitoring. The first camera run downloads two versioned Google MediaPipe model files into models/; later runs use verified cached files. Allow desktop camera access. If opening fails, close video meeting apps and try camera 1.
4. Sit comfortably upright facing a fixed camera. Keep eyes open and both shoulders visible. Click Set seated position. Repeat if the camera moves.
5. Choose a reminder interval and break length. Minimize the app to continue working. Stop camera releases the device. Quitting clears totals.

## How it works

The app compares nose height, sideways displacement, shoulder slope and apparent shoulder width with the seated baseline. A sustained deviation for 15 seconds triggers a prompt. Eye opening below a fraction of baseline for 1.6 seconds or a wide mouth for 2.5 seconds can also prompt a rest. Talking, glasses, dim lighting and camera angles can cause errors. These rules cannot measure fatigue or diagnose health conditions.

The timer counts estimated seated time. Hip and knee positions help when visible. Otherwise shoulder height relative to calibration is a rough proxy. Standing at a similar height can fool it. Standing or moving out of frame continuously for the chosen break length resets the current stretch. Losing sight of the user can also count as a break. A manual break is a countdown and assumes you step away. Ending it early preserves the stretch. Snooze delays prompts by five minutes. The demo uses accelerated timings and separate totals.

Camera processing continues locally during a manual break with the preview hidden. No recordings, face identities or session data are saved or transmitted. Use Stop camera to turn the camera off.

## Development

With Python 3.13, Tk and a desktop display, open Command Prompt in the extracted folder (not the Python prompt), then run

    py -3.13 -m venv .venv313
    .venv313\Scripts\python.exe -m pip install -r requirements.txt
    .venv313\Scripts\python.exe -m unittest
    .venv313\Scripts\python.exe app.py

Tests include a local Matplotlib sample photo. Tests exercise the MediaPipe Tasks image and video APIs; they use a local sample image, not your webcam. Run python vision.py to download and verify official model assets ahead of time. Camera images are processed locally and are never uploaded. For a manual check, calibrate, move out of view for a minute with the break length set to one minute, then return and check that the current timer restarted while the session total remained.

For first-run troubleshooting, use the launcher again or delete only the local .venv313 directory and rerun it. Do not delete project files. The Windows 3.13 workflow checks dependencies and image/video inference; it cannot test a physical webcam.


## Building the executable

In a clean Windows x64 Python 3.13 environment with the source dependencies installed, run the following in PowerShell.

```powershell
python -m pip install pyinstaller==6.16.0
python build_windows.py
Start-Process .\dist\DeskBloom.exe -ArgumentList '--self-test' -Wait
Get-Content self-test.log
```

The build verifies the two model downloads before packaging. The self-test opens the GUI and uses a sample image and simulated camera input. A real webcam is only needed for live use.
