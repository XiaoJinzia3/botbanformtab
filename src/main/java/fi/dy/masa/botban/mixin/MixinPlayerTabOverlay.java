/* Copyright (c) 2026 XiaoJinzia3
 *
 * This file is part of BotBan, licensed under the MIT License.
 * See the LICENSE file in the project root for details.
 */
package fi.dy.masa.botban.mixin;

import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.client.multiplayer.PlayerInfo;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import fi.dy.masa.botban.BotBan;
import fi.dy.masa.botban.config.Configs;
import fi.dy.masa.botban.util.TabListBuilder;

/**
 * Rebuilds the tab list data source without bot players.
 * <p>
 * Vanilla {@code PlayerTabOverlay#getPlayerInfos()} sorts the listed players and
 * then keeps only the first 80. Filtering the return value (at RETURN) cannot
 * bring back players that were already dropped by that cap, so the whole method
 * is replaced at HEAD: filter first, then sort, then apply the same 80 cap.
 */
@Mixin(net.minecraft.client.gui.components.PlayerTabOverlay.class)
public abstract class MixinPlayerTabOverlay
{
    @Shadow @Final private static Comparator<PlayerInfo> PLAYER_COMPARATOR;

    private static long botban$lastDebugLog;
    private static String botban$lastDebugSignature = "";

    @Inject(method = "getPlayerInfos", at = @At("HEAD"), cancellable = true)
    private void botban$hideBotPlayers(CallbackInfoReturnable<List<PlayerInfo>> cir)
    {
        if (Configs.Generic.HIDE_TAB_LIST_BOTS.getBooleanValue() == false)
        {
            return;
        }

        Minecraft mc = Minecraft.getInstance();
        ClientPacketListener connection = mc.getConnection();

        if (connection == null)
        {
            // Not in a world: let vanilla handle it
            return;
        }

        Collection<PlayerInfo> listed = connection.getListedOnlinePlayers();
        List<PlayerInfo> visible = TabListBuilder.buildVisibleList(listed, PLAYER_COMPARATOR);

        long now = System.currentTimeMillis();

        if (now - botban$lastDebugLog > 1000L)
        {
            botban$lastDebugLog = now;
            List<String> hidden = TabListBuilder.hiddenBotNames(listed);
            String signature = listed.size() + "/" + visible.size() + "/" + hidden;

            if (signature.equals(botban$lastDebugSignature) == false)
            {
                botban$lastDebugSignature = signature;
                BotBan.LOGGER.info("[BotBan] tab listed={} visible={} hiddenBots={} prefixes={} : {}",
                        listed.size(), visible.size(), hidden.size(),
                        Configs.Generic.BOT_PREFIXES.getStrings(), hidden);
            }
        }

        cir.setReturnValue(visible);
    }
}
