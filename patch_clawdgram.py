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
# 5. Пункт в настройках (используем неиспользуемую строку stickersRow)
PA = J + "ui/ProfileActivity.java"
sub(PA, "//                stickersRow = rowCount++;", "                stickersRow = rowCount++;")
sub(PA, "presentFragment(new StickersActivity(MediaDataController.TYPE_IMAGE, null));",
    "ClawdGram.setGhost(!ClawdGram.ghost());\n                if (listAdapter != null) {\n                    listAdapter.notifyDataSetChanged();\n                }")
sub(PA, "textCell.setTextAndIcon(LocaleController.getString(R.string.StickersName), R.drawable.msg2_sticker, true);",
    "textCell.setTextAndIcon(\"ClawdGram: режим призрака — \" + (ClawdGram.ghost() ? \"ВКЛ\" : \"выкл\"), R.drawable.msg2_help, true);")
if "import org.telegram.messenger.ClawdGram;" not in open(PA, encoding="utf-8").read():
    sub(PA, "import org.telegram.messenger.AndroidUtilities;", "import org.telegram.messenger.AndroidUtilities;\nimport org.telegram.messenger.ClawdGram;")
# 6. Значок крабика рядом с именами разработчиков
sub(J + "messenger/UserObject.java",
    "        return name.length() != 0 || TextUtils.isEmpty(user.phone) ? name : PhoneFormat.getInstance().format(\"+\" + user.phone);\n    }\n\n    public static String getPublicUsername(TLRPC.User user, boolean editable)",
    "        return ClawdGram.decorate(user.id, name.length() != 0 || TextUtils.isEmpty(user.phone) ? name : PhoneFormat.getInstance().format(\"+\" + user.phone));\n    }\n\n    public static String getPublicUsername(TLRPC.User user, boolean editable)")
print("Готово")
