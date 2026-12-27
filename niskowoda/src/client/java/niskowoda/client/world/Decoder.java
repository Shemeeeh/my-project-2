package niskowoda.client.world;

import io.netty.buffer.Unpooled;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.input.Motion;
import niskowoda.core.Team;
import niskowoda.core.UnitKind;
import niskowoda.net.Net;

/** Turns server messages into {@link World}. Must read exactly what Match, UnitSync, Director and Game write. */
public final class Decoder {
	private Decoder() {}

	public static void read(byte[] data) {
		FriendlyByteBuf b = new FriendlyByteBuf(Unpooled.wrappedBuffer(data)); int op = 0;
		try { while (b.isReadable()) { op = b.readByte(); one(op, b); } } catch (RuntimeException e) { Niskowoda.LOG.error("Bad message {} from the server", op, e); }
	}

	private static void one(int op, FriendlyByteBuf b) {
		switch (op) {
			case Net.UNITS -> units(b);
			case Net.UNIT_REMOVE -> World.units.remove(b.readVarInt());
			case Net.PROJECTILE -> {
				int id = b.readVarInt(); ProjectileView p = World.projectiles.get(id); boolean fresh = p == null; if (fresh) { p = new ProjectileView(id); World.projectiles.put(id, p); }
				p.kind = b.readUtf(); p.owner = b.readVarInt(); Vec3 at = Net.vec(b); p.vel = Net.vec(b); p.gravity = b.readFloat(); p.drag = b.readFloat(); p.life = p.age + b.readVarInt(); p.size = b.readFloat(); p.data = b.readVarInt(); p.homing = b.readVarInt(); p.turn = b.readFloat(); if (fresh) p.prev = at; p.pos = at; if (fresh) { p.look = Looks.projectile(p.kind); p.look.start(p); }
			}
			case Net.PROJECTILE_END -> { ProjectileView p = World.projectiles.remove(b.readVarInt()); Vec3 at = Net.vec(b); int how = b.readByte(); if (p != null) { p.pos = at; p.look.end(p, at, how); } }
			case Net.ZONE -> {
				int id = b.readVarInt(); ZoneView z = World.zones.get(id); boolean fresh = z == null; if (fresh) { z = new ZoneView(id); World.zones.put(id, z); } z.kind = b.readUtf(); z.team = Team.of(b.readByte()); z.owner = b.readVarInt(); Vec3 at = Net.vec(b); z.radius = b.readFloat(); z.yaw = b.readFloat(); z.a = b.readFloat(); z.b = b.readFloat(); z.ticks = b.readVarInt(); int age = b.readVarInt(); if (fresh) { z.prev = at; z.age = age; } z.pos = at; if (fresh) { z.look = Looks.zone(z.kind); z.look.start(z); }
			}
			case Net.ZONE_END -> { ZoneView z = World.zones.get(b.readVarInt()); if (z != null && !z.ended) { z.ended = true; z.look.end(z); World.zones.remove(z.id); } }
			case Net.FX -> { FxEvent e = new FxEvent(b.readUtf(), World.unit(b.readVarInt()), Net.vec(b), Net.vec(b), b.readFloat(), b.readFloat()); Looks.fx(e); }
			case Net.DAMAGE -> damage(b);
			case Net.KILL -> { int k = b.readVarInt(), v = b.readVarInt(); int[] h = new int[b.readByte()]; for (int i = 0; i < h.length; i++) h[i] = b.readVarInt(); World.kills.add(new World.Kill(k, v, h, b.readUtf(), b.readByte(), World.tick)); if (k == World.selfId && k != 0) Looks.fx(new FxEvent("ui.kill", World.self(), Vec3.ZERO, Vec3.ZERO, 0, 0)); }
			case Net.MATCH -> match(b);
			case Net.SELF -> self(b);
			case Net.FORCE -> { int kind = b.readByte(), id = b.readVarInt(); Motion.force(kind, id, Net.vec(b)); }
			case Net.PATH -> { Vec3[] p = new Vec3[b.readVarInt()]; for (int i = 0; i < p.length; i++) p[i] = Net.vec(b); Motion.path(p, b.readFloat()); }
			case Net.FACE -> Motion.face(b.readFloat());
			case Net.LOBBY -> {
				World.arena = true; if (b.readByte() == 1) { World.lobby = false; break; } World.lobby = true; World.seat = b.readByte(); World.skill = b.readByte(); World.countdown = b.readVarInt(); World.lobbyCamera = Net.vec(b); World.lobbyLook = Net.vec(b);
				for (World.Seat s : World.seats) { s.name = b.readUtf(); s.hero = b.readUtf(); s.human = b.readBoolean(); s.ready = b.readBoolean(); }
			}
			case Net.SCORE -> {
				int n = b.readByte(); List<World.Row> l = new ArrayList<>();
				for (int i = 0; i < n; i++) { World.Row r = new World.Row(); r.id = b.readVarInt(); r.name = b.readUtf(); r.hero = b.readUtf(); r.team = Team.of(b.readByte()); r.human = b.readBoolean(); r.level = b.readByte(); r.kills = b.readShort(); r.deaths = b.readShort(); r.assists = b.readShort(); r.lastHits = b.readShort(); r.earned = b.readVarInt(); r.damage = b.readVarInt(); r.structure = b.readVarInt(); r.healing = b.readVarInt(); r.respawn = b.readShort(); r.ult = b.readBoolean(); int c = b.readByte(); for (int j = 0; j < c; j++) r.items.add(b.readUtf()); r.lane = b.readByte(); l.add(r); }
				World.score = l;
			}
			case Net.EVENT -> { World.Event e = new World.Event(b.readUtf(), Team.of(b.readByte()), b.readUtf(), World.tick); World.events.add(e); Looks.event(e); }
			case Net.RESULT -> { World.winner = Team.of(b.readByte()); World.resultTime = b.readVarInt(); }
			case Net.RESET -> { World.resetMatch(); Motion.clear(); }
			case Net.JOIN -> { World.arena = true; World.joined = true; World.lobby = false; World.selfId = b.readVarInt(); int t = b.readByte(); World.spectator = t == 2; World.team = t == 1 ? Team.B : Team.A; }
			case Net.PING -> { int by = b.readVarInt(); World.pings.add(new World.Ping(Net.vec(b), b.readByte(), by, World.tick)); Looks.fx(new FxEvent("ui.ping", World.unit(by), World.pings.getLast().at(), Vec3.ZERO, World.pings.getLast().kind(), 0)); }
			default -> throw new IllegalStateException("unknown code " + op);
		}
	}

