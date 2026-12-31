package niskowoda.match;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Nav;
import niskowoda.core.Combat;
import niskowoda.core.Dmg;
import niskowoda.core.Projectile;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.net.Net;

/** One running match: owns every unit, projectile and zone, and collects what clients must hear about each tick. */
public final class Match {
	public final ServerLevel level;
	public final Arena arena;
	public final Combat combat = new Combat(this);
	public final TempBlocks blocks = new TempBlocks(this);
	public final Director director;
	public final Nav nav;
	public final Random random = new Random();
	public final List<Hero> heroes = new ArrayList<>();
	private final List<Unit> units = new ArrayList<>(), fresh = new ArrayList<>();
	private List<Unit> view = List.of();
	private final List<Projectile> projectiles = new ArrayList<>(), freshProjectiles = new ArrayList<>();
	private final List<Zone> zones = new ArrayList<>(), freshZones = new ArrayList<>();
	public int tick;
	/** Unit whose rules are running right now; temporary blocks remember it as their maker. */
	public Unit acting;
	/** People without a hero. */
	public final List<ServerPlayer> watchers = new ArrayList<>();
	private int ids = 1;

	/** Text to everybody this tick, and to single heroes. */
	private FriendlyByteBuf bus = Net.buf();
	private final Map<Hero, FriendlyByteBuf> mail = new IdentityHashMap<>();
	private final UnitSync sync = new UnitSync();
	/** Who hurt whom lately, for assists: victim to (attacker to tick). */
	private final Map<Hero, Map<Hero, Integer>> hurtBy = new HashMap<>();

	public Match(ServerLevel level, Arena arena, Nav nav) { this.level = level; this.arena = arena; this.nav = nav; this.director = new Director(this); nav.rests(arena); }

	public int nextId() { return ids++; }

	// ================================================================ tick

	public void tick() {
		tick++; nav.budget = 2;
		flushNew();
		view = new ArrayList<>(units);
		guard(null, director::tick);
		for (Unit u : view) if (!u.removed) { acting = u; guard(u, () -> { u.baseTick(); if (!u.removed && (!u.dead || u instanceof Hero)) u.tick(); }); }
		flushNew(); view = new ArrayList<>(units);
		for (Projectile p : new ArrayList<>(projectiles)) if (!p.dead) { acting = p.src; if (!guard(p.src, p::tick)) p.dead = true; }
		for (Zone z : new ArrayList<>(zones)) { acting = z.src; if (!guard(z.src, z::tick)) z.dead = true; }
		projectiles.removeIf(p -> p.dead); zones.removeIf(z -> z.dead);
		blocks.tick();
		separate();
		for (Unit u : units) if (u.removed) sync.removed(u, bus);
		units.removeIf(u -> u.removed);
		view = new ArrayList<>(units);
		for (Unit u : units) u.recordHistory();
		if (tick % 4 == 0) vision();
		send();
	}

	private int faults;
	/** One broken ability must not end the match for eight people: the error goes to the log and the game goes on. */
	private boolean guard(Unit who, Runnable r) {
		try { r.run(); return true; }
		catch (RuntimeException e) { if (faults++ < 40) niskowoda.Niskowoda.LOG.error("Exception in the match, tick {}, caused by {}", tick, who == null ? "-" : who instanceof Hero h ? h.def.id : who.getClass().getSimpleName(), e); return false; }
	}

	private void flushNew() {
		units.addAll(fresh); fresh.clear(); projectiles.addAll(freshProjectiles); freshProjectiles.clear(); zones.addAll(freshZones); freshZones.clear();
	}

	public <T extends Unit> T add(T u) { fresh.add(u); if (u instanceof Hero h) heroes.add(h); return u; }

	public List<Unit> units() { return view; }

	public Unit unit(int id) { for (Unit u : units) if (u.id == id) return u; return null; }

	/** Soft push so walking units do not stand inside each other. Players' bodies are moved by their own client, so only the others give way. */
	private void separate() {
		List<Unit> l = new ArrayList<>();
		for (Unit u : view) if (u.alive() && (u.kind == UnitKind.MINION || u.kind == UnitKind.NEUTRAL || u instanceof Hero)) l.add(u);
		for (int i = 0; i < l.size(); i++) for (int j = i + 1; j < l.size(); j++) {
			Unit a = l.get(i), b = l.get(j);
			double dx = b.pos.x - a.pos.x, dz = b.pos.z - a.pos.z, min = (a.width + b.width) * 0.45;
			if (Math.abs(dx) > min || Math.abs(dz) > min || Math.abs(a.pos.y - b.pos.y) > 1.5) continue;
			double d2 = dx * dx + dz * dz; if (d2 >= min * min) continue;
			double d = Math.sqrt(d2); if (d < 1e-3) { dx = random.nextDouble() - 0.5; dz = random.nextDouble() - 0.5; d = 0.5; }
			double k = (min - d) / d * 0.25; Vec3 v = new Vec3(dx * k, 0, dz * k);
			boolean am = gives(a), bm = gives(b);
			if (am) a.vel = a.vel.add(v.scale(bm ? -0.5 : -1)); if (bm) b.vel = b.vel.add(v.scale(am ? 0.5 : 1));
		}
	}

