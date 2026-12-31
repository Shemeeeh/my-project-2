package niskowoda.client;

import java.util.List;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.fabricmc.fabric.api.resource.v1.ResourceLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import niskowoda.Niskowoda;
import niskowoda.client.dev.Script;
import niskowoda.client.fx.CommonLooks;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.Soundscape;
import niskowoda.client.fx.StatusFx;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hero.HeroClients;
import niskowoda.client.hud.Hud;
import niskowoda.client.input.Controls;
import niskowoda.client.input.Keys;
import niskowoda.client.input.Motion;
import niskowoda.client.model.Models;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.Decoder;
import niskowoda.client.world.UnitRenderer;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.net.Net;

public final class NiskowodaClient implements ClientModInitializer {
	@Override public void onInitializeClient() {
		Keys.init(); CommonLooks.register(); HeroClients.init();
		ClientPlayNetworking.registerGlobalReceiver(Net.Down.TYPE, (p, c) -> Decoder.read(p.data()));
		ClientPlayConnectionEvents.DISCONNECT.register((h, c) -> { World.disconnect(); Motion.clear(); Fx.clear(); });
		ClientTickEvents.START_CLIENT_TICK.register(mc -> { if (mc.level != null) Controls.tick(mc); Script.tick(mc); });
		ClientTickEvents.END_CLIENT_TICK.register(NiskowodaClient::tick);
		LevelRenderEvents.COLLECT_SUBMITS.register(c -> UnitRenderer.render(c.submitNodeCollector(), c.poseStack(), Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false)));
		ResourceLoader.get(PackType.CLIENT_RESOURCES).registerReloadListener(Niskowoda.id("models"), (ResourceManagerReloadListener) m -> { Models.clear(); Mat.clear(); });
		for (Identifier e : List.of(VanillaHudElements.CROSSHAIR, VanillaHudElements.HOTBAR, VanillaHudElements.HEALTH_BAR, VanillaHudElements.ARMOR_BAR, VanillaHudElements.FOOD_BAR, VanillaHudElements.AIR_BAR, VanillaHudElements.INFO_BAR, VanillaHudElements.EXPERIENCE_LEVEL, VanillaHudElements.HELD_ITEM_TOOLTIP, VanillaHudElements.PLAYER_LIST)) HudElementRegistry.replaceElement(e, old -> g -> { if (!World.arena) old.extractRenderState(g); });
		HudElementRegistry.addFirst(Niskowoda.id("match"), Hud::draw);
	}

	private static void tick(Minecraft mc) {
		Soundscape.tick(mc);
		if (mc.level == null || mc.isPaused()) return; if (World.arena) { World.clientTick(); for (UnitView u : World.units.values()) niskowoda.client.fx.Faults.run("hero " + u.model, () -> { StatusFx.tick(u); HeroClient h = u.client(); if (h != null && !u.dead()) h.tick(u); }); CommonLooks.tick(); Fx.tick(); } Screens.tick(mc);
	}
}
