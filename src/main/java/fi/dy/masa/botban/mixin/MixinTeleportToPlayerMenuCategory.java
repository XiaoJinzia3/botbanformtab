/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban.mixin;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.spectator.PlayerMenuItem;
import net.minecraft.client.gui.spectator.SpectatorMenuItem;
import net.minecraft.client.multiplayer.PlayerInfo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import fi.dy.masa.botban.config.Configs;
import fi.dy.masa.botban.util.PlayerFilter;

/**
 * Removes bot players from the spectator (middle click) menu.
 * <p>
 * The "Teleport to player" category builds one {@link PlayerMenuItem} per listed
 * player. {@code SpectatorMenu#getItem(int)} asks {@code category.getItems()} for the
 * current page every time it is called, so filtering the returned list removes the
 * bot entries from the menu and lets vanilla re-flow the remaining slots and pages.
 * <p>
 * The same category is also used for the team member sub-menu, so bots are filtered
 * there as well.
 */
@Mixin(net.minecraft.client.gui.spectator.categories.TeleportToPlayerMenuCategory.class)
public abstract class MixinTeleportToPlayerMenuCategory
{
    @Inject(method = "getItems", at = @At("RETURN"), cancellable = true)
    private void botban$hideBotPlayers(CallbackInfoReturnable<List<SpectatorMenuItem>> cir)
    {
        if (Configs.Generic.HIDE_SPECTATOR_MENU_BOTS.getBooleanValue() == false)
        {
            return;
        }

        List<SpectatorMenuItem> original = cir.getReturnValue();

        if (original == null || original.isEmpty())
        {
            return;
        }

        List<SpectatorMenuItem> filtered = null;

        for (int i = 0; i < original.size(); ++i)
        {
            SpectatorMenuItem item = original.get(i);
            boolean isBot = false;

            if (item instanceof PlayerMenuItem)
            {
                PlayerInfo info = ((PlayerMenuItemAccessor) item).botban$getPlayerInfo();
                isBot = info != null && PlayerFilter.isBot(info.getProfile());
            }

            if (isBot)
            {
                if (filtered == null)
                {
                    filtered = new ArrayList<>(original.size());
                    filtered.addAll(original.subList(0, i));
                }
            }
            else if (filtered != null)
            {
                filtered.add(item);
            }
        }

        if (filtered != null)
        {
            cir.setReturnValue(filtered);
        }
    }
}
