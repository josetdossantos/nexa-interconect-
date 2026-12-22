package com.nexa.music

import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts
import androidx.media3.common.MediaItem
import androidx.media3.common.MediaMetadata
import androidx.media3.session.MediaController
import androidx.media3.session.SessionToken
import com.google.common.util.concurrent.ListenableFuture
import java.util.concurrent.Executor

class MainActivity : ComponentActivity() {
    private var controllerFuture: ListenableFuture<MediaController>? = null
    private var controller: MediaController? = null
    private lateinit var status: TextView
    private val executor = Executor { it.run() }
    private val picker = registerForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris ->
        if (uris.isNullOrEmpty()) return@registerForActivityResult
        val items = uris.map { uri ->
            try { contentResolver.takePersistableUriPermission(uri, android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Exception) {}
            MediaItem.Builder().setUri(uri).setMediaMetadata(
                MediaMetadata.Builder().setTitle(uri.lastPathSegment ?: "Faixa selecionada").build()
            ).build()
        }
        controller?.apply {
            clearMediaItems()
            setMediaItems(items)
            prepare()
            play()
        }
        status.text = "${items.size} faixa(s) adicionada(s) à fila"
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(28, 36, 28, 36)
            setBackgroundColor(0xFF101820.toInt())
        }
        val title = TextView(this).apply {
            text = "NEXA MUSIC"
            textSize = 30f
            setTextColor(0xFF55D6BE.toInt())
            gravity = Gravity.CENTER
        }
        status = TextView(this).apply {
            text = "Sua música. Do seu jeito."
            textSize = 16f
            setTextColor(0xFFFFFFFF.toInt())
            gravity = Gravity.CENTER
            setPadding(0, 24, 0, 28)
        }
        fun button(label: String, action: () -> Unit) = Button(this).apply {
            text = label
            setOnClickListener { action() }
        }
        layout.addView(title)
        layout.addView(status)
        layout.addView(button("ADICIONAR MÚSICAS") { picker.launch(arrayOf("audio/*")) })
        layout.addView(button("ANTERIOR") { controller?.seekToPreviousMediaItem() })
        layout.addView(button("PLAY / PAUSE") {
            controller?.let { if (it.isPlaying) it.pause() else it.play() }
        })
        layout.addView(button("PRÓXIMA") { controller?.seekToNextMediaItem() })
        layout.addView(button("LIMPAR FILA") { controller?.clearMediaItems(); status.text = "Fila limpa" })
        setContentView(layout)
        connectController()
    }

    private fun connectController() {
        val token = SessionToken(this, android.content.ComponentName(this, PlaybackService::class.java))
        controllerFuture = MediaController.Builder(this, token).buildAsync()
        controllerFuture?.addListener({
            try { controller = controllerFuture?.get() } catch (_: Exception) {
                status.text = "Não foi possível iniciar o reprodutor."
            }
        }, executor)
    }

    override fun onDestroy() {
        controllerFuture?.let { MediaController.releaseFuture(it) }
        controller = null
        super.onDestroy()
    }
}
