package com.example.bibleclock

import android.app.Activity
import android.os.Bundle
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(TextView(this).apply {
            text = "Biblijski sat je instaliran.\n\nDugo pritisnite prazno mesto na početnom ekranu → Vidžeti → Biblijski sat."
            textSize = 18f; setPadding(48, 96, 48, 48)
        })
    }
}
