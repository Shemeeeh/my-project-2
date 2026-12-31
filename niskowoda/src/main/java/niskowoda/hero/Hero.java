package niskowoda.hero;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntFunction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Body;
import niskowoda.core.Combat;
import niskowoda.core.Dmg;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.item.Items;
import niskowoda.match.Match;
import niskowoda.net.Net;

/** One hero in a match, driven by a player or by a bot. Kits talk to the game mostly through this class. */
public final class Hero extends Unit {
	public final HeroDef def;
	public final Kit kit;
	/** Null for bots. */
	public ServerPlayer player;
	public Brain brain;
	public String name;
	/** 0 Falochron, 1 Kanal. */
	public int lane;
	public final Input in = new Input();
	public final Stats stats = new Stats();
	public final Score score = new Score();
	public final Ability[] abilities = new Ability[4];
	public final Items items;
	public int level = 1, amber, earned;
	public int respawnAt;
	/** Camera position and direction sent by the client; bots use {@link #botAim}. */
	public Vec3 camPos = Vec3.ZERO; public float aimYaw, aimPitch;
	public Vec3 botAim;
	public int dodgeReadyAt;
	/** Visible on the enemy minimap until this tick. */
	public int seenUntil;
	private int busyUntil, noWeaponUntil, noMoveUntil, noJumpUntil;
	private int bufferSlot = -1, bufferUntil;
	private int aimingSlot = -1;
	private boolean wasGround = true; private double fall;
	/** Blocks per second right now. */
	public float moveSpeed;
	public float gravityMul = 1, jumpMul = 1;
	private float sentSpeed = -1, sentJump = -1, sentGravity = -1;

	// forced movement
	private Vec3[] path; private int pathStart; private Runnable pathEnd; private boolean pathBreaks; private float pathKeep;
	public Unit carrier; private Vec3 carrySeat = Vec3.ZERO; private int carryUntil; private Runnable carryEnd;
	private int flyUntil; private float flySpeed; private Runnable flyEnd;

	public Hero(Match match, Team team, String heroId, Vec3 pos, String name) {
		super(match, UnitKind.HERO, team, heroId, pos);
		this.def = Heroes.def(heroId); this.name = name;
		this.width = def.width; this.height = def.height; this.shapes = def.shapes;
		this.items = new Items(this);
		this.kit = Heroes.create(this);
		for (int i = 0; i < 4; i++) abilities[i] = new Ability(this, i, def.abilities.get(i));
		recompute(); hp = maxHp;
	}

	public boolean isBot() { return player == null; }

	// ================================================================ tick

	@Override public void tick() {
		if (player != null) copyPlayer();
		in.next();
		for (Ability a : abilities) a.tick();
		if (dead) { if (match.tick >= respawnAt && match.running()) respawn(); return; }
		if (brain != null) brain.tick();
		if (match.tick - lastHurtTick > 100 && match.tick - lastDealtTick > 60) hp = Math.min(maxHp, hp + maxHp * 0.02f / 20);
		hp = Math.min(maxHp, hp + stats.regen / 20);
		if (match.inFountain(this)) hp = Math.min(maxHp, hp + maxHp * 0.10f / 20);
		items.tick();
		kit.tick();
		trackGround();
		if (!status.stunned()) act(); else { aimingSlot = -1; }
		updateMovement();
		if (player == null) moveBot();
		else if (carrier != null) checkCarrier();
		else if (path != null) checkPath();
		else if (flying()) checkFly();
	}

	private void copyPlayer() {
		Vec3 p = player.position();
		vel = p.subtract(pos); // real movement, good enough for leading shots
		prevPos = pos; pos = p; onGround = player.onGround();
		if (!dead) { yaw = Mth.wrapDegrees(aimYaw); pitch = aimPitch; }
	}

