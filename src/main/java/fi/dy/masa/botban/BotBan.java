/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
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
