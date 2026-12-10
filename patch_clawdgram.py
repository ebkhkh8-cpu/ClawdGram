#!/usr/bin/env python3
"""Применяет патч ClawdGram (этап 1) к форку DrKLO/Telegram. Запуск из корня репозитория."""
import sys

def sub(path, old, new, count=1):
    s = open(path, encoding="utf-8").read()
    if new in s and old not in s:
        print("уже применено:", path)
        return
    if s.count(old) != count:
        sys.exit("НЕ НАЙДЕНО (%d вместо %d) в %s:\n%s" % (s.count(old), count, path, old))
    open(path, "w", encoding="utf-8").write(s.replace(old, new))
    print("ok:", path)

J = "TMessagesProj/src/main/java/org/telegram/"

# 1. Режим призрака: «прочитано»
sub(J + "messenger/MessagesController.java",
    "    private void completeReadTask(ReadTask task) {\n",
    "    private void completeReadTask(ReadTask task) {\n        if (ClawdGram.ghost()) {\n            return;\n        }\n")
# 2. «печатает»
sub(J + "messenger/MessagesController.java",
    "        if (threads.get(threadMsgId) != null) {\n            return false;\n        }\n        if (!DialogObject.isEncryptedDialog(dialogId)) {\n            TLRPC.TL_messages_setTyping",
    "        if (ClawdGram.ghost()) {\n            return false;\n        }\n        if (threads.get(threadMsgId) != null) {\n            return false;\n        }\n        if (!DialogObject.isEncryptedDialog(dialogId)) {\n            TLRPC.TL_messages_setTyping")
# 3. «в сети»
sub(J + "messenger/MessagesController.java",
    "if (!ignoreSetOnline && getConnectionsManager().getPauseTime() == 0",
    "if (!ClawdGram.ghost() && !ignoreSetOnline && getConnectionsManager().getPauseTime() == 0")
# 4. Оранжевые аватарки
sub(J + "ui/ActionBar/Theme.java",
    "public static int[] keys_avatar_background = {key_avatar_backgroundRed, key_avatar_backgroundOrange, key_avatar_backgroundViolet, key_avatar_backgroundGreen, key_avatar_backgroundCyan, key_avatar_backgroundBlue, key_avatar_backgroundPink};",
    "public static int[] keys_avatar_background = {key_avatar_backgroundOrange, key_avatar_backgroundOrange, key_avatar_backgroundOrange, key_avatar_backgroundOrange, key_avatar_backgroundOrange, key_avatar_backgroundOrange, key_avatar_backgroundOrange};")
sub(J + "ui/ActionBar/Theme.java",
    "public static int[] keys_avatar_background2 = {key_avatar_background2Red, key_avatar_background2Orange, key_avatar_background2Violet, key_avatar_background2Green, key_avatar_background2Cyan, key_avatar_background2Blue, key_avatar_background2Pink};",
    "public static int[] keys_avatar_background2 = {key_avatar_background2Orange, key_avatar_background2Orange, key_avatar_background2Orange, key_avatar_background2Orange, key_avatar_background2Orange, key_avatar_background2Orange, key_avatar_background2Orange};")
# 5. Пункт «ClawdGram» в настройках (после «Язык»)
PA = J + "ui/ProfileActivity.java"
sub(PA, "    private int languageRow;\n", "    private int languageRow;\n    private int clawdRow;\n")
sub(PA, "        languageRow = -1;\n", "        languageRow = -1;\n        clawdRow = -1;\n")
sub(PA, "                languageRow = rowCount++;\n", "                languageRow = rowCount++;\n                clawdRow = rowCount++;\n")
sub(PA, "            } else if (position == languageRow) {\n                presentFragment(new LanguageSelectActivity());",
    "            } else if (position == clawdRow) {\n                ClawdGram.showMenu(this);\n            } else if (position == languageRow) {\n                presentFragment(new LanguageSelectActivity());")