	private void trackGround() {
		if (forced()) { wasGround = false; fall = 0; return; }
		if (!onGround) { if (wasGround && (player == null ? vel.y > 0.1 : pos.y - prevPos.y > 0.1)) kit.onJump(); fall = Math.min(fall, pos.y - prevPos.y); }
		else if (!wasGround) { kit.onLand(-fall); fall = 0; }
		wasGround = onGround;
	}

	private void act() {
		boolean free = match.tick >= busyUntil;
		// dodge
		if (in.pressed(Input.DODGE) && def.dodge && match.tick >= dodgeReadyAt && !rooted() && !status.has(Status.Type.GROUNDED)) tryDodge();
		items.act();
		// abilities
		for (int s = 0; s < 4; s++) {
			Ability a = abilities[s]; int bit = Input.ability(s); AbilityDef.Aim aim = a.def.aim();
			boolean fire = false;
			if (aim == AbilityDef.Aim.PRESS || aim == AbilityDef.Aim.HOLD) fire = in.pressed(bit);
			else {
				if (in.pressed(bit)) aimingSlot = s;
				if (aimingSlot == s) {
					if (in.pressed(Input.CANCEL)) aimingSlot = -1;
					else if (in.released(bit)) { fire = true; aimingSlot = -1; }
				}
			}
			if (fire) { bufferSlot = s; bufferUntil = match.tick + 5; }
		}
		if (bufferSlot >= 0) {
			if (match.tick > bufferUntil) bufferSlot = -1;
			else {
				int s = bufferSlot; Ability a = abilities[s];
				if (a.ready() && !status.has(Status.Type.SILENCE) && (free || kit.castWhileBusy(s)) && carrierAllows()) {
					bufferSlot = -1;
					if (kit.cast(s)) { a.start(); match.onCast(this, s); items.onCast(s); }
				}
			}
		}
		if (match.tick >= busyUntil && match.tick >= noWeaponUntil && !match.peaceful()) kit.weapon();
	}

	private boolean carrierAllows() { return true; }

	private void tryDodge() {
		dodgeReadyAt = match.tick + Math.round(120 * stats.dodgeCd);
		Vec3 d = in.move.lengthSqr() > 0.01 ? in.move.normalize() : lookFlat().scale(-1);
		if (kit.dodge()) return;
		play("dodge"); sound("common.dodge", 0.7f, 1);
		float len = 5 * (1 - Math.min(0.6f, status.sum(Status.Type.SLOW)) * 0.5f);
		dash(d, len, 6, 0.25f);
	}

	// ================================================================ state helpers for kits

	/** No weapon and no other casts for this long. */
	public void busy(int ticks) { busyUntil = Math.max(busyUntil, match.tick + ticks); }
	public void free() { busyUntil = 0; noWeaponUntil = 0; noMoveUntil = 0; }
	public boolean isBusy() { return match.tick < busyUntil; }
	public void noWeapon(int ticks) { noWeaponUntil = Math.max(noWeaponUntil, match.tick + ticks); }
	/** Stands still for this long (own choice, not a debuff). */
	public void hold(int ticks) { noMoveUntil = Math.max(noMoveUntil, match.tick + ticks); }
	public void noJump(int ticks) { noJumpUntil = Math.max(noJumpUntil, match.tick + ticks); }
	public boolean rooted() { return match.tick < noMoveUntil || status.has(Status.Type.ROOT) || status.stunned() || !match.canMove(this); }
	public boolean inCombat() { return match.tick - lastHurtTick < 100 || match.tick - lastDealtTick < 100; }
	/** Which ability is being aimed right now, -1 = none. */
	public int aiming() { return aimingSlot; }
	/** Ticks between shots for a base time in seconds, after attack speed. */
	public int fireDelay(float seconds) { return Math.max(1, Math.round(seconds * 20 / stats.attackSpeed)); }

