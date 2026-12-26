/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban;

import fi.dy.masa.malilib.config.ConfigManager;
import fi.dy.masa.malilib.interfaces.IInitializationHandler;
import fi.dy.masa.malilib.registry.Registry;
import fi.dy.masa.malilib.util.data.ModInfo;
import fi.dy.masa.botban.config.Configs;
import fi.dy.masa.botban.gui.GuiConfigs;

public class InitHandler implements IInitializationHandler
{
    @Override
    public void registerModHandlers()
    {
        ConfigManager.getInstance().registerConfigHandler(BotBan.MOD_ID, new Configs());

        Registry.CONFIG_SCREEN.registerConfigScreenFactory(
                new ModInfo(BotBan.MOD_ID, BotBan.MOD_NAME, GuiConfigs::new));
    }
}
