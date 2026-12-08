package com.med.sleepmanager.history

import android.app.Activity
import android.content.ClipboardManager
import android.os.Bundle
import android.util.AtomicFile
import android.widget.TextView
import java.io.File

/** Manual fixture intake, compiled only into the separate history test APK. */
class OfficialDiagnosticsFixtureActivity : Activity() {
    private lateinit var status: TextView
    private var attempted = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        status = TextView(this).apply {
            text = "Copy log in the official SleepManager app, then open this importer."
            setPadding(32, 48, 32, 32)
            textSize = 18f
        }
        setContentView(status)
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (!hasFocus || attempted) return
        attempted = true
        val clipboard = getSystemService(ClipboardManager::class.java) ?: run {
            status.text = "Clipboard service is unavailable."
            return
        }
        if (clipboard.primaryClipDescription?.label?.toString() != "SleepManager log") {
            status.text = "No official SleepManager log on the clipboard. Copy log first."
            return
        }
        val clip = clipboard.primaryClip
        val report = clip?.takeIf { it.itemCount == 1 }?.getItemAt(0)?.text?.toString()
        if (report == null || !report.startsWith("SleepManager diagnostics\n") ||
            report.length > 2_000_000
        ) {
            status.text = "The clipboard does not contain a supported SleepManager report."
            return
        }
        val destination = AtomicFile(File(filesDir, "official-diagnostics.txt"))
        var stream: java.io.FileOutputStream? = null
        try {
            stream = destination.startWrite()
            stream.write(report.toByteArray(Charsets.UTF_8))
            destination.finishWrite(stream)
            status.text = "Official diagnostics saved as a read-only test fixture.\n\n" +
                "Settings and automation are unchanged. This snapshot is not live history."
        } catch (failure: Exception) {
            stream?.let(destination::failWrite)
            status.text = "Unable to save the report: ${failure.javaClass.simpleName}"
        }
    }
}
