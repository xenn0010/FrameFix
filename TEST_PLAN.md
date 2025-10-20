# FrameFix - Testing Checklist

## ✅ Pre-Model Tests (Do Now)

### Android Build
- [ ] Project opens in Android Studio
- [ ] Gradle sync succeeds
- [ ] `gradlew assembleDebug` builds successfully
- [ ] APK installs on device

### Camera Functionality
- [ ] App launches without crash
- [ ] Camera permission requested
- [ ] Camera preview shows
- [ ] Can switch front/back camera
- [ ] Capture button works

### UI/UX
- [ ] All screens render correctly
- [ ] Navigation works (MainActivity → CameraActivity)
- [ ] Buttons are clickable
- [ ] Loading states visible
- [ ] Error messages clear

---

## ✅ Post-Model Tests (After Training)

### Model Integration
- [ ] Model file copied to assets/
- [ ] Model loads without error (< 500ms)
- [ ] Model information displays correctly
- [ ] No memory errors

### Image Processing
- [ ] Can process test image
- [ ] Processing completes (2-5 seconds)
- [ ] Output image quality good
- [ ] No crashes during processing

### End-to-End Flow
- [ ] Take photo → Process → View result (full flow)
- [ ] Before/after comparison shows
- [ ] Can save to gallery
- [ ] Can retake photo

### Performance
- [ ] Cold start < 1 second
- [ ] Model load < 500ms
- [ ] Inference 2-3 seconds
- [ ] Memory usage < 200MB
- [ ] No memory leaks

---

## ✅ Demo Readiness Tests

### Test Images
- [ ] Camera shake → Sharp (works)
- [ ] Motion blur → Clear (works)
- [ ] Text blur → Readable (works)
- [ ] Selfie blur → Sharp (works)
- [ ] Multiple in a row (stable)

### Demo Flow
- [ ] Can do full demo in < 60 seconds
- [ ] Results are impressive
- [ ] App doesn't crash during demo
- [ ] Side-by-side comparison ready

### Presentation
- [ ] Slides/pitch ready
- [ ] Demo photos collected
- [ ] Backup plan if internet fails
- [ ] Can explain technology

---

## 🐛 Known Issues Log

Issue #1: [Track any issues you find]
- Description:
- Severity:
- Workaround:
- Fix status:

---

## 📊 Performance Log

Test Run #1:
- Device:
- Model load time:
- Inference time:
- Memory usage:
- Result quality:

---

**Update this as you test!**

