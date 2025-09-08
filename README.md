# Developer Posture & Fatigue Monitor

## Status - In progress
This app uses your webcam to detect poor posture and signs of fatigue while you work at your computer. It is designed for developers and office workers.

## Features
- Detects head tilt ("Straighten your head!")
- Detects closed eyes ("You look tired! Take a break.")
- Alerts with a popup message and a beep sound
- Real-time webcam monitoring

## How to Run

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Start the app:
   ```
   python posture_monitor.py
   ```

## Packaging as .exe (Windows)

1. Install PyInstaller:
   ```
   pip install pyinstaller
   ```

2. Build the executable:
   ```
   pyinstaller --onefile --windowed posture_monitor.py
   ```
   The .exe file will be in the `dist` folder.

## Requirements
- Python 3.8+
- Windows OS (for sound alerts)
- Webcam

## Dependencies
See `requirements.txt`.

## Screenshots

Below are example screenshots of the app detecting different posture and fatigue events:

### Leaning to the side
![Leaning to the side](docs/img/leaning_side.png)

### Yawning detected
![Yawning detected](docs/img/yawning.png)

## Notes
- For more advanced posture detection (shoulders, back), extend the code using Mediapipe Pose landmarks.
- For a better UI, you can add Tkinter or PyQt.

---

Made for developer health and productivity!

## Contributing

Pull requests are welcome! For major changes, please open an issue first.

## License

MIT License

## Note

This application is intended for experimental and educational purposes. 