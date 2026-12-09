package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.HashSet;
import java.util.Set;

/** Настройки и значки ClawdGram. */
public class ClawdGram {
    /** Подставляется при сборке из секрета BADGES_URL (ссылка на публичный badges.json). */
    public static final String BADGES_URL = "";
    public static final String BADGE = " 🦀"; // крабик

    private static volatile int ghost = -1;
    private static volatile Set<Long> badgeUsers;
    private static volatile boolean loading;
    private static long lastLoad;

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

    private static void parse(String json, Set<Long> out) throws Exception {
        JSONArray a = new JSONObject(json).optJSONArray("users");
        for (int i = 0; a != null && i < a.length(); i++) {
            out.add(a.getLong(i));
        }
    }

    private static Set<Long> badges() {
        Set<Long> b = badgeUsers;
        long now = System.currentTimeMillis();
        if (b == null) {
            b = new HashSet<>();
            try {
                parse(prefs().getString("badges", "{}"), b);
            } catch (Exception ignore) {
            }
            badgeUsers = b;
        }
        if (!loading && BADGES_URL.length() > 0 && now - lastLoad > 3600_000L) {
            loading = true;
            lastLoad = now;
            new Thread(() -> {
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(BADGES_URL).openConnection();
                    c.setConnectTimeout(8000);
                    c.setReadTimeout(8000);
                    BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
                    StringBuilder sb = new StringBuilder();
                    String l;
                    while ((l = r.readLine()) != null) {
                        sb.append(l);
                    }
                    r.close();
                    Set<Long> n = new HashSet<>();
                    parse(sb.toString(), n);
                    badgeUsers = n;
                    prefs().edit().putString("badges", sb.toString()).apply();
                } catch (Exception ignore) {
                } finally {
                    loading = false;
                }
            }, "clawdgram-badges").start();
        }
        return b;
    }

    /** Добавляет крабика рядом с именем разработчиков. */
    public static String decorate(long userId, String name) {
        return badges().contains(userId) ? name + BADGE : name;
    }

    /** Раздел «Настройки ClawdGram». */
    public static void showMenu(BaseFragment f) {
        if (f == null || f.getParentActivity() == null) {
            return;
        }
        CharSequence[] items = new CharSequence[]{
                "Режим призрака: " + (ghost() ? "ВКЛЮЧЁН" : "выключен"),
                "Иконка приложения: Настройки чатов → Оформление",
                "Фон профиля — скоро",
                "Подключить краба по коду — скоро"
        };
        AlertDialog.Builder b = new AlertDialog.Builder(f.getParentActivity());
        b.setTitle("ClawdGram \uD83E\uDD80");
        b.setItems(items, (dialog, which) -> {
            if (which == 0) {
                setGhost(!ghost());
                showMenu(f);
            }
        });
        f.showDialog(b.create());
    }
}
