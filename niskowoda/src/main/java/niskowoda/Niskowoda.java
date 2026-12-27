package niskowoda;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import niskowoda.block.ModBlocks;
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
