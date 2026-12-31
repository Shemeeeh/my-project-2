package niskowoda;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.commands.Commands;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.commands.CommandPermissionLevels;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;
import niskowoda.block.ModBlocks;
import niskowoda.match.DevCommands;
import niskowoda.match.Game;
import niskowoda.net.Net;
import niskowoda.world.ArenaBiomes;
import niskowoda.world.ArenaGenerator;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class Niskowoda implements ModInitializer {
	public static final String ID = "niskowoda";
	public static final Logger LOG = LoggerFactory.getLogger(ID);

	public static Identifier id(String path) { return Identifier.fromNamespaceAndPath(ID, path); }

	@Override public void onInitialize() {
		ModBlocks.init();
		Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, id("blocks"), FabricCreativeModeTab.builder().title(Component.translatable("itemGroup.niskowoda")).icon(() -> new ItemStack(ModBlocks.ALL.get("bell_fallen"))).displayItems((q, out) -> ModBlocks.ALL.values().forEach(out::accept)).build());
		CommandRegistrationCallback.EVENT.register((d, registry, env) -> d.register(Commands.literal("nk").requires(Commands.hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS)).then(Commands.argument("command", StringArgumentType.greedyString()).executes(c -> {
			if (Game.current == null) return 0;
			try { DevCommands.run(Game.current, c.getSource().getPlayerOrException(), StringArgumentType.getString(c, "command")); return 1; } catch (RuntimeException e) { c.getSource().sendFailure(Component.translatable("niskowoda.command.wrong")); return 0; }
		}))));
		Registry.register(BuiltInRegistries.CHUNK_GENERATOR, id("arena"), ArenaGenerator.CODEC);
		Registry.register(BuiltInRegistries.BIOME_SOURCE, id("arena"), ArenaBiomes.CODEC);
		PayloadTypeRegistry.clientboundPlay().registerLarge(Net.Down.TYPE, Net.Down.CODEC, 1 << 20);
		PayloadTypeRegistry.serverboundPlay().register(Net.Up.TYPE, Net.Up.CODEC);
		ServerPlayNetworking.registerGlobalReceiver(Net.Up.TYPE, (p, c) -> { if (Game.current != null) Game.current.receive(c.player(), p.data()); });
		ServerLifecycleEvents.SERVER_STARTED.register(Game::onServerStart);
		ServerLifecycleEvents.SERVER_STOPPING.register(s -> Game.onServerStop());
		ServerTickEvents.END_SERVER_TICK.register(s -> { if (Game.current != null) Game.current.tick(); });
		ServerPlayConnectionEvents.JOIN.register((h, s, server) -> { if (Game.current != null) Game.current.join(h.player); });
		ServerPlayConnectionEvents.DISCONNECT.register((h, server) -> { if (Game.current != null) Game.current.leave(h.player); });
	}
}