	/** Point under the crosshair at most {@code range} from the hero; hits blocks and enemies. */
	public Vec3 aimPoint(double range) {
		if (player == null) { Vec3 a = botAim == null ? eye().add(look().scale(range)) : botAim; Vec3 d = a.subtract(eye()); return d.length() > range ? eye().add(d.normalize().scale(range)) : a; }
		Vec3 dir = look();
		Vec3 cam = pos.add(camPos);
		double skip = Math.max(0, eye().subtract(cam).dot(dir)); // nothing between camera and hero counts
		Vec3 from = cam.add(dir.scale(skip));
		double len = range + 2;
		Combat.RayResult r = match.combat.sight(this, from, dir, len, 0.05, 0, rewind(), u -> hostile(u));
		return r.end();
	}

	/** Direction from the muzzle to the crosshair. */
	public Vec3 aimDir(double range) { Vec3 d = aimPoint(range).subtract(muzzle()); return d.lengthSqr() < 0.3 ? look() : d.normalize(); }

	/** Aimed point on the ground, clamped to the range. */
	public Vec3 aimGround(double range) {
		Vec3 p = aimPoint(range + 12);
		Vec3 d = new Vec3(p.x - pos.x, 0, p.z - pos.z);
		if (d.length() > range) p = new Vec3(pos.x, p.y, pos.z).add(d.normalize().scale(range));
		return match.ground(p.add(0, 0.6, 0));
	}

	/** Ally hero (not self) closest to the crosshair within range and sight, or null. */
	public Hero aimAlly(double range, double maxAngle) {
		Hero best = null; double bd = Math.cos(Math.toRadians(maxAngle)); Vec3 d = player == null && botAim != null ? botAim.subtract(eye()).normalize() : look(), from = player == null ? eye() : pos.add(camPos);
		for (Hero o : match.heroes) {
			if (o == this || !ally(o) || o.dist(this) > range) continue;
			double c = o.center().subtract(from).normalize().dot(d);
			if (c > bd && match.combat.sees(eye(), o.center())) { bd = c; best = o; }
		}
		return best;
	}

	public Hero aimEnemy(double range, double maxAngle) {
		Hero best = null; double bd = Math.cos(Math.toRadians(maxAngle)); Vec3 d = player == null && botAim != null ? botAim.subtract(eye()).normalize() : look(), from = player == null ? eye() : pos.add(camPos);
		for (Hero o : match.heroes) {
			if (!hostile(o) || o.dist(this) > range) continue;
			double c = o.center().subtract(from).normalize().dot(d);
			if (c > bd && match.combat.sees(eye(), o.center())) { bd = c; best = o; }
		}
		return best;
	}

	@Override public Vec3 eye() { return kit == null ? super.eye() : pos.add(0, kit.eyeHeight(), 0); }

	/** Shot origin in the world. */
	public Vec3 muzzle() { return offset(def.muzzle.x, def.muzzle.y, def.muzzle.z); }

	/** Point relative to the hero: right, up, forward (yaw only). */
	public Vec3 offset(double right, double up, double fwd) {
		Vec3 f = lookFlat(), r = dir(yaw + 90, 0);
		Vec3 want = pos.add(r.scale(right)).add(f.scale(fwd)).add(0, up, 0);
		// never start a shot behind a wall
		Vec3 c = pos.add(0, Math.min(up, height * 0.9), 0);
		BlockHitResult b = match.combat.clip(c, want);
		return b == null ? want : b.getLocation().subtract(want.subtract(c).normalize().scale(0.1));
	}

	public int rewind() { return player == null ? 0 : Math.min(5, 1 + player.connection.latency() / 50); }

	// ================================================================ movement

	private void updateMovement() {
		float slow = Math.min(0.75f, status.sum(Status.Type.SLOW) * (1 - stats.tenacity));
		float s = def.speed * stats.speed * kit.speedMul() * (1 + status.sum(Status.Type.HASTE)) * (1 - slow);
		if (rooted()) s = 0;
		moveSpeed = s;
		jumpMul = rooted() || match.tick < noJumpUntil || status.has(Status.Type.GROUNDED) ? 0 : kit.jumpMul();
		gravityMul = kit.gravityMul() * match.gravityAt(this) * (status.has(Status.Type.FLOAT) ? 0.35f : 1);
		if (player != null && player.connection != null) {
			float jp = (float) (HeroDef.jumpPower(def.jump * jumpMul));
			if (s != sentSpeed || jp != sentJump || gravityMul != sentGravity) { sentSpeed = s; sentJump = jp; sentGravity = gravityMul; Net.movement(this, s, jp, gravityMul, kit.airControl()); }
		}
	}

