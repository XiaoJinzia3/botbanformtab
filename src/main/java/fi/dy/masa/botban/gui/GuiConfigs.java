/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban.gui;

import java.util.List;
import fi.dy.masa.malilib.gui.GuiConfigsBase;
import fi.dy.masa.botban.BotBan;
import fi.dy.masa.botban.config.Configs;

public class GuiConfigs extends GuiConfigsBase
{
    public GuiConfigs()
    {
        super(10, 50, BotBan.MOD_ID, null, "botban.gui.title.configs");
    }

    @Override
    public List<ConfigOptionWrapper> getConfigs()
    {
        return ConfigOptionWrapper.createFor(Configs.Generic.OPTIONS);
    }

    @Override
    protected void onSettingsChanged()
    {
        super.onSettingsChanged();

        // Persist immediately, so a change survives without having to quit the game
        Configs.saveToFile();
    }
}
