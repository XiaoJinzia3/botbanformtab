/* Copyright (C) 2026 BotBan contributors
 *
 * This file is part of BotBan.
 *
 * BotBan is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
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
