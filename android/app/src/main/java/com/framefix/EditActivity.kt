package com.framefix

import android.content.Intent
import android.graphics.Bitmap
import android.os.Bundle
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.bumptech.glide.Glide
import com.framefix.databinding.ActivityEditBinding
import kotlinx.coroutines.launch
import java.io.File
import java.io.FileOutputStream

/**
 * EditActivity - AI-powered image editing with text prompts
 */
class EditActivity : AppCompatActivity() {

    private lateinit var binding: ActivityEditBinding
    private var imagePath: String? = null
    private var currentBitmap: Bitmap? = null
    private lateinit var imageEditor: ImageEditorProcessor

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityEditBinding.inflate(layoutInflater)
        setContentView(binding.root)

        imagePath = intent.getStringExtra(EXTRA_IMAGE_PATH)

        imageEditor = ImageEditorProcessor(this)

        setupViews()
        loadImage()
        loadModels()
    }

    private fun setupViews() {
        binding.btnBack.setOnClickListener {
            finish()
        }

        binding.btnCancel.setOnClickListener {
            finish()
        }

        binding.btnApplyEdit.setOnClickListener {
            val prompt = binding.etPrompt.text?.toString()
            if (prompt.isNullOrBlank()) {
                Toast.makeText(this, "Please enter a prompt or select a preset", Toast.LENGTH_SHORT).show()
            } else {
                applyEdit(prompt)
            }
        }

        // Preset chip listeners
        binding.chipGoldenHour.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.GOLDEN_HOUR)
        }

        binding.chipProfessional.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.PROFESSIONAL)
        }

        binding.chipVibrant.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.VIBRANT)
        }

        binding.chipVintage.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.VINTAGE)
        }

        binding.chipDramatic.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.DRAMATIC)
        }

        binding.chipBW.setOnClickListener {
            applyEdit(ImageEditorProcessor.Presets.BW)
        }
    }

    private fun loadImage() {
        imagePath?.let { path ->
            currentBitmap = ImageUtils.loadBitmap(path)
            currentBitmap?.let { bitmap ->
                Glide.with(this)
                    .load(bitmap)
                    .into(binding.ivPreview)
            }
        }
    }

    private fun loadModels() {
        lifecycleScope.launch {
            showLoading("Loading AI models...")
            val success = imageEditor.loadModels()

            if (!success) {
                Toast.makeText(
                    this@EditActivity,
                    "⚠️ AI editing models not found. Please add InstructPix2Pix models to assets.",
                    Toast.LENGTH_LONG
                ).show()
                binding.btnApplyEdit.isEnabled = false
                binding.chipGroupPresets.visibility = View.GONE
            }

            hideLoading()
        }
    }

    private fun applyEdit(prompt: String) {
        val bitmap = currentBitmap ?: return

        lifecycleScope.launch {
            showLoading("Editing with AI...\n\"$prompt\"")

            val editedBitmap = imageEditor.editImage(
                bitmap,
                prompt,
                imageGuidanceScale = 1.5f,
                textGuidanceScale = 7.5f
            )

            hideLoading()

            if (editedBitmap != null) {
                // Save edited image
                val editedFile = File(cacheDir, "edited_${System.currentTimeMillis()}.jpg")
                FileOutputStream(editedFile).use { out ->
                    editedBitmap.compress(Bitmap.CompressFormat.JPEG, 95, out)
                }

                // Return to ResultActivity with edited image
                val intent = Intent(this@EditActivity, ResultActivity::class.java).apply {
                    putExtra(ResultActivity.EXTRA_ORIGINAL_PATH, imagePath)
                    putExtra(ResultActivity.EXTRA_PROCESSED_PATH, editedFile.absolutePath)
                    flags = Intent.FLAG_ACTIVITY_CLEAR_TOP
                }
                startActivity(intent)
                finish()
            } else {
                Toast.makeText(
                    this@EditActivity,
                    "Failed to edit image. Please try again.",
                    Toast.LENGTH_SHORT
                ).show()
            }
        }
    }

    private fun showLoading(message: String) {
        binding.processingOverlay.visibility = View.VISIBLE
        binding.tvProcessing.text = message
        binding.btnApplyEdit.isEnabled = false
        binding.btnCancel.isEnabled = false
        binding.chipGroupPresets.isEnabled = false
    }

    private fun hideLoading() {
        binding.processingOverlay.visibility = View.GONE
        binding.btnApplyEdit.isEnabled = true
        binding.btnCancel.isEnabled = true
        binding.chipGroupPresets.isEnabled = true
    }

    override fun onDestroy() {
        super.onDestroy()
        imageEditor.release()
        currentBitmap?.recycle()
    }

    companion object {
        const val EXTRA_IMAGE_PATH = "image_path"
    }
}
