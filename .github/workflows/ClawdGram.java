package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

/** Настройки ClawdGram. */
public class ClawdGram {
    private static volatile int ghost = -1;

    private static SharedPreferences prefs() {
        return ApplicationLoader.applicationContext.getSharedPreferences("clawdgram", Context.MODE_PRIVATE);
    }

    /** Режим призрака: не слать «прочитано», «печатает» и «в сети». */
    public static boolean ghost() {
        if (ghost < 0) {
            ghost = prefs().getBoolean("ghost", false) ? 1 : 0;
        }
        return ghost == 1;
    }

    public static void setGhost(boolean on) {
        ghost = on ? 1 : 0;
        prefs().edit().putBoolean("ghost", on).apply();
    }
}