	private static boolean gives(Unit u) { return !u.isBoss() && !(u instanceof Hero h && (h.player != null || h.forced())); }

	private void vision() {
		for (Hero h : heroes) {
			if (h.dead || h.status.has(niskowoda.core.Status.Type.UNSEEN) && !h.status.has(niskowoda.core.Status.Type.REVEAL)) continue;
			int t = h.team.opposite().ordinal(); boolean seen = false;
			for (Unit o : view) {
				if (o.team != h.team.opposite() || !o.alive() || o.kind == UnitKind.DEPLOYABLE) continue;
				double r = o instanceof Hero ? 45 : 20;
				if (o.pos.distanceToSqr(h.pos) < r * r && combat.sees(o.eye(), h.eye())) { seen = true; break; }
			}
			if (seen || h.status.has(niskowoda.core.Status.Type.REVEAL)) h.seenUntil = tick + 30;
		}
	}

	// ================================================================ rules used by the core

	public boolean running() { return director.phase == Director.Phase.PLAY; }
	public boolean canFight() { return running(); }
	/** No shooting (before the gates open and after the end). */
	public boolean peaceful() { return !running(); }
	public boolean canMove(Hero h) { return director.phase != Director.Phase.OVER; }
	public float gravityAt(Unit u) { float g = 1; for (Zone z : zones) if (z.gravity != 1 && !z.dead && u.pos.distanceToSqr(z.pos) < z.radius * z.radius) g = Math.min(g, z.gravity); return g; }
	public boolean inFountain(Hero h) { Vec3 f = arena.fountain[h.team.ordinal()]; return f.distanceToSqr(h.pos) < arena.fountainRadius * arena.fountainRadius; }
	public boolean inShop(Hero h) { if (inFountain(h)) return true; for (Arena.Spot s : arena.shops) if ((s.team() == h.team || s.team() == Team.NEUTRAL) && s.pos().distanceToSqr(h.pos) < 36) return true; return false; }
	public int respawnTicks(Hero h) { return 20 * (6 + h.level + Math.min(10, tick / 20 / 90)); }

	/** Floor under a point: the point itself moved down to the first solid block (at most 14 blocks), or up out of a block. */
	public Vec3 ground(Vec3 p) {
		BlockHitResult b = combat.clip(p, p.add(0, -14, 0));
		if (b == null) return p;
		if (b.isInside() || b.getLocation().distanceToSqr(p) < 1e-6) {
			BlockPos.MutableBlockPos q = BlockPos.containing(p).mutable();
			for (int i = 0; i < 6; i++) { q.move(0, 1, 0); if (level.getBlockState(q).getCollisionShape(level, q).isEmpty()) return new Vec3(p.x, q.getY(), p.z); }
		}
		return b.getLocation();
	}

	// ================================================================ projectiles, zones

	public Projectile projectile(Unit src, String kind, Vec3 from, Vec3 velPerTick) { return new Projectile(this, src, kind, from, velPerTick); }
	public void addProjectile(Projectile p) { freshProjectiles.add(p); sendProjectile(p); }
	public List<Projectile> projectiles() { return projectiles; }
	public List<Zone> zones() { return zones; }
	public Zone zone(Unit src, String kind, Vec3 pos, float radius, int ticks) { return new Zone(this, src, kind, pos, radius, ticks); }
	public void addZone(Zone z) { freshZones.add(z); sendZone(z); }

	public void sendProjectile(Projectile p) {
		bus.writeByte(Net.PROJECTILE); bus.writeVarInt(p.id); bus.writeUtf(p.kind); bus.writeVarInt(p.src == null ? 0 : p.src.id); Net.vec(bus, p.pos); Net.vec(bus, p.vel);
		bus.writeFloat((float) p.gravity); bus.writeFloat((float) p.drag); bus.writeVarInt(p.life - p.age); bus.writeFloat(p.size); bus.writeVarInt(p.data); bus.writeVarInt(p.homing == null ? 0 : p.homing.id); bus.writeFloat((float) p.homingTurn);
	}