sub(PA, "                    } else if (position == languageRow) {\n                        textCell.setTextAndValueAndIcon(",
    "                    } else if (position == clawdRow) {\n                        textCell.setTextAndIcon(\"ClawdGram \\uD83E\\uDD80\", R.drawable.msg2_help, false);\n                        textCell.setImageLeft(23);\n                    } else if (position == languageRow) {\n                        textCell.setTextAndValueAndIcon(")
sub(PA, "position == languageRow || position == setUsernameRow", "position == clawdRow || position == languageRow || position == setUsernameRow")
sub(PA, "position == languageRow || position == dataRow", "position == clawdRow || position == languageRow || position == dataRow")
sub(PA, "            put(++pointer, languageRow, sparseIntArray);\n", "            put(++pointer, languageRow, sparseIntArray);\n            put(++pointer, clawdRow, sparseIntArray);\n")
if "import org.telegram.messenger.ClawdGram;" not in open(PA, encoding="utf-8").read():
    sub(PA, "import org.telegram.messenger.AndroidUtilities;", "import org.telegram.messenger.AndroidUtilities;\nimport org.telegram.messenger.ClawdGram;")

# 5b. Оранжевая иконка вместо синей
import re
sub("TMessagesProj/src/main/res/drawable/icon_background_sa.xml", "#289AD1", "#E8590C")
sub("TMessagesProj/src/main/res/drawable/icon_background_sa.xml", "#38AEEB", "#FF8A3D")
# 5c. Иконка «Крабик» в списке иконок приложения
sub(J + "ui/LauncherIconController.java",
    "R.string.AppIconNox, true);",
    "R.string.AppIconNox, true),\n        CRAB(\"CrabIcon\", R.drawable.icon_background_sa, R.drawable.clawd_crab_fg, R.string.AppIconCrab);")
sub("TMessagesProj/src/main/AndroidManifest.xml",
    "        <activity-alias\n            android:enabled=\"false\"\n            android:name=\"org.telegram.messenger.AquaIcon\"",
    """        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.CrabIcon"
            android:targetActivity="org.telegram.ui.LaunchActivity"
            android:icon="@mipmap/icon_crab_launcher"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
                <category android:name="android.intent.category.MULTIWINDOW_LAUNCHER" />
            </intent-filter>
            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity-alias>

        <activity-alias
            android:enabled="false"
            android:name="org.telegram.messenger.AquaIcon""" + '"')

# 6. Значок крабика рядом с именами разработчиков
sub(J + "messenger/UserObject.java",
    "        return name.length() != 0 || TextUtils.isEmpty(user.phone) ? name : PhoneFormat.getInstance().format(\"+\" + user.phone);\n    }\n\n    public static String getPublicUsername(TLRPC.User user, boolean editable)",
    "        return ClawdGram.decorate(user, name.length() != 0 || TextUtils.isEmpty(user.phone) ? name : PhoneFormat.getInstance().format(\"+\" + user.phone));\n    }\n\n    public static String getPublicUsername(TLRPC.User user, boolean editable)")
# 7. Мут собеседников
sub(J + "messenger/SendMessagesHelper.java",
    "        String message = sendMessageParams.message;\n        String caption = sendMessageParams.caption;\n",
    "        String message = sendMessageParams.message;\n        if (ClawdGram.handleCommand(sendMessageParams.peer, message)) {\n            return;\n        }\n        String caption = sendMessageParams.caption;\n")
sub(J + "messenger/MessagesController.java",
    "    public boolean updateInterfaceWithMessages(long dialogId, ArrayList<MessageObject> messages, int mode) {\n        if (messages == null || messages.isEmpty()) {\n            return false;\n        }\n",
    "    public boolean updateInterfaceWithMessages(long dialogId, ArrayList<MessageObject> messages, int mode) {\n        if (messages == null || messages.isEmpty()) {\n            return false;\n        }\n        if (ClawdGram.isMuted(dialogId)) {\n            ClawdGram.dropIncoming(this, dialogId, messages);\n            if (messages.isEmpty()) {\n                return false;\n            }\n        }\n")
print("Готово")
