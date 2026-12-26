/* Copyright (C) 2026 BotBan contributors
 *
 * This file is part of BotBan.
 *
 * BotBan is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */
package fi.dy.masa.botban.config;

import java.nio.file.Files;
import java.nio.file.Path;
import com.google.common.collect.ImmutableList;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import fi.dy.masa.malilib.config.ConfigUtils;
import fi.dy.masa.malilib.config.IConfigBase;
import fi.dy.masa.malilib.config.IConfigHandler;
import fi.dy.masa.malilib.config.options.ConfigBoolean;
import fi.dy.masa.malilib.config.options.ConfigStringList;
import fi.dy.masa.malilib.util.FileUtils;
import fi.dy.masa.malilib.util.data.json.JsonUtils;
import fi.dy.masa.botban.BotBan;

public class Configs implements IConfigHandler
{
    private static final String CONFIG_FILE_NAME = BotBan.MOD_ID + ".json";
    private static final String GENERIC_KEY = "Generic";
    private static final String GENERIC_PREFIX = BotBan.MOD_ID + ".config.generic";

    public static class Generic
    {
        public static final ConfigBoolean HIDE_TAB_LIST_BOTS = new ConfigBoolean("hideTabListBots", true)
                .apply(GENERIC_PREFIX);
        public static final ConfigBoolean HIDE_SPECTATOR_MENU_BOTS = new ConfigBoolean("hideSpectatorMenuBots", true)
                .apply(GENERIC_PREFIX);
        public static final ConfigBoolean IGNORE_CASE = new ConfigBoolean("ignoreCase", true)
                .apply(GENERIC_PREFIX);
        public static final ConfigStringList BOT_PREFIXES =
                new ConfigStringList("botPrefixes", ImmutableList.of("bot_")).apply(GENERIC_PREFIX);

        public static final ImmutableList<IConfigBase> OPTIONS = ImmutableList.of(
                HIDE_TAB_LIST_BOTS,
                HIDE_SPECTATOR_MENU_BOTS,
                IGNORE_CASE,
                BOT_PREFIXES
        );
    }

    public static void loadFromFile()
    {
        Path configFile = FileUtils.getConfigDirectory().resolve(CONFIG_FILE_NAME);

        if (Files.exists(configFile) == false || Files.isReadable(configFile) == false)
        {
            return;
        }

        JsonElement element = JsonUtils.parseJsonFile(configFile);

        if (element != null && element.isJsonObject())
        {
            JsonObject root = element.getAsJsonObject();
            ConfigUtils.readConfigBase(root, GENERIC_KEY, Generic.OPTIONS);
        }
    }

    public static void saveToFile()
    {
        Path dir = FileUtils.getConfigDirectory();

        if (Files.exists(dir) == false)
        {
            FileUtils.createDirectoriesIfMissing(dir);
        }

        if (Files.isDirectory(dir) == false)
        {
            return;
        }

        JsonObject root = new JsonObject();
        ConfigUtils.writeConfigBase(root, GENERIC_KEY, Generic.OPTIONS);
        JsonUtils.writeJsonToFile(root, dir.resolve(CONFIG_FILE_NAME));
    }

    @Override
    public void load()
    {
        loadFromFile();
    }

    @Override
    public void save()
    {
        saveToFile();
    }
}