	/** how: 0 faded, 1 hit a unit, 2 hit a block, 3 destroyed */
	public void endProjectile(Projectile p, Vec3 at, int how) { bus.writeByte(Net.PROJECTILE_END); bus.writeVarInt(p.id); Net.vec(bus, at); bus.writeByte(how); }

	public void sendZone(Zone z) { writeZone(bus, z); }

	private static void writeZone(FriendlyByteBuf b, Zone z) {
		b.writeByte(Net.ZONE); b.writeVarInt(z.id); b.writeUtf(z.kind); b.writeByte(z.team.ordinal()); b.writeVarInt(z.src == null ? 0 : z.src.id); Net.vec(b, z.pos); b.writeFloat(z.radius); b.writeFloat(z.yaw); b.writeFloat(z.a); b.writeFloat(z.b); b.writeVarInt(z.ticks); b.writeVarInt(z.age);
	}

	public void endZone(Zone z) { bus.writeByte(Net.ZONE_END); bus.writeVarInt(z.id); }

	// ================================================================ effects, sounds, messages

	/** One-shot visual on all clients. {@code a} and {@code b} are free numbers for the effect. */
	public void fx(String kind, Unit on, Vec3 at, Vec3 dir, float a, float b) { writeFx(bus, kind, on, at, dir, a, b); }

	public void fx(String kind, Unit on, Vec3 at) { fx(kind, on, at, Vec3.ZERO, 0, 0); }

	/** Visible only to one hero's player. */
	public void fxTo(Hero h, String kind, Unit on, Vec3 at, Vec3 dir, float a, float b) { mail(h, m -> writeFx(m, kind, on, at, dir, a, b)); }

	private static void writeFx(FriendlyByteBuf o, String kind, Unit on, Vec3 at, Vec3 dir, float a, float b) { o.writeByte(Net.FX); o.writeUtf(kind); o.writeVarInt(on == null ? 0 : on.id); Net.vec(o, at); Net.vec(o, dir); o.writeFloat(a); o.writeFloat(b); }

	/** Plays {@code niskowoda:<id>} for everyone near. */
	public void sound(String id, Vec3 at, float volume, float pitch) {
		level.playSound(null, at.x, at.y, at.z, SoundEvent.createVariableRangeEvent(Identifier.fromNamespaceAndPath("niskowoda", id)), SoundSource.PLAYERS, volume, pitch * (0.97f + random.nextFloat() * 0.06f));
	}

	/** Big match event (bell, boss...). Clients show {@code event.niskowoda.<id>} and play {@code event.<id>}. */
	public void event(String id, Team about, String arg) { bus.writeByte(Net.EVENT); bus.writeUtf(id); bus.writeByte(about.ordinal()); bus.writeUtf(arg == null ? "" : arg); }

	public void mail(Hero h, Consumer<FriendlyByteBuf> w) { if (h.player != null) w.accept(mail.computeIfAbsent(h, k -> Net.buf())); }

	public void broadcast(Consumer<FriendlyByteBuf> w) { w.accept(bus); }

	private void send() {
		FriendlyByteBuf u = Net.buf(); u.writeByte(Net.UNITS); u.writeVarInt(tick); sync.write(units, u, false);
		boolean slow = tick % 10 == 0;
		if (slow) director.write(u);
		if (tick % 20 == 0) director.writeScore(u);
		byte[] common = Net.bytes(u), events = Net.bytes(bus);
		for (Hero h : heroes) {
			if (h.player == null) continue;
			FriendlyByteBuf o = Net.buf(); o.writeBytes(common); o.writeBytes(events);
			FriendlyByteBuf m = mail.remove(h); if (m != null) o.writeBytes(m);
			writeSelf(o, h);
			Net.send(h.player, o);
		}
		watchers.removeIf(p -> p.hasDisconnected()); for (net.minecraft.server.level.ServerPlayer p : watchers) { FriendlyByteBuf o = Net.buf(); o.writeBytes(common); o.writeBytes(events); Net.send(p, o); }
		mail.clear(); bus = Net.buf();
	}

