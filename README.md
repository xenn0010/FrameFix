# FrameFix - AI-Powered Real-Time Image Deblurring

FrameFix is an Android camera application that uses ExecuTorch and a fine-tuned PyTorch deblurring model to automatically enhance blurry photos immediately after capture on edge devices.

## Features

- **Real-time Deblurring**: Automatically enhances photos affected by motion blur, camera shake, or defocus blur
- **On-Device Processing**: Uses ExecuTorch for efficient edge inference on Snapdragon 8 Elite
- **Instant Results**: Processed images ready when you view them (2-3 second processing)
- **State-of-the-Art Model**: Fine-tuned NAFNet/Restormer architecture optimized for mobile

## Project Structure

```
FrameFix/
├── android/                    # Android native app
│   ├── app/
│   │   ├── src/main/
│   │   │   ├── java/com/framefix/
│   │   │   ├── res/
│   │   │   └── assets/         # .pte model file
│   │   └── build.gradle
│   ├── build.gradle
│   ├── settings.gradle
│   └── gradle/
├── model/                      # PyTorch model training & conversion
│   ├── colab_training.ipynb    # Google Colab notebook
│   ├── model_export.py         # Export to ExecuTorch
│   └── requirements.txt
├── assets/                     # Dataset samples for testing
└── README.md
```

## Setup Instructions

### 1. Model Training (Google Colab)

1. Open `model/colab_training.ipynb` in Google Colab
2. Select T4 GPU runtime: Runtime → Change runtime type → T4 GPU
3. Run all cells to:
   - Download pre-trained NAFNet weights
   - Fine-tune on GoPro deblurring dataset
   - Export PyTorch checkpoint
4. Download the trained model checkpoint

### 2. Model Conversion

```bash
cd model
pip install -r requirements.txt
python model_export.py --checkpoint path/to/checkpoint.pth --output ../android/app/src/main/assets/deblur_model.pte
```

### 3. Android App Build

#### Prerequisites
- Android Studio Arctic Fox or later
- Android SDK 24+ (Android 7.0+)
- Samsung Galaxy S25 or similar device with Snapdragon 8 Elite

#### Build Steps

```bash
cd android
./gradlew assembleDebug
```

Or open the `android` folder in Android Studio and build from IDE.

### 4. Installation

```bash
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
```

## Architecture

### Model Pipeline
1. **Input**: Raw captured image (JPEG/PNG)
2. **Preprocessing**: Resize to 512x512, normalize to [-1, 1]
3. **Inference**: ExecuTorch model (INT8 quantized)
4. **Postprocessing**: Denormalize, convert back to Bitmap
5. **Output**: Enhanced image saved to gallery

### Android Components

- **MainActivity**: Entry point, handles permissions
- **CameraActivity**: CameraX integration for capture
- **DeblurProcessor**: ExecuTorch model wrapper
- **ImageUtils**: Preprocessing/postprocessing utilities
- **ResultActivity**: Display before/after comparison

## Performance Targets

- **Model Size**: <50MB (INT8 quantized)
- **Inference Time**: 2-3 seconds on Snapdragon 8 Elite
- **Memory Usage**: <200MB peak
- **Cold Start**: <500ms model load

## Technologies

- **Android**: Kotlin, CameraX, ExecuTorch Android Runtime
- **ML Framework**: PyTorch 2.x, ExecuTorch
- **Model**: NAFNet (Simple Baselines for Image Restoration)
- **Training**: Google Colab with T4 GPU, GoPro dataset

## Development

### Testing
```bash
cd android
./gradlew test
./gradlew connectedAndroidTest
```

### Debugging
- Enable USB debugging on device
- View logs: `adb logcat | grep FrameFix`

## Contributing

This project was built for the ExecuTorch + Qualcomm Edge AI Hackathon. Contributions welcome!

## License

MIT License - See LICENSE file for details

## Acknowledgments

- NAFNet: Simple Baselines for Image Restoration
- ExecuTorch: PyTorch edge runtime
- GoPro Dataset: Deblurring benchmark dataset

