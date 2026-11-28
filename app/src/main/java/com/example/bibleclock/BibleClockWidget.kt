package com.example.bibleclock

import android.app.AlarmManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.os.Build
import android.text.format.DateFormat
import android.widget.RemoteViews
import java.util.Calendar

class BibleClockWidget : AppWidgetProvider() {

    override fun onUpdate(c: Context, m: AppWidgetManager, ids: IntArray) { refresh(c); schedule(c) }

    override fun onReceive(c: Context, i: Intent) {
        super.onReceive(c, i)
        if (i.action == TICK || i.action == Intent.ACTION_TIME_CHANGED || i.action == Intent.ACTION_TIMEZONE_CHANGED) {
            refresh(c); schedule(c)
        }
    }

    override fun onDisabled(c: Context) { c.getSystemService(AlarmManager::class.java).cancel(tickIntent(c)) }

    companion object {
        const val TICK = "com.example.bibleclock.TICK"
        // verses.tsv (sortiran po ključu): poglavlje*100+minut \t oznaka \t tekst; više redova po vremenu = različite knjige
        private fun candidates(c: Context, key: Int): List<Pair<String, String>> {
            val out = ArrayList<Pair<String, String>>()
            c.assets.open("verses.tsv").bufferedReader().useLines { lines ->
                for (l in lines) {
                    val p = l.split('\t')
                    if (p.size != 3) continue
                    val k = p[0].toInt()
                    if (k == key) out.add(p[1] to p[2]) else if (k > key) break
                }
            }
            return out
        }

        private fun tickIntent(c: Context) = PendingIntent.getBroadcast(
            c, 0, Intent(c, BibleClockWidget::class.java).setAction(TICK),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        private fun schedule(c: Context) {
            val am = c.getSystemService(AlarmManager::class.java)
            val next = Calendar.getInstance().apply {
                add(Calendar.MINUTE, 1); set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
            }.timeInMillis
            // RTC (bez buđenja telefona): ažurira se čim je telefon budan, pa ne troši bateriju dok spava
            if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
                am.setExactAndAllowWhileIdle(AlarmManager.RTC, next, tickIntent(c))
            else am.setAndAllowWhileIdle(AlarmManager.RTC, next, tickIntent(c))
        }

        private fun refresh(c: Context) {
            val mgr = AppWidgetManager.getInstance(c)
            val ids = mgr.getAppWidgetIds(ComponentName(c, BibleClockWidget::class.java))
            if (ids.isEmpty()) return
            val now = Calendar.getInstance()
            val h24 = DateFormat.is24HourFormat(c)
            val h = if (h24) now.get(Calendar.HOUR_OF_DAY) else now.get(Calendar.HOUR).let { if (it == 0) 12 else it }
            val m = now.get(Calendar.MINUTE)
            val chapter = if (h == 0) 24 else h            // 00:xx = poglavlje 24
            val key = chapter * 100 + m
            val list = candidates(c, key)
            val day = (System.currentTimeMillis() / 86_400_000L).toInt()   // svaki dan sledeća knjiga za isto vreme
            val (ref, text) = if (list.isEmpty()) "" to "" else list[(day + key) % list.size]
            val rv = RemoteViews(c.packageName, R.layout.widget).apply {
                setTextViewText(R.id.time, if (h24) "%02d:%02d".format(h, m) else "%d:%02d".format(h, m))
                setTextViewText(R.id.ref, ref)
                setTextViewText(R.id.text, text)
            }
            mgr.updateAppWidget(ids, rv)
        }
    }
}
