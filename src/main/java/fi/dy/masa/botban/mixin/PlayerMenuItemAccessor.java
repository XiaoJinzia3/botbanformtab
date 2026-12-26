/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban.mixin;

import net.minecraft.client.gui.spectator.PlayerMenuItem;
import net.minecraft.client.multiplayer.PlayerInfo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(PlayerMenuItem.class)
public interface PlayerMenuItemAccessor
{
    @Accessor("playerInfo")
    PlayerInfo botban$getPlayerInfo();
}
