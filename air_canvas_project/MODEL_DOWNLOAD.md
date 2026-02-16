# 📥 MediaPipe Model Download Guide

## The Issue

MediaPipe 0.10.30+ requires a model file that it tries to download from Google servers. If this fails due to network/firewall issues, you'll see:

```
Error: Unable to open file at https://storage.googleapis.com/...
```

## ✅ Automatic Solution

The updated `air_canvas.py` now **automatically downloads** the model file the first time you run it!

Just run:
```bash
python src/air_canvas.py
```

The script will:
1. Check if model exists locally
2. Download it if needed (one-time, ~3MB)
3. Use the local copy forever after

## 📥 Manual Download (If Automatic Fails)

If the automatic download fails due to firewall/proxy:

### Step 1: Download the Model

**Option A - Browser:**
1. Open this URL in your browser:
   ```
   https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
   ```
2. Save the file

**Option B - Command Line:**

Windows (PowerShell):
```powershell
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task" -OutFile "hand_landmarker.task"
```

Mac/Linux:
```bash
wget https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

or

```bash
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

### Step 2: Place the Model File

Put the downloaded `hand_landmarker.task` file in the **same directory** as `air_canvas.py`:

```
air_canvas_project/
├── src/
│   ├── air_canvas.py
│   └── hand_landmarker.task  ← PUT IT HERE
```

Or in the project root:
```
air_canvas_project/
├── hand_landmarker.task  ← OR HERE
├── src/
│   └── air_canvas.py
```

### Step 3: Run Air Canvas

```bash
python src/air_canvas.py
```

It will find and use your local model file!

## 🔍 Troubleshooting

### "Permission denied" when downloading

Run as administrator (Windows) or with sudo (Mac/Linux):

Windows:
```powershell
# Run PowerShell as Administrator, then:
cd path\to\air_canvas_project
python src\air_canvas.py
```

Mac/Linux:
```bash
sudo python src/air_canvas.py
```

### Behind a corporate firewall

If you're behind a firewall/proxy:

1. Use a different network (home/phone hotspot)
2. Or download on another computer and transfer the file
3. Or ask IT to whitelist: `storage.googleapis.com`

### "Connection timeout"

Your network is blocking the download. Use manual download method above.

### Still can't download?

**Alternative:** You can get the model file from a colleague or:
1. Download from GitHub releases (if available)
2. Use a VPN
3. Download on your phone and transfer via USB

## ✅ Verification

Once the model is in place, you should see:

```bash
$ python src/air_canvas.py

MediaPipe version: 0.10.32
✓ Using MediaPipe Tasks API (new)
Initializing Air Canvas...
✓ Model found: hand_landmarker.task    ← SUCCESS!
✓ MediaPipe Tasks API initialized
✓ Camera: 1280x720
✓ Air Canvas ready!
```

## 💡 Why This Happens

MediaPipe's new API (v0.10.30+) needs a machine learning model file to detect hands. Instead of bundling it with the package (which would make it larger), they download it on-demand. The updated code downloads it once and saves it locally.

## 🎯 Quick Reference

| Symptom | Solution |
|---------|----------|
| "Unable to open file at https://..." | Run the script - it downloads automatically |
| Auto-download fails | Manual download (see above) |
| "Model not found" | Place `hand_landmarker.task` in project folder |
| Still not working | Check firewall/proxy settings |

---

**Need help?** Check `TROUBLESHOOTING.md` or run `python test_system.py`