	private static void units(FriendlyByteBuf b) {
		World.serverTick = b.readVarInt(); int n = b.readShort();
		for (int i = 0; i < n; i++) {
			int id = b.readVarInt(), m = b.readByte(); UnitView u = World.units.get(id); boolean fresh = u == null; if (fresh) { u = new UnitView(id); u.bornTick = World.tick; World.units.put(id, u); }
			if ((m & 64) != 0) { u.kind = UnitKind.values()[b.readByte()]; u.team = Team.of(b.readByte()); u.setModel(b.readUtf()); u.scale = b.readFloat(); u.width = b.readFloat(); u.height = b.readFloat(); u.name = b.readUtf(); u.level = b.readByte(); u.variant = b.readByte(); }
			if ((m & 1) != 0) u.target = new Vec3(b.readShort() / 64.0, b.readShort() / 64.0, b.readShort() / 64.0);
			if ((m & 2) != 0) { u.yawTarget = b.readByte() * 360f / 256; u.pitchTarget = b.readByte() * 360f / 256; }
			if ((m & 4) != 0) { float hp = b.readFloat(); if (!fresh && hp < u.hp - 0.5f) u.flash = 0.12f; u.hp = hp; u.maxHp = Math.max(1, b.readFloat()); u.shield = b.readFloat(); }
			if ((m & 8) != 0) { String c = b.readUtf(); float s = b.readFloat(); boolean join = b.readByte() == 1; if (!fresh || !join || !c.isEmpty()) u.action(c, s, join); }
			if ((m & 16) != 0) { int s = b.readInt(); boolean was = u.dead(); u.state = s; if (u.dead() && !was) u.deadTick = World.tick; if (!u.dead() && was) { u.fresh = true; } }
			if ((m & 32) != 0) { u.flags = b.readInt(); int am = b.readByte(); for (int k = 0; k < 6; k++) u.aux[k] = (am >> k & 1) != 0 ? b.readFloat() : 0; }
			if (fresh) { u.pos = u.prev = u.target; u.yaw = u.yawPrev = u.yawTarget; u.faceBody(u.yaw); }
		}
	}