	private void writeSelf(FriendlyByteBuf o, Hero h) {
		o.writeByte(Net.SELF); o.writeVarInt(h.id);
		for (var a : h.abilities) { o.writeByte(a.charges); o.writeShort(a.leftTicks()); o.writeByte(Math.round(a.left() * 100)); o.writeByte((a.active ? 1 : 0) | (h.level >= a.unlockLevel() ? 2 : 0)); }
		o.writeShort(Math.max(0, h.dodgeReadyAt - tick)); o.writeByte(h.kit.ammo()); o.writeByte(h.kit.ammoMax()); o.writeFloat(h.kit.charge());
		for (float f : h.kit.hud) o.writeFloat(f);
		o.writeVarInt(h.amber); o.writeShort(h.dead ? Math.max(0, h.respawnAt - tick) : 0); o.writeByte(h.aiming()); o.writeFloat(h.moveSpeed); o.writeFloat(h.kit.airControlPublic());
		o.writeBoolean(h.rooted()); o.writeBoolean(inShop(h)); o.writeBoolean(h.kit.freezeJump());
		var act = h.items.actives(); o.writeByte(act.size()); for (var s : act) { o.writeUtf(s.def.id); o.writeShort(Math.max(0, s.readyAt - tick)); o.writeShort(Math.round(s.def.activeCooldown * 20)); }
	}

	/** Everything a client needs when it (re)joins. */
	public void sendAll(ServerPlayer p, Hero h) {
		FriendlyByteBuf o = Net.buf(); o.writeByte(Net.RESET); o.writeByte(Net.JOIN); o.writeVarInt(h == null ? 0 : h.id); o.writeByte(h == null ? 2 : h.team.ordinal());
		o.writeByte(Net.UNITS); o.writeVarInt(tick); sync.write(units, o, true);
		for (Zone z : zones) writeZone(o, z);
		director.write(o); director.writeScore(o);
		Net.send(p, o);
	}

	// ================================================================ damage and death

	/** Called after every hit in the match. For kits that react to other people's damage; added once, in the kit's constructor. */
	public final List<Consumer<Dmg>> hitWatchers = new ArrayList<>();

	public void onDamage(Dmg d) {
		for (Consumer<Dmg> w : hitWatchers) w.accept(d);
		if (d.src instanceof Hero s) {
			if (d.dst instanceof Hero v) hurtBy.computeIfAbsent(v, k -> new HashMap<>()).put(s, tick);
			if (s.player != null && d.dealt >= 0.5f) mail(s, b -> { b.writeByte(Net.DAMAGE); b.writeByte(0); b.writeVarInt(d.dst.id); b.writeFloat(d.dealt); b.writeByte(d.type.ordinal() | (d.weak ? 16 : 0) | (d.dst.hp <= 0 ? 32 : 0)); Net.vec(b, d.at); b.writeUtf(d.tag); });
		}
		if (d.dst instanceof Hero v && v.player != null) mail(v, b -> { b.writeByte(Net.DAMAGE); b.writeByte(1); b.writeVarInt(d.src == null ? 0 : d.src.id); b.writeFloat(d.dealt); b.writeByte(d.type.ordinal() | (d.weak ? 16 : 0)); Net.vec(b, d.src == null ? d.at : d.src.center()); b.writeUtf(d.tag); });
	}

	public void onUnitDeath(Unit u, Dmg d) {
		if (d.src instanceof Hero h && u != h) h.onKill(u);
		director.onUnitDeath(u, d);
	}

	public void onHeroDeath(Hero v, Dmg d) {
		Hero killer = d.src instanceof Hero s ? s : null; Map<Hero, Integer> by = hurtBy.remove(v); List<Hero> helpers = new ArrayList<>();
		if (by != null) {
			if (killer == null) { int best = -1; for (var e : by.entrySet()) if (tick - e.getValue() < 200 && e.getValue() > best) { best = e.getValue(); killer = e.getKey(); } }
			for (var e : by.entrySet()) if (e.getKey() != killer && tick - e.getValue() < 200) helpers.add(e.getKey());
		}
		v.score.deaths++; int streak = v.score.streak; v.score.streak = 0;
		if (killer != null) { killer.score.kills++; killer.score.streak++; }
		for (Hero h : helpers) h.score.assists++;
		director.onHeroDeath(v, killer, helpers, streak);
		int k = killer == null ? d.src == null ? 0 : d.src.id : killer.id;
		bus.writeByte(Net.KILL); bus.writeVarInt(k); bus.writeVarInt(v.id); bus.writeByte(helpers.size()); for (Hero h : helpers) bus.writeVarInt(h.id); bus.writeUtf(d.tag); bus.writeByte(killer == null ? 0 : killer.score.streak);
	}

	public void onCast(Hero h, int slot) { fx("cast", h, h.center(), Vec3.ZERO, slot, 0); }

	/** Restores the arena. Call before throwing the match away. */
	public void close() { blocks.clear(); for (Unit u : units) if (u instanceof Structure s) s.clearBlocks(); }
}
