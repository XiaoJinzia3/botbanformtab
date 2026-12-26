/* Copyright (C) 2026 BotBan contributors
 *
 * This file is part of BotBan.
 *
 * BotBan is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */
package fi.dy.masa.botban.util;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import net.minecraft.client.multiplayer.PlayerInfo;

/**
 * Builds the visible tab list the same way vanilla does, but drops bot entries
 * <b>before</b> the 80 entry cap is applied.
 * <p>
 * Vanilla sorts the listed players and then keeps only the first 80. Filtering
 * afterwards (at the return of {@code getPlayerInfos()}) cannot bring back a
 * player that was already cut off by the cap, so the filter has to run first.
 */
public final class TabListBuilder
{
    /** Vanilla's hard coded cap in {@code PlayerTabOverlay#getPlayerInfos()}. */
    public static final int VANILLA_LIMIT = 80;

    private TabListBuilder()
    {
    }

    public static List<PlayerInfo> buildVisibleList(Collection<PlayerInfo> listed,
                                                    Comparator<PlayerInfo> comparator)
    {
        return buildVisibleList(listed, comparator, VANILLA_LIMIT);
    }

    public static List<PlayerInfo> buildVisibleList(Collection<PlayerInfo> listed,
                                                    Comparator<PlayerInfo> comparator,
                                                    int limit)
    {
        return listed.stream()
                .filter(info -> info == null || PlayerFilter.isBot(info.getProfile()) == false)
                .sorted(comparator)
                .limit(limit)
                .toList();
    }

    public static List<String> hiddenBotNames(Collection<PlayerInfo> listed)
    {
        List<String> names = new ArrayList<>();

        for (PlayerInfo info : listed)
        {
            if (info != null && PlayerFilter.isBot(info.getProfile()))
            {
                names.add(info.getProfile().name());
            }
        }

        return names;
    }
}