	private void moveBot() {
		prevPos = pos;
		if (carrier != null) {
			checkCarrier();
			if (carrier != null) { pos = seat(); vel = Vec3.ZERO; onGround = false; return; }
		}
		if (path != null) {
			int i = Math.max(0, match.tick - pathStart);
			if (i < path.length) {
				Vec3 want = path[i], got = Body.move(this, want.subtract(pos), 0);
				vel = got;
				if (pathBreaks && got.distanceToSqr(want.subtract(prevPos)) > 0.09 && i > 1) finishPath();
				return;
			}
			finishPath();
		}
		if (flying()) { checkFly(); if (flying()) { vel = Body.glide(vel, yaw, pitch, flySpeed / 20); Body.move(this, vel, 0); } return; }
		boolean jump = (in.held(Input.JUMP) || def.autoHop && onGround) && onGround && jumpMul > 0 && def.jump > 0;
		Vec3 w = in.move; if (w.lengthSqr() > 1) w = w.normalize();
		Body.walk(this, w, moveSpeed, jump, HeroDef.jumpPower(def.jump * jumpMul), gravityMul, def.step, kit.airControl());
		if (pos.y < match.arena.minY + 2) { pos = match.arena.spawn(this); vel = Vec3.ZERO; }
	}

	private void checkPath() { if (match.tick - pathStart >= path.length) finishPath(); }

	private void finishPath() {
		Runnable r = pathEnd; Vec3 last = path.length > 1 ? path[path.length - 1].subtract(path[path.length - 2]) : Vec3.ZERO;
		if (player == null) vel = last.scale(pathKeep);
		path = null; pathEnd = null;
		if (r != null && alive()) r.run();
	}

	public boolean forced() { return path != null || carrier != null || flyUntil > 0; }

	/** Free gliding: the look steers, see {@link Body#glide}. Ends after some ticks, by {@link #stopFly}, or by any other forced movement (then without its end action). */
	public void fly(float blocksPerSecond, int ticks, Runnable onEnd) {
		detach(); path = null; pathEnd = null; flyUntil = match.tick + ticks; flySpeed = blocksPerSecond; flyEnd = onEnd;
		// otherwise a dedicated server kicks the player for floating
		if (player != null) { player.getAbilities().mayfly = true; Net.force(this, Net.FORCE_FLY, 0, new Vec3(blocksPerSecond / 20, 0, 0)); }
	}

	public boolean flying() { return flyUntil > 0; }

	private void checkFly() { if (match.tick >= flyUntil) stopFly(); }

	/** Ends the flight and runs its end action. */
	public void stopFly() { if (!flying()) return; Runnable r = flyEnd; dropFly(); if (player != null) Net.force(this, Net.FORCE_STOP, 0, Vec3.ZERO); if (r != null && alive()) r.run(); }

	private void dropFly() { if (!flying()) return; flyUntil = 0; flyEnd = null; if (player != null) player.getAbilities().mayfly = false; }

	/** Adds speed (blocks per tick). Enemies' pushes go through here and respect immunity. */
	@Override public void push(Vec3 v) {
		if (status.has(Status.Type.UNSTOPPABLE) || status.has(Status.Type.INVULNERABLE) || !alive()) return;
		detach();
		v = v.scale(1 - Math.min(0.5f, stats.tenacity));
		if (player != null) Net.force(this, Net.FORCE_ADD, 0, v); else { vel = vel.add(v); if (v.y > 0.05) onGround = false; }
	}

