import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import com.mojang.authlib.GameProfile;
import net.minecraft.client.multiplayer.PlayerInfo;

/**
 * Offline checks, run on a plain JVM with the Minecraft client jar and MaLiLib
 * on the classpath (no game instance).
 * <p>
 * 1) prefix matching for plain player names
 * 2) the tab list cap: with 80 bots and 10 normal players, vanilla's cap-first
 *    order shows no normal player at all, while the filter-first order used by
 *    BotBan shows all 10.
 */
public class FilterCheck
{
    public static void main(String[] args) throws Exception
    {
        net.minecraft.SharedConstants.tryDetectVersion();
        net.minecraft.server.Bootstrap.bootStrap();

        List<String> prefixes = fi.dy.masa.botban.config.Configs.Generic.BOT_PREFIXES.getStrings();
        boolean ignoreCase = fi.dy.masa.botban.config.Configs.Generic.IGNORE_CASE.getBooleanValue();
        System.out.println("prefixes=" + prefixes + " ignoreCase=" + ignoreCase);

        String[] names = { "Steve", "Alex", "Notch", "Dev", "bot_1", "Bot_2", "bot_bk_x", "bot_sl_01", "", "Robot123", "MyBot" };

        for (String name : names)
        {
            System.out.println(String.format("%-12s -> %s", name, fi.dy.masa.botban.util.PlayerFilter.isBotName(name)));
        }

        System.out.println("null -> " + fi.dy.masa.botban.util.PlayerFilter.isBotName(null));

        // --- tab cap scenario -------------------------------------------------
        List<PlayerInfo> listed = new ArrayList<>();

        for (int i = 0; i < 80; i++)
        {
            listed.add(new PlayerInfo(new GameProfile(UUID.randomUUID(), String.format("bot_%02d", i)), false));
        }

        for (int i = 0; i < 10; i++)
        {
            listed.add(new PlayerInfo(new GameProfile(UUID.randomUUID(), String.format("zzzPlayer%d", i)), false));
        }

        // "bot_.." sorts before "zzzPlayer..", so vanilla's limit(80) keeps only bots
        Comparator<PlayerInfo> byName = Comparator.comparing(info -> info.getProfile().name());

        List<PlayerInfo> vanilla = listed.stream().sorted(byName).limit(80).toList();
        List<PlayerInfo> botban = fi.dy.masa.botban.util.TabListBuilder.buildVisibleList(listed, byName);

        long vanillaNormal = vanilla.stream().filter(info -> !fi.dy.masa.botban.util.PlayerFilter.isBot(info.getProfile())).count();
        long botbanNormal = botban.stream().filter(info -> !fi.dy.masa.botban.util.PlayerFilter.isBot(info.getProfile())).count();

        System.out.println("tab scenario: listed=" + listed.size() + " bots=80 normal=10");
        System.out.println("  vanilla cap-first  : visible=" + vanilla.size() + " normalVisible=" + vanillaNormal + " (expected 80 / 0)");
        System.out.println("  botban filter-first: visible=" + botban.size() + " normalVisible=" + botbanNormal + " (expected 10 / 10)");
    }
}
