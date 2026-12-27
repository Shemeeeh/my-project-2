package niskowoda.match;

import java.util.Arrays;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.util.Mth;
import niskowoda.core.Unit;
import niskowoda.hero.Hero;
import niskowoda.net.Net;

/** Sends only what changed about each unit. Client counterpart: niskowoda.client.world.Units. */
final class UnitSync {
	static final int POS = 1, ROT = 2, HP = 4, ACTION = 8, STATE = 16, AUX = 32, META = 64;

	private static final class Last { int x, y, z, seq, state, flags; byte yaw, pitch; float hp, shield, max, scale; String model; int team; float[] aux = new float[6]; int level; }

	private final Map<Unit, Last> last = new IdentityHashMap<>();

	void removed(Unit u, FriendlyByteBuf bus) { if (last.remove(u) != null) { bus.writeByte(Net.UNIT_REMOVE); bus.writeVarInt(u.id); } }

	static int state(Unit u) {
		int s = u.status.bits() | (u.onGround ? 1 << 29 : 0) | (u.dead ? 1 << 30 : 0);
		if (u instanceof Hero h) { if (h.seenUntil > h.match.tick) s |= 1 << 28; if (h.forced()) s |= 1 << 27; if (h.player != null) s |= 1 << 26; }
		return s;
	}

	void write(List<Unit> units, FriendlyByteBuf b, boolean full) {
		int countAt = b.writerIndex(); b.writeShort(0); int n = 0;
		for (Unit u : units) {
			Last l = last.get(u); boolean isNew = l == null;
			if (isNew) { if (full) continue; last.put(u, l = new Last()); }
			int x = (int) Math.round(u.pos.x * 64), y = (int) Math.round(u.pos.y * 64), z = (int) Math.round(u.pos.z * 64);
			byte yaw = Mth.packDegrees(u.yaw), pitch = Mth.packDegrees(u.pitch); int state = state(u); float shield = u.shieldTotal(); int level = u instanceof Hero h ? h.level : 0;
			int m = full || isNew ? 127 : 0;
			if (x != l.x || y != l.y || z != l.z) m |= POS;
			if (yaw != l.yaw || pitch != l.pitch) m |= ROT;
			if (Math.abs(u.hp - l.hp) >= 0.5f || (u.hp <= 0) != (l.hp <= 0) || Math.abs(shield - l.shield) >= 0.5f || u.maxHp != l.max) m |= HP;
			if (u.actionSeq != l.seq) m |= ACTION;
			if (state != l.state) m |= STATE;
			if (u.flags != l.flags || !Arrays.equals(u.aux, l.aux)) m |= AUX;
			if (!u.model.equals(l.model) || u.scale != l.scale || u.team.ordinal() != l.team || level != l.level) m |= META;
			if (m == 0) continue;
			n++; b.writeVarInt(u.id); b.writeByte(m);
			if ((m & META) != 0) { b.writeByte(u.kind.ordinal()); b.writeByte(u.team.ordinal()); b.writeUtf(u.model); b.writeFloat(u.scale); b.writeFloat(u.width); b.writeFloat(u.height); b.writeUtf(u instanceof Hero h ? h.name : ""); b.writeByte(level); b.writeByte(u.variant); }
			if ((m & POS) != 0) { b.writeShort(x); b.writeShort(y); b.writeShort(z); }
			if ((m & ROT) != 0) { b.writeByte(yaw); b.writeByte(pitch); }
			if ((m & HP) != 0) { b.writeFloat(u.hp); b.writeFloat(u.maxHp); b.writeFloat(shield); }
			if ((m & ACTION) != 0) { b.writeUtf(u.action); b.writeFloat(u.actionSpeed); b.writeByte(full ? 1 : 0); }
			if ((m & STATE) != 0) b.writeInt(state);
			if ((m & AUX) != 0) { b.writeInt(u.flags); int am = 0; for (int i = 0; i < 6; i++) if (u.aux[i] != 0) am |= 1 << i; b.writeByte(am); for (int i = 0; i < 6; i++) if ((am >> i & 1) != 0) b.writeFloat(u.aux[i]); }
			if (full) continue;
			l.x = x; l.y = y; l.z = z; l.yaw = yaw; l.pitch = pitch; l.hp = u.hp; l.shield = shield; l.max = u.maxHp; l.seq = u.actionSeq; l.state = state; l.flags = u.flags; l.aux = u.aux.clone(); l.model = u.model; l.scale = u.scale; l.team = u.team.ordinal(); l.level = level;
		}
		b.setShort(countAt, n);
	}
}