	/** Push that moves the target about {@code blocks} away from a point, with a small lift. */
	public static void knock(Unit u, Vec3 from, double blocks, double lift) {
		Vec3 d = new Vec3(u.pos.x - from.x, 0, u.pos.z - from.z);
		d = d.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : d.normalize();
		u.push(d.scale(blocks * 0.2).add(0, lift, 0));
	}

	/** Replaces the current speed. For the hero's own jumps. */
	public void launch(Vec3 v) { detach(); dropFly(); if (player != null) Net.force(this, Net.FORCE_SET, 0, v); else { vel = v; if (v.y > 0) onGround = false; } }

	/** Straight dash that slides along walls. */
	public void dash(Vec3 dir, double blocks, int ticks, float keepSpeed) {
		blocks *= 1 - Math.min(0.6, 0.15 * status.marks("kafel.fed")); // stuffed by Kafel
		Vec3 d = dir.normalize(), start = pos; Vec3[] p = new Vec3[ticks];
		for (int i = 0; i < ticks; i++) { double t = (i + 1) / (double) ticks; p[i] = start.add(d.scale(blocks * (1 - (1 - t) * (1 - t) * 0.6 - (1 - t) * 0.4))); }
		path(p, false, keepSpeed, null);
	}

	/** Ballistic jump to a point. */
	public void leap(Vec3 target, int ticks, double apex, Runnable onLand) {
		Vec3 a = pos; Vec3[] p = new Vec3[ticks];
		for (int i = 0; i < ticks; i++) { double t = (i + 1) / (double) ticks; Vec3 q = a.lerp(target, t); p[i] = q.add(0, apex * 4 * t * (1 - t), 0); }
		path(p, false, 0.2f, onLand);
	}

	/** Moves the hero through the points, one per tick, stopping at walls. {@code at} gets 0..ticks-1. */
	public void path(int ticks, IntFunction<Vec3> at, float keepSpeed, Runnable onEnd) { Vec3[] p = new Vec3[ticks]; for (int i = 0; i < ticks; i++) p[i] = at.apply(i); path(p, false, keepSpeed, onEnd); }

	private void path(Vec3[] p, boolean breaks, float keep, Runnable onEnd) {
		detach(); dropFly(); path = p; pathStart = match.tick + 1; pathEnd = onEnd; pathBreaks = breaks; pathKeep = keep;
		if (player != null) Net.path(this, p, keep);
	}

	/** Stops the current dash or leap without its end action. */
	public void stopPath() { if (path == null) return; path = null; pathEnd = null; if (player != null) Net.force(this, Net.FORCE_STOP, 0, Vec3.ZERO); }

	public void teleport(Vec3 to) {
		detach(); dropFly(); path = null; pos = to; prevPos = to; vel = Vec3.ZERO;
		if (player != null) { player.teleportTo(to.x, to.y, to.z); Net.force(this, Net.FORCE_STOP, 0, Vec3.ZERO); }
	}

	/** Sits on another unit. Seat is right, up, forward in the carrier's space. */
	public void attach(Unit to, Vec3 seat, int ticks, Runnable onEnd) {
		if (path != null) stopPath(); dropFly();
		carrier = to; carrySeat = seat; carryUntil = match.tick + ticks; carryEnd = onEnd;
		if (player != null) Net.force(this, Net.FORCE_ATTACH, to.id, seat);
	}

	private Vec3 seat() { Vec3 f = dir(carrier.yaw, 0), r = dir(carrier.yaw + 90, 0); return carrier.pos.add(r.scale(carrySeat.x)).add(f.scale(carrySeat.z)).add(0, carrySeat.y, 0); }

	private void checkCarrier() { if (!carrier.alive() || match.tick >= carryUntil || status.stunned()) detach(); }

	public void detach() {
		if (carrier == null) return;
		Runnable r = carryEnd; carrier = null; carryEnd = null;
		if (player != null) Net.force(this, Net.FORCE_STOP, 0, Vec3.ZERO);
		if (r != null && alive()) r.run();
	}

	// ================================================================ life

