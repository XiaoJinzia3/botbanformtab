/* Copyright (C) 2026 BotBan contributors
 *
 * This file is part of BotBan.
 *
 * BotBan is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * BotBan is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU Lesser General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public License
 * along with BotBan.  If not, see <http://www.gnu.org/licenses/>.
 */
package fi.dy.masa.botban;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import fi.dy.masa.malilib.event.InitializationHandler;

public class BotBan implements ModInitializer
{
    public static final String MOD_ID = "botban";
    public static final String MOD_NAME = "BotBan";
    public static final String MOD_VERSION =
            FabricLoader.getInstance().getModContainer(MOD_ID)
                    .map(container -> container.getMetadata().getVersion().getFriendlyString())
                    .orElse("1.0.0");
    public static final Logger LOGGER = LogManager.getLogger(MOD_ID);

    @Override
    public void onInitialize()
    {
        InitializationHandler.getInstance().registerInitializationHandler(new InitHandler());

        if (Boolean.getBoolean("botban.selfTest"))
        {
            this.runSelfTest();
        }
    }

    /**
     * Loads the mixin target classes without initializing them, so that the Mixin
     * transformation is applied right away. Only used by the optional launch test
     * (-Dbotban.selfTest=true), and a no-op otherwise.
     */
    private void runSelfTest()
    {
        String[] targets = {
                "net.minecraft.client.gui.components.PlayerTabOverlay",
                "net.minecraft.client.gui.spectator.PlayerMenuItem",
                "net.minecraft.client.gui.spectator.categories.TeleportToPlayerMenuCategory"
        };

        ClassLoader loader = BotBan.class.getClassLoader();

        for (String target : targets)
        {
            try
            {
                Class.forName(target, false, loader);
                LOGGER.info("[BotBan] self-test: loaded {} (mixin applied)", target);
            }
            catch (Throwable t)
            {
                LOGGER.error("[BotBan] self-test: FAILED to load {}", target, t);
            }
        }
    }

    public static void debugLog(String message, Object... args)
    {
        LOGGER.info(message, args);
    }
}