	private static void damage(FriendlyByteBuf b) {
		int way = b.readByte(), id = b.readVarInt(); float amount = b.readFloat(); int t = b.readByte(); Vec3 at = Net.vec(b); String tag = b.readUtf();
		if (way == 1) { World.hurts.add(new World.Hurt(at, amount, tag, World.tick)); Looks.fx(new FxEvent("ui.hurt", World.self(), at, Vec3.ZERO, amount, 0)); return; }
		boolean weak = (t & 16) != 0, kill = (t & 32) != 0; World.hitTick = World.tick; World.hitKind = kill ? 2 : weak ? 1 : 0; Looks.fx(new FxEvent("ui.hit", World.unit(id), at, Vec3.ZERO, amount, World.hitKind));
		for (World.Number n : World.numbers) if (n.unit == id && World.tick - n.tick < 8 && n.type == (t & 15) && n.weak == weak) { n.amount += amount; n.tick = World.tick; n.kill |= kill; n.at = at; return; }
		World.Number n = new World.Number(); n.unit = id; n.amount = amount; n.weak = weak; n.kill = kill; n.type = t & 15; n.tick = World.tick; n.at = at; n.dx = (float) (Math.random() - 0.5); n.dy = (float) Math.random(); World.numbers.add(n);
	}

	private static void match(FriendlyByteBuf b) {
		World.MatchInfo m = World.match; m.phase = b.readByte(); m.time = b.readVarInt(); m.levels[0] = b.readByte(); m.levels[1] = b.readByte(); m.kills[0] = b.readShort(); m.kills[1] = b.readShort(); m.xp[0] = b.readFloat(); m.xp[1] = b.readFloat(); m.snailIn = b.readVarInt(); m.bossIn = b.readVarInt(); m.wind = b.readByte(); m.ringing = b.readByte() == 1; m.locked = b.readInt(); int n = b.readByte(); m.structures = new int[n]; for (int i = 0; i < n; i++) m.structures[i] = b.readVarInt();
	}

	private static void self(FriendlyByteBuf b) {
		World.selfId = b.readVarInt(); for (World.AbilityState a : World.abilities) { a.charges = b.readByte(); a.left = b.readShort(); a.share = b.readByte() / 100f; int f = b.readByte(); a.active = (f & 1) != 0; a.unlocked = (f & 2) != 0; }
		World.dodgeLeft = b.readShort(); World.ammo = b.readByte(); World.ammoMax = b.readByte(); World.charge = b.readFloat(); for (int i = 0; i < 8; i++) World.gauges[i] = b.readFloat(); World.amber = b.readVarInt(); World.respawn = b.readShort(); World.aiming = b.readByte(); World.moveSpeed = b.readFloat(); World.airControl = b.readFloat(); World.rooted = b.readBoolean(); World.inShop = b.readBoolean(); World.freezeJump = b.readBoolean();
		int n = b.readByte(); World.actives.clear(); for (int i = 0; i < n; i++) { World.ItemState s = new World.ItemState(); s.id = b.readUtf(); s.left = b.readShort(); s.full = b.readShort(); World.actives.add(s); }
	}
}