	public void recompute() {
		float share = maxHp <= 0 ? 1 : hp / maxHp;
		stats.base(def, level); items.apply(stats);
		stats.maxHp = Math.round(stats.maxHp); maxHp = stats.maxHp; hp = Math.max(dead ? 0 : 1, share * maxHp);
	}

	public void levelUp(int to) { if (to <= level) return; level = to; recompute(); match.fx("hero.levelup", this, pos, Vec3.ZERO, to, 0); }

	public void gain(int a) { amber += a; earned += a; }

	public void respawn() {
		dead = false; hp = maxHp; status.clear(); in.clear(); busyUntil = noWeaponUntil = noMoveUntil = noJumpUntil = 0; bufferSlot = aimingSlot = -1; vel = Vec3.ZERO;
		wasGround = true; fall = 0;
		teleport(match.arena.spawn(this)); yaw = team == Team.A ? -90 : 90; pitch = 0;
		if (player != null) Net.face(this, yaw);
		kit.onSpawn(); play("spawn"); status.add(Status.Type.INVULNERABLE, "spawn", 1, 30);
		match.fx("hero.spawn", this, pos, Vec3.ZERO, 0, 0);
	}

	@Override protected void onDeath(Dmg d) {
		dead = true; detach(); dropFly(); path = null; pathEnd = null; clearTasks();
		respawnAt = match.tick + match.respawnTicks(this); play("death"); sound(def.id + ".death");
		kit.onDeath(); items.onDeath(); in.clear();
		match.onHeroDeath(this, d);
	}

	@Override protected void beforeHurt(Dmg d) {
		if (d.type != Dmg.Type.TRUE) d.amount *= 1 - Math.min(0.5f, stats.resist);
		kit.beforeHurt(d); items.beforeHurt(d);
	}

	@Override protected void afterHurt(Dmg d) { score.taken += d.dealt; kit.afterHurt(d); items.afterHurt(d); if (brain != null) brain.onHurt(d); }

	@Override protected void beforeDeal(Dmg d) {
		switch (d.type) {
			case WEAPON -> { d.amount *= stats.weapon; if (d.weak) d.amount *= stats.weak; }
			case ABILITY, DOT -> d.amount *= stats.power;
			default -> {}
		}
		if (d.dst.kind == UnitKind.STRUCTURE) d.amount *= stats.structure;
		if (d.dst.kind == UnitKind.MINION || d.dst.kind == UnitKind.NEUTRAL) d.amount *= stats.minion;
		kit.beforeDeal(d); items.beforeDeal(d);
	}

	@Override protected void afterDeal(Dmg d) {
		if (d.dst.kind == UnitKind.HERO) score.heroDamage += d.dealt; else if (d.dst.kind == UnitKind.STRUCTURE) score.structureDamage += d.dealt;
		float steal = d.type == Dmg.Type.WEAPON ? stats.lifesteal : d.type == Dmg.Type.STRUCTURE ? 0 : stats.abilityLifesteal;
		if (steal > 0 && d.dst.kind != UnitKind.STRUCTURE) match.combat.heal(this, this, d.dealt * steal * (d.dst.kind == UnitKind.HERO ? 1 : 0.4f));
		kit.afterDeal(d); items.afterDeal(d);
	}

	public void onKill(Unit victim) { kit.onKill(victim); items.onKill(victim); }

	@Override protected void onStunned() { aimingSlot = -1; bufferSlot = -1; busyUntil = 0; if (path != null) stopPath(); kit.onStunned(); }

	@Override protected void onShieldBroken(String tag) { kit.onShieldBroken(tag); }

	@Override public boolean targetable() { return !status.has(Status.Type.TRAPPED) || true; }

	/** Shield that scales with the giver's level and items. */
	public void giveShield(Unit to, String tag, float amount, int ticks) { to.shield(tag, amount * stats.shield, ticks); }

	public List<Hero> allies() { List<Hero> l = new ArrayList<>(); for (Hero h : match.heroes) if (h != this && h.team == team) l.add(h); return l; }
}
