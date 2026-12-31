package niskowoda.client.input;

import java.util.function.Consumer;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.level.ClipContext;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.CameraRig;
import niskowoda.client.world.World;
import niskowoda.hero.Input;
import niskowoda.net.Net;

/** Reads keys once a tick and tells the server. */
public final class Controls {
	private Controls() {}

	/** Forced buttons for test scripts. */
	public static int scripted; public static float scriptForward, scriptLeft; public static boolean scriptMove;
	private static int pressedBits;

	public static void send(Consumer<FriendlyByteBuf> w) { if (!ClientPlayNetworking.canSend(Net.Up.TYPE)) return; FriendlyByteBuf b = Net.buf(); w.accept(b); ClientPlayNetworking.send(new Net.Up(Net.bytes(b))); }
	public static void send(int code) { send(b -> b.writeByte(code)); }
	public static void dev(String cmd) { send(b -> { b.writeByte(Net.C_DEV); b.writeUtf(cmd); }); }

	private static final int[] TAP_BITS = {Input.PRIMARY, Input.SECONDARY, Input.JUMP, Input.A1, Input.A2, Input.A3, Input.ULT, Input.DODGE, Input.RELOAD, Input.ITEM1, Input.ITEM2};
	/** Buttons pressed since the last tick, also those already released: with few frames per second a short tap fits between two ticks. */
	private static int taps(Minecraft mc) {
		var o = mc.options; net.minecraft.client.KeyMapping[] k = {o.keyAttack, o.keyUse, o.keyJump, Keys.A1, Keys.A2, Keys.A3, Keys.ULT, Keys.DODGE, Keys.RELOAD, Keys.ITEM1, Keys.ITEM2}; int b = 0;
		for (int i = 0; i < k.length; i++) while (k[i].consumeClick()) b |= TAP_BITS[i];
		return mc.gui.screen() != null ? 0 : mc.mouseHandler.isMouseGrabbed() ? b : b & ~(Input.PRIMARY | Input.SECONDARY);
	}

	/** Buttons held right now. */
	public static int bits() {
		Minecraft mc = Minecraft.getInstance(); int b = scripted; if (mc.gui.screen() != null) return b; var o = mc.options; boolean mouse = mc.mouseHandler.isMouseGrabbed();
		if (mouse && o.keyAttack.isDown()) b |= Input.PRIMARY; if (mouse && o.keyUse.isDown()) b |= Input.SECONDARY; if (Keys.A1.isDown()) b |= Input.A1; if (Keys.A2.isDown()) b |= Input.A2; if (Keys.A3.isDown()) b |= Input.A3; if (Keys.ULT.isDown()) b |= Input.ULT; if (Keys.DODGE.isDown()) b |= Input.DODGE; if (Keys.RELOAD.isDown()) b |= Input.RELOAD; if (Keys.ITEM1.isDown()) b |= Input.ITEM1; if (Keys.ITEM2.isDown()) b |= Input.ITEM2; if (o.keyJump.isDown()) b |= Input.JUMP; if (Keys.CROUCH.isDown()) b |= Input.SNEAK;
		// right mouse button cancels an ability that is being aimed
		if (World.aiming >= 0 && (b & Input.SECONDARY) != 0) b |= Input.CANCEL; return b;
	}

	public static void tick(Minecraft mc) {
		LocalPlayer p = mc.player; if (p == null || !World.arena) return;
		if (World.joined) { while (Keys.SHOP.consumeClick()) Screens.shop(); while (Keys.SHOULDER.consumeClick()) CameraRig.side = -CameraRig.side; while (Keys.PING.consumeClick()) ping(mc, p); while (Keys.EMOTE.consumeClick()) send(Net.C_EMOTE); while (Keys.HELP.consumeClick()) Screens.help(); while (Keys.MAP.consumeClick()) Screens.bigMap = !Screens.bigMap; }
		int taps = taps(mc); if (!World.playing()) return; var in = p.input.keyPresses; float f = scriptMove ? scriptForward : mc.gui.screen() != null ? 0 : (in.forward() ? 1 : 0) - (in.backward() ? 1 : 0), l = scriptMove ? scriptLeft : mc.gui.screen() != null ? 0 : (in.left() ? 1 : 0) - (in.right() ? 1 : 0); int bits = bits() | taps; if (World.aiming >= 0 && (taps & Input.SECONDARY) != 0) bits |= Input.CANCEL; int sent = bits; Vec3 cam = CameraRig.aimFrom(p);
		send(b -> { b.writeByte(Net.C_INPUT); b.writeShort(sent); b.writeByte(Math.round(f * 127)); b.writeByte(Math.round(l * 127)); b.writeFloat(p.getYRot()); b.writeFloat(p.getXRot()); Net.vec(b, cam); });
	}

	private static void ping(Minecraft mc, LocalPlayer p) { Vec3 a = mc.gameRenderer.mainCamera().position(), d = Vec3.directionFromRotation(p.getXRot(), p.getYRot()); HitResult h = mc.level.clip(new ClipContext(a.add(d.scale(3)), a.add(d.scale(110)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p)); if (h.getType() != HitResult.Type.MISS) send(b -> { b.writeByte(Net.C_PING); Net.vec(b, h.getLocation()); b.writeByte(0); }); }
}
