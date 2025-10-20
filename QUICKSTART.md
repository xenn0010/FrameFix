# FrameFix - Quick Start Guide

Get FrameFix up and running in 30 minutes!

## Prerequisites

### For Model Training
- Google Colab account (free tier works)
- 2-3 hours for training (can be less for testing)

### For Android Development
- Android Studio Arctic Fox or later
- Android SDK 24+ (Android 7.0+)
- Samsung Galaxy S25 or similar device (for testing)
- USB debugging enabled

## Step-by-Step Setup

### Phase 1: Train the Model (Google Colab)

1. **Open the Training Notebook**
   ```bash
   # Navigate to model directory
   cd model/
   ```

2. **Upload to Google Colab**
   - Go to https://colab.research.google.com
   - File → Upload notebook
   - Select `colab_training.ipynb`

3. **Configure Runtime**
   - Runtime → Change runtime type
   - Select: T4 GPU
   - Click Save

4. **Run Training**
   - Run all cells (Runtime → Run all)
   - Training will take ~2-3 hours
   - Download the exported models:
     - `best_nafnet_mobile.pth`
     - `nafnet_mobile_scripted.pt`

### Phase 2: Export Model to ExecuTorch

1. **Install Dependencies**
   ```bash
   cd model/
   pip install -r requirements.txt
   ```

2. **Export Model**
   ```bash
   python model_export.py \
     --checkpoint nafnet_mobile_scripted.pt \
     --output deblur_model.pt \
     --input-size 1 3 512 512
   ```

3. **Copy to Android Assets**
   ```bash
   cp deblur_model.pt ../android/app/src/main/assets/
   ```

### Phase 3: Build Android App

1. **Open Project in Android Studio**
   - File → Open
   - Select the `android/` directory
   - Wait for Gradle sync to complete

2. **Connect Device**
   - Enable USB debugging on your device
   - Connect via USB
   - Verify: `adb devices` shows your device

3. **Build and Run**
   - Click the green "Run" button
   - Or use terminal:
   ```bash
   cd android/
   ./gradlew assembleDebug
   adb install -r app/build/outputs/apk/debug/app-debug.apk
   ```

### Phase 4: Test the App

1. **Grant Permissions**
   - Allow camera permission when prompted

2. **Take a Photo**
   - Point camera at subject
   - Tap capture button
   - Wait 2-3 seconds for processing

3. **View Results**
   - See before/after comparison
   - Save to gallery if satisfied
   - Retake if needed

## Quick Testing (Without Training)

For quick testing without training a model:

1. **Use Pre-trained Checkpoint** (if available)
   ```bash
   # Download pre-trained model
   wget <model-url> -O model/pretrained.pt
   
   # Export and copy
   python model/model_export.py --checkpoint model/pretrained.pt --output android/app/src/main/assets/deblur_model.pt
   ```

2. **Or Use Dummy Model**
   - The app will show error but you can test UI
   - Replace with real model later

## Troubleshooting

### Model Export Issues

**Problem**: ExecuTorch export fails
```bash
# Try TorchScript fallback
python model/model_export.py --checkpoint model.pth --output model.pt
```

**Problem**: Model file too large
```bash
# Apply quantization
python model/model_export.py --checkpoint model.pth --output model.pt --quantize
```

### Android Build Issues

**Problem**: Gradle sync fails
```bash
# Clean and rebuild
cd android/
./gradlew clean
./gradlew build
```

**Problem**: Missing dependencies
- Check `android/app/build.gradle`
- Update PyTorch Android version if needed

### Runtime Issues

**Problem**: Model loading fails
- Verify model file exists in `assets/`
- Check file name matches `DeblurProcessor.kt`
- Review logcat: `adb logcat | grep FrameFix`

**Problem**: Out of memory
- Reduce input image size in `DeblurProcessor.kt`
- Change `INPUT_SIZE` from 512 to 256

**Problem**: Slow inference
- Verify device has NPU/GPU acceleration
- Check if quantization is applied
- Monitor with: `adb shell dumpsys gfxinfo com.framefix`

## Performance Optimization

### For Better Inference Speed
1. Use INT8 quantization
2. Reduce model input size (512 → 384)
3. Use smaller NAFNet variant
4. Enable NNAPI/GPU delegation

### For Better Quality
1. Train longer (100+ epochs)
2. Use larger NAFNet variant
3. Fine-tune on domain-specific data
4. Increase input resolution

## Development Workflow

### Iterative Development
```bash
# 1. Modify model architecture
vim model/colab_training.ipynb

# 2. Train and export
python model/model_export.py --checkpoint checkpoint.pth --output model.pt

# 3. Copy to Android
cp model.pt android/app/src/main/assets/deblur_model.pt

# 4. Rebuild app
cd android && ./gradlew assembleDebug

# 5. Install and test
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [HACKATHON.md](HACKATHON.md) for project overview
- Review code in `android/app/src/main/java/com/framefix/`
- Experiment with model architectures in `model/`

## Getting Help

- Check logs: `adb logcat | grep FrameFix`
- Review ExecuTorch docs: https://pytorch.org/executorch/
- Android CameraX guide: https://developer.android.com/training/camerax

## Estimated Time

- Model Training: 2-3 hours
- Model Export: 5-10 minutes
- Android Setup: 10-15 minutes
- Testing: 5-10 minutes

**Total**: ~3 hours (mostly unattended training)

## Success Checklist

- [ ] Training notebook runs without errors
- [ ] Model exported to .pt format
- [ ] Android app builds successfully
- [ ] App runs on device
- [ ] Camera captures image
- [ ] Processing completes in 2-5 seconds
- [ ] Before/after results visible
- [ ] Image saves to gallery

You're all set! Happy hacking! 🚀

