package com.framefix

import android.content.Context
import android.graphics.Bitmap
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.pytorch.IValue
import org.pytorch.Module
import org.pytorch.Tensor
import java.io.File
import java.io.FileOutputStream

/**
 * DeblurProcessor - Manages ExecuTorch model loading and inference for image deblurring
 */
class DeblurProcessor(private val context: Context) {

    companion object {
        private const val TAG = "DeblurProcessor"
        private const val MODEL_FILE_NAME = "nafnet_deblur.pte"  // NAFNet ExecuTorch model
        private const val INPUT_SIZE = 512  // Model input size
    }

    private var module: Module? = null
    private var isModelLoaded = false

    /**
     * Initialize and load the model
     */
    suspend fun loadModel(): Boolean = withContext(Dispatchers.IO) {
        try {
            Log.d(TAG, "Loading deblur model...")

            // Copy model from assets to cache if needed
            val modelFile = assetFilePath(context, MODEL_FILE_NAME)

            // Load PyTorch module (will use ExecuTorch when available)
            module = Module.load(modelFile)
            isModelLoaded = true

            Log.d(TAG, "Model loaded successfully!")
            true
        } catch (e: Exception) {
            Log.e(TAG, "Error loading model: ${e.message}", e)
            isModelLoaded = false
            false
        }
    }

    /**
     * Process (deblur) an image
     */
    suspend fun processImage(inputBitmap: Bitmap): Bitmap? = withContext(Dispatchers.Default) {
        if (!isModelLoaded || module == null) {
            Log.e(TAG, "Model not loaded!")
            return@withContext null
        }

        try {
            Log.d(TAG, "Processing image...")
            val startTime = System.currentTimeMillis()

            // 1. Preprocess: Resize and convert to tensor
            val resizedBitmap = ImageUtils.centerCropSquare(inputBitmap, INPUT_SIZE)
            val inputArray = ImageUtils.bitmapToFloatArray(resizedBitmap)

            // 2. Create tensor (1, 3, 512, 512)
            val inputTensor = Tensor.fromBlob(
                inputArray,
                longArrayOf(1, 3, INPUT_SIZE.toLong(), INPUT_SIZE.toLong())
            )

            // 3. Run inference
            val outputTensor = module!!.forward(IValue.from(inputTensor)).toTensor()

            // 4. Postprocess: Convert back to bitmap
            val outputArray = outputTensor.dataAsFloatArray
            val outputBitmap = ImageUtils.floatArrayToBitmap(outputArray, INPUT_SIZE, INPUT_SIZE)

            // 5. Resize back to original size
            val finalBitmap = Bitmap.createScaledBitmap(
                outputBitmap,
                inputBitmap.width,
                inputBitmap.height,
                true
            )

            val processingTime = System.currentTimeMillis() - startTime
            Log.d(TAG, "Processing complete in ${processingTime}ms")

            finalBitmap
        } catch (e: Exception) {
            Log.e(TAG, "Error processing image: ${e.message}", e)
            null
        }
    }

    /**
     * Process image from file path
     */
    suspend fun processImageFromPath(imagePath: String): Bitmap? {
        val bitmap = ImageUtils.loadBitmap(imagePath) ?: return null
        return processImage(bitmap)
    }

    /**
     * Release model resources
     */
    fun release() {
        try {
            module?.destroy()
            module = null
            isModelLoaded = false
            Log.d(TAG, "Model released")
        } catch (e: Exception) {
            Log.e(TAG, "Error releasing model: ${e.message}", e)
        }
    }

    /**
     * Check if model is loaded
     */
    fun isLoaded(): Boolean = isModelLoaded

    /**
     * Copy asset file to cache directory
     */
    private fun assetFilePath(context: Context, assetName: String): String {
        val file = File(context.filesDir, assetName)
        
        // If file already exists, return path
        if (file.exists()) {
            return file.absolutePath
        }

        // Copy from assets
        try {
            context.assets.open(assetName).use { inputStream ->
                FileOutputStream(file).use { outputStream ->
                    val buffer = ByteArray(4 * 1024)
                    var read: Int
                    while (inputStream.read(buffer).also { read = it } != -1) {
                        outputStream.write(buffer, 0, read)
                    }
                    outputStream.flush()
                }
            }
            Log.d(TAG, "Model file copied to ${file.absolutePath}")
            return file.absolutePath
        } catch (e: Exception) {
            Log.e(TAG, "Error copying model file: ${e.message}", e)
            throw e
        }
    }

    /**
     * Get model information
     */
    fun getModelInfo(): String {
        return """
            Model: NAFNet Mobile
            Input Size: ${INPUT_SIZE}x${INPUT_SIZE}
            Status: ${if (isModelLoaded) "Loaded" else "Not Loaded"}
        """.trimIndent()
    }
}

