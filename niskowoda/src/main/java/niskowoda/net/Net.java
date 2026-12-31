package niskowoda.net;

import io.netty.buffer.Unpooled;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import niskowoda.hero.Hero;

/**
 * Wire format. There is one payload per direction; inside it is a list of messages, each a byte code and its data.
 * The server collects everything of one tick and sends it as one packet, so order is always kept.
 */
public final class Net {
	// server to client
	public static final int UNITS = 1, UNIT_REMOVE = 2, PROJECTILE = 3, PROJECTILE_END = 4, ZONE = 5, ZONE_END = 6, FX = 7, DAMAGE = 8, KILL = 9, MATCH = 10,
		SELF = 11, FORCE = 12, PATH = 13, LOBBY = 14, SCORE = 15, FACE = 16, ITEMS = 17, EVENT = 18, RESULT = 19, RESET = 20, JOIN = 21, PING = 22, DEV = 23;
	// client to server
	public static final int C_INPUT = 1, C_PICK = 2, C_TEAM = 3, C_START = 4, C_BUY = 5, C_SELL = 6, C_PING = 7, C_EMOTE = 8, C_LEVEL = 9, C_DEV = 10, C_AGAIN = 11, C_READY = 12;

	public static final int FORCE_ADD = 0, FORCE_SET = 1, FORCE_STOP = 2, FORCE_ATTACH = 3, FORCE_FLY = 4;

	public record Down(byte[] data) implements CustomPacketPayload {
		public static final Type<Down> TYPE = new Type<>(Identifier.fromNamespaceAndPath("niskowoda", "d"));
		public static final StreamCodec<FriendlyByteBuf, Down> CODEC = StreamCodec.of((b, p) -> b.writeByteArray(p.data), b -> new Down(b.readByteArray(1 << 20)));
		@Override public Type<Down> type() { return TYPE; }
	}

	public record Up(byte[] data) implements CustomPacketPayload {
		public static final Type<Up> TYPE = new Type<>(Identifier.fromNamespaceAndPath("niskowoda", "u"));
		public static final StreamCodec<FriendlyByteBuf, Up> CODEC = StreamCodec.of((b, p) -> b.writeByteArray(p.data), b -> new Up(b.readByteArray(4096)));
		@Override public Type<Up> type() { return TYPE; }
	}

	private Net() {}

	public static FriendlyByteBuf buf() { return new FriendlyByteBuf(Unpooled.buffer(256)); }

	public static byte[] bytes(FriendlyByteBuf b) { byte[] a = new byte[b.readableBytes()]; b.getBytes(b.readerIndex(), a); return a; }

	public static void send(ServerPlayer p, FriendlyByteBuf b) { if (p != null && p.connection != null && b.readableBytes() > 0 && ServerPlayNetworking.canSend(p, Down.TYPE)) ServerPlayNetworking.send(p, new Down(bytes(b))); }

	/** Sends one message at once, outside the tick packet. Only for things that do not depend on units. */
	public static void sendNow(ServerPlayer p, Consumer<FriendlyByteBuf> w) { FriendlyByteBuf b = buf(); w.accept(b); send(p, b); }

	public static void vec(FriendlyByteBuf b, Vec3 v) { b.writeFloat((float) v.x); b.writeFloat((float) v.y); b.writeFloat((float) v.z); }

	public static Vec3 vec(FriendlyByteBuf b) { return new Vec3(b.readFloat(), b.readFloat(), b.readFloat()); }

	// --- movement of a human hero ---

	public static void force(Hero h, int kind, int id, Vec3 v) { h.match.mail(h, b -> { b.writeByte(FORCE); b.writeByte(kind); b.writeVarInt(id); vec(b, v); }); }

	public static void path(Hero h, Vec3[] p, float keep) { h.match.mail(h, b -> { b.writeByte(PATH); b.writeVarInt(p.length); for (Vec3 v : p) vec(b, v); b.writeFloat(keep); }); }

	public static void face(Hero h, float yaw) { h.match.mail(h, b -> { b.writeByte(FACE); b.writeFloat(yaw); }); }

	/** Vanilla syncs attributes to the client by itself. Walking speed is attribute * 43.17 blocks per second. */
	public static void movement(Hero h, float speed, float jumpPower, float gravityMul, float airControl) {
		set(h.player, Attributes.MOVEMENT_SPEED, speed / 43.17);
		set(h.player, Attributes.JUMP_STRENGTH, jumpPower);
		set(h.player, Attributes.GRAVITY, 0.08 * gravityMul);
		set(h.player, Attributes.STEP_HEIGHT, h.def.step);
	}

	private static void set(ServerPlayer p, net.minecraft.core.Holder<Attribute> a, double v) { AttributeInstance i = p.getAttribute(a); if (i != null && i.getBaseValue() != v) i.setBaseValue(v); }
}
