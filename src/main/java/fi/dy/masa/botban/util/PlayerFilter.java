/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban.util;

import java.util.List;
import com.mojang.authlib.GameProfile;
import fi.dy.masa.botban.config.Configs;

public class PlayerFilter
{
    /**
     * Returns true if the given player name matches any of the configured bot name prefixes.
     * An empty prefix list, or an empty/null prefix entry, never matches anything.
     */
    public static boolean isBotName(String name)
    {
        if (name == null || name.isEmpty())
        {
            return false;
        }

        List<String> prefixes = Configs.Generic.BOT_PREFIXES.getStrings();
        boolean ignoreCase = Configs.Generic.IGNORE_CASE.getBooleanValue();

        for (String prefix : prefixes)
        {
            if (prefix == null || prefix.isEmpty())
            {
                continue;
            }

            if (ignoreCase)
            {
                if (name.regionMatches(true, 0, prefix, 0, prefix.length()))
                {
                    return true;
                }
            }
            else if (name.startsWith(prefix))
            {
                return true;
            }
        }

        return false;
    }

    public static boolean isBot(GameProfile profile)
    {
        // GameProfile is a record in authlib 9/10, so the name accessor is name()
        return profile != null && isBotName(profile.name());
    }
}
