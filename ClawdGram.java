package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;

import android.widget.Toast;

import org.json.JSONArray;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Set;

/** Настройки и значки ClawdGram. */
public class ClawdGram {
    /** Подставляется при сборке из секрета BADGES_URL (ссылка на публичный badges.json). */
    public static final String BADGES_URL = "";
    public static final String BADGE = " 🦀"; // крабик

    private static volatile int ghost = -1;
    private static volatile Set<String> badgeUsers;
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

    /** В badges.json: "users": [id, ...], "usernames": ["name", ...] (без @). */
    private static void parse(String json, Set<String> out) throws Exception {
        JSONObject o = new JSONObject(json);
        JSONArray a = o.optJSONArray("users");
        for (int i = 0; a != null && i < a.length(); i++) {
            out.add("id" + a.getLong(i));
        }
        JSONArray n = o.optJSONArray("usernames");
        for (int i = 0; n != null && i < n.length(); i++) {
            out.add("u" + n.getString(i).replace("@", "").toLowerCase());
        }
    }

    private static Set<String> badges() {
        Set<String> b = badgeUsers;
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
                    Set<String> n = new HashSet<>();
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
    public static String decorate(TLRPC.User user, String name) {
        if (user == null) {
            return name;
        }
        Set<String> b = badges();
        boolean has = b.contains("id" + user.id);
        if (!has && user.username != null && user.username.length() > 0) {
            has = b.contains("u" + user.username.toLowerCase());
        }
        return has ? name + BADGE : name;
    }

    // ---------- Мут собеседников (команды .mute / .unmute в личном чате)
    private static Set<Long> muted;

    private static synchronized Set<Long> mutedSet() {
        if (muted == null) {
            muted = new HashSet<>();
            for (String x : prefs().getStringSet("muted", new HashSet<>())) {
                try {
                    muted.add(Long.parseLong(x));
                } catch (Exception ignore) {
                }
            }
        }
        return muted;
    }

    private static void saveMuted() {
        Set<String> out = new HashSet<>();
        for (Long l : mutedSet()) {
            out.add(String.valueOf(l));
        }
        prefs().edit().putStringSet("muted", out).apply();
    }

    public static boolean isMuted(long dialogId) {
        return dialogId > 0 && mutedSet().contains(dialogId);
    }

    private static void toast(String t) {
        AndroidUtilities.runOnUIThread(() -> Toast.makeText(ApplicationLoader.applicationContext, t, Toast.LENGTH_SHORT).show());
    }

    /** true, если текст был командой (тогда сообщение не отправляется). */
    public static boolean handleCommand(long dialogId, String text) {
        if (dialogId <= 0 || text == null) {
            return false;
        }
        String t = text.trim().toLowerCase();
        if (t.equals(".mute")) {
            mutedSet().add(dialogId);
            saveMuted();
            toast("Собеседник в муте.");
            return true;
        }
        if (t.equals(".unmute")) {
            mutedSet().remove(dialogId);
            saveMuted();
            toast("Собеседник размучен.");
            return true;
        }
        return false;
    }

    /** Убирает входящие от замученного собеседника и удаляет их у тебя. */
    public static void dropIncoming(MessagesController mc, long dialogId, ArrayList<MessageObject> messages) {
        ArrayList<Integer> ids = new ArrayList<>();
        for (int i = messages.size() - 1; i >= 0; i--) {
            MessageObject m = messages.get(i);
            if (!m.isOut()) {
                if (m.getId() > 0) {
                    ids.add(m.getId());
                }
                messages.remove(i);
            }
        }
        if (!ids.isEmpty()) {
            mc.deleteMessages(ids, null, null, dialogId, false, 0);
        }
    }

    /** Раздел «Настройки ClawdGram». */
    public static void showMenu(BaseFragment f) {
        if (f == null || f.getParentActivity() == null) {
            return;
        }
        CharSequence[] items = new CharSequence[]{
                "Режим призрака: " + (ghost() ? "ВКЛЮЧЁН" : "выключен"),
                "Иконка приложения: Настройки чатов → Оформление",
                "Мут: напиши .mute или .unmute в личном чате",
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
