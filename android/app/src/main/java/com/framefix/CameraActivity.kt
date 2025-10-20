package com.framefix

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.framefix.databinding.ActivityCameraBinding
import kotlinx.coroutines.launch
import java.io.File
import java.text.SimpleDateFormat
import java.util.*
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

/**
 * CameraActivity - Handles camera capture and image processing
 */
class CameraActivity : AppCompatActivity() {

    private lateinit var binding: ActivityCameraBinding
    private var imageCapture: ImageCapture? = null
    private var camera: Camera? = null
    private var cameraProvider: ProcessCameraProvider? = null
    private var lensFacing = CameraSelector.LENS_FACING_BACK
    private lateinit var cameraExecutor: ExecutorService
    private lateinit var deblurProcessor: DeblurProcessor

    private var capturedImagePath: String? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityCameraBinding.inflate(layoutInflater)
        setContentView(binding.root)

        cameraExecutor = Executors.newSingleThreadExecutor()
        deblurProcessor = DeblurProcessor(this)

        setupViews()
        startCamera()
        loadModel()
    }

    private fun setupViews() {
        binding.btnBack.setOnClickListener {
            finish()
        }

        binding.btnCapture.setOnClickListener {
            takePhoto()
        }

        binding.btnSwitchCamera.setOnClickListener {
            lensFacing = if (lensFacing == CameraSelector.LENS_FACING_BACK) {
                CameraSelector.LENS_FACING_FRONT
            } else {
                CameraSelector.LENS_FACING_BACK
            }
            startCamera()
        }
    }

    private fun loadModel() {
        lifecycleScope.launch {
            val success = deblurProcessor.loadModel()
            if (!success) {
                Toast.makeText(
                    this@CameraActivity,
                    R.string.error_model_load,
                    Toast.LENGTH_LONG
                ).show()
            }
        }
    }

    private fun startCamera() {
        val cameraProviderFuture = ProcessCameraProvider.getInstance(this)

        cameraProviderFuture.addListener({
            try {
                cameraProvider = cameraProviderFuture.get()
                bindCameraUseCases()
            } catch (e: Exception) {
                Log.e(TAG, "Camera initialization failed", e)
                Toast.makeText(
                    this,
                    getString(R.string.error_camera_init),
                    Toast.LENGTH_SHORT
                ).show()
            }
        }, ContextCompat.getMainExecutor(this))
    }

    private fun bindCameraUseCases() {
        val cameraProvider = cameraProvider ?: throw IllegalStateException("Camera initialization failed.")

        val cameraSelector = CameraSelector.Builder()
            .requireLensFacing(lensFacing)
            .build()

        // Preview
        val preview = Preview.Builder()
            .build()
            .also {
                it.setSurfaceProvider(binding.previewView.surfaceProvider)
            }

        // Image Capture
        imageCapture = ImageCapture.Builder()
            .setCaptureMode(ImageCapture.CAPTURE_MODE_MAXIMIZE_QUALITY)
            .build()

        try {
            cameraProvider.unbindAll()
            camera = cameraProvider.bindToLifecycle(
                this,
                cameraSelector,
                preview,
                imageCapture
            )
        } catch (e: Exception) {
            Log.e(TAG, "Use case binding failed", e)
        }
    }

    private fun takePhoto() {
        val imageCapture = imageCapture ?: return

        // Create output file
        val photoFile = File(
            externalMediaDirs.firstOrNull(),
            SimpleDateFormat(FILENAME_FORMAT, Locale.US)
                .format(System.currentTimeMillis()) + ".jpg"
        )

        val outputOptions = ImageCapture.OutputFileOptions.Builder(photoFile).build()

        imageCapture.takePicture(
            outputOptions,
            ContextCompat.getMainExecutor(this),
            object : ImageCapture.OnImageSavedCallback {
                override fun onImageSaved(output: ImageCapture.OutputFileResults) {
                    capturedImagePath = photoFile.absolutePath
                    Log.d(TAG, "Photo captured: ${photoFile.absolutePath}")
                    processImage()
                }

                override fun onError(exc: ImageCaptureException) {
                    Log.e(TAG, "Photo capture failed: ${exc.message}", exc)
                    Toast.makeText(
                        this@CameraActivity,
                        "Photo capture failed",
                        Toast.LENGTH_SHORT
                    ).show()
                }
            }
        )
    }

    private fun processImage() {
        val imagePath = capturedImagePath ?: return

        // Show processing overlay
        showProcessingOverlay(true)

        lifecycleScope.launch {
            try {
                // Process image with deblur model
                val deblurredBitmap = deblurProcessor.processImageFromPath(imagePath)

                if (deblurredBitmap != null) {
                    // Save deblurred image
                    val deblurredFile = File(
                        externalMediaDirs.firstOrNull(),
                        "deblurred_${System.currentTimeMillis()}.jpg"
                    )
                    
                    val saved = ImageUtils.saveBitmap(deblurredBitmap, deblurredFile)

                    if (saved) {
                        // Navigate to result activity
                        val intent = Intent(this@CameraActivity, ResultActivity::class.java).apply {
                            putExtra(ResultActivity.EXTRA_ORIGINAL_PATH, imagePath)
                            putExtra(ResultActivity.EXTRA_PROCESSED_PATH, deblurredFile.absolutePath)
                        }
                        startActivity(intent)
                        finish()
                    } else {
                        showError("Failed to save processed image")
                    }
                } else {
                    showError(getString(R.string.error_processing))
                }
            } catch (e: Exception) {
                Log.e(TAG, "Error processing image", e)
                showError(getString(R.string.error_processing))
            } finally {
                showProcessingOverlay(false)
            }
        }
    }

    private fun showProcessingOverlay(show: Boolean) {
        binding.processingOverlay.visibility = if (show) View.VISIBLE else View.GONE
    }

    private fun showError(message: String) {
        runOnUiThread {
            showProcessingOverlay(false)
            Toast.makeText(this, message, Toast.LENGTH_SHORT).show()
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        cameraExecutor.shutdown()
        deblurProcessor.release()
    }

    companion object {
        private const val TAG = "CameraActivity"
        private const val FILENAME_FORMAT = "yyyy-MM-dd-HH-mm-ss-SSS"
    }
}

