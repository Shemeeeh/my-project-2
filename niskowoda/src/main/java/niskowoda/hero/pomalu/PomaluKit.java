package niskowoda.hero.pomalu;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Projectile;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.Clip;
import niskowoda.hero.Hero;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Input;
import niskowoda.hero.Kit;

/**
 * Pomalu: borrows the ground, throws it and always gives it back. Every block hits twice, on the way out and on the way home.
 * aux: 0 borrowed blocks (pegs out), 1 blocks in the paw, 2 block state on top, 3 health share of the carried clod, 4 block state he rides, 5 the block under the top one.
 * flags: bit 0 carries the clod, bit 1 rides a block home.
 * hud: 0 blocks lying outside, 1-4 block states in the paw (-1 = not dug yet), 5 ride ready (2 = there is a block to catch now), 6 clod health, 7 time left to carry it.
 */
public final class PomaluKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("pomalu").hp(900).speed(5.0f).body(1.2f, 2.6f)
		.shapes(HitShape.body(0, 2.4, 0.78), HitShape.bar(0, 1.1, -0.9, 0, 1.3, 0, 0.6), HitShape.sphere(0, 1.5, 1.05, 0.42, true))
		.muzzle(1.0, 2.9, 0.5).camera(2.55, 2.95, 6.0).range(22).lane(1).difficulty(1).roles("tank", "control").color(0x9A9858)
		.gauges("out", "block", "block", "block", "block", "ride", "clod", "carry")
		.ability("a1", 16, AbilityDef.Aim.GROUND, 6, 1.7f)
		.ability("a2", 13, AbilityDef.Aim.PRESS, 20, 1)
		.duet("a3", 18, AbilityDef.Aim.LINE, 11, 3)
		.ability("ult", 120, AbilityDef.Aim.GROUND, 18, 4.5f);

	private static final int PEGS = 6, DIG = 10, CARRY = 80, RUMBLE = 24, NOTCHES = 5;
	private static final float CLOD_HP = 320, CLOD_HIT = 110, CLOD_RADIUS = 3, SHIELD = 15, SHIELD_CAP = 105;

	private final Clip clip = new Clip(h, 3, 26);
	private final ArrayDeque<Loan> paw = new ArrayDeque<>();
	private final List<Loan> loans = new ArrayList<>();
	private int nextThrow, nextCall, need, ripped, nextRide;
	private Loan ride; private final Set<Integer> rammed = new HashSet<>();
	private float clod, clodMax; private int carryUntil;
	private Hero notched; private int notchUntil, notches; private Zone stick;

	public PomaluKit(Hero h) { super(h); }

	@Override protected void onSpawn() { payAll(); clip.fill(); clod = 0; h.flags = 0; nextRide = 0; }
	@Override protected void onDeath() { payAll(); clod = 0; h.flags = 0; h.abilities[0].active = false; }
	private void payAll() { for (Loan l : loans) l.close(); loans.clear(); paw.clear(); ride = null; }

	@Override public int ammo() { return clip.left; }
	@Override public int ammoMax() { return clip.size(); }
	@Override public float charge() { return clip.progress(); }
	@Override protected float speedMul() { return carrying() ? 0.9f : 1; }
	private boolean carrying() { return (h.flags & 1) != 0; }

	@Override protected void tick() {
		for (Loan l : loans) l.tick(); loans.removeIf(Loan::paid);
		reload(); if (ride != null) ram(); else catchBlock(); if (carrying()) carry();
		h.aux[0] = Math.min(PEGS, loans.size()); h.aux[1] = clip.left; h.aux[2] = paw.isEmpty() ? 0 : paw.peek().stateId(); h.aux[3] = clodMax > 0 ? clod / clodMax : 0; h.aux[5] = 0; if (paw.size() > 1) { var next = paw.iterator(); next.next(); h.aux[5] = next.next().stateId(); }
		int out = 0; for (Loan l : loans) if (l.out()) out++; hud[0] = out; int i = 1; for (Loan l : paw) if (i < 5) hud[i++] = l.stateId(); while (i < 5) hud[i++] = -1;
		hud[5] = m.tick < nextRide ? 1 - (nextRide - m.tick) / 100f : reach() != null ? 2 : 1; hud[6] = h.aux[3]; hud[7] = carrying() ? (carryUntil - m.tick) / (float) CARRY : 0;
	}

	/** The sound of the block itself: broken out or put down. */
	void blockSound(BlockState s, Vec3 at, boolean put, float volume, float pitch) {
		s.getSoundsAsHolder(m.level).map(x -> put ? x.value().placeSound() : x.value().breakSound()).flatMap(x -> x).ifPresent(x -> m.level.playSound(null, at.x, at.y, at.z, x, SoundSource.PLAYERS, volume, pitch));
	}

	// ---------------------------------------------------------------- weapon

	/** Start speed that brings a falling thing through the aimed point. */
	static Vec3 arc(Vec3 from, Vec3 to, double speed, double gravity) { Vec3 d = to.subtract(from); double n = Math.max(2, d.length() / speed); return d.scale(1 / n).add(0, gravity * (n + 1) / 2, 0); }

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY)) callHome();
		if (carrying()) { if (h.in.pressed(Input.PRIMARY) && m.tick > carryUntil - CARRY + 5) hurlClod(); return; }
		if (clip.left <= 0 || m.tick < nextThrow || !(clip.reloading() ? h.in.pressed(Input.PRIMARY) : h.in.held(Input.PRIMARY))) return;
		clip.cancel(); nextThrow = m.tick + h.fireDelay(0.85f);
		h.play("primary", 1.25f * h.stats.attackSpeed); h.sound("pomalu.primary"); h.afterUnlessStunned(Math.round(4 / h.stats.attackSpeed), this::hurl);
	}

	private void hurl() {
		if (clip.left <= 0) return; clip.left--; Vec3 from = h.muzzle(); Loan l = paw.poll();
		if (l != null && l.hole.distanceToSqr(h.pos) > 38 * 38) { l.close(); l = null; } // he walked too far away from it
		if (l == null) l = borrow(m.ground(h.pos).add(h.lookFlat().scale(0.9)), 0);
		if (l != null) { l.hurl(from, h.stats.range * DEF.range); return; }
		m.projectile(h, "pomalu.gruda", from, arc(from, h.aimPoint(DEF.range), Loan.THROW, Loan.DROP)).radius(0.4).gravity(Loan.DROP).life(60)
			.onUnit((p, hit) -> { combat.weapon(h, hit.unit(), 40, "pomalu.gruda", hit.at(), hit.weak()); m.sound("pomalu.impact", hit.at(), 0.8f, 1.2f); }).spawn();
	}

	/** Digs one block out. The seventh debt calls the oldest one home. */
	private Loan borrow(Vec3 near, int toPaw) {
		int n = 0; for (Loan l : loans) if (!l.paid()) n++; if (n >= PEGS) for (Loan l : loans) if (l.out()) { l.giveBack(0); break; }
		Loan l = Loan.dig(this, near); if (l == null) return null;
		loans.add(l); m.fx("pomalu.wyrywa", h, l.hole, Vec3.ZERO, l.stateId(), toPaw); blockSound(l.state, l.hole, false, 0.9f, 0.85f); m.sound("pomalu.rip", l.hole, 0.7f, 1); return l;
	}

	private void reload() {
		if (clip.left <= 0 && !clip.reloading() && m.tick >= nextThrow - 6 && !carrying() && ride == null) clip.start();
		if (clip.tick()) { while (ripped < need) rip(); return; }
		if (!clip.reloading()) { need = 0; return; }
		if (need == 0) { need = clip.size() - clip.left; ripped = 0; }
		int want = (int) (need * Math.clamp((clip.progress() - 0.22f) / 0.38f, 0, 1) + 0.01f); while (ripped < want) rip();
	}

	private void rip() {
		int side = ripped % 3 == 0 ? 0 : ripped % 3 == 1 ? 1 : -1; ripped++;
		Loan l = borrow(m.ground(h.pos.add(0, 0.5, 0)).add(h.lookFlat().scale(1.7)).add(Unit.dir(h.yaw + 90, 0).scale(side * 1.1)), 1); if (l != null) paw.add(l);
		clip.left = Math.min(clip.size(), clip.left + 1); if (ripped >= need && !clip.reloading()) clip.left = clip.size();
	}

	/** Oddaję!: everything that is out comes home, one block after another. */
	private void callHome() {
		if (m.tick < nextCall) return; int n = 0; for (Loan l : loans) if (l.out()) l.giveBack(2 * n++); if (n == 0) return;
		nextCall = m.tick + 10; if (!carrying()) h.play("secondary"); h.sound("pomalu.secondary");
	}

	/** Uczciwy rachunek: a block came home whole. */
	void paid() { if (h.alive()) h.addShield("pomalu.rachunek", SHIELD * h.stats.shield, SHIELD_CAP * h.stats.shield, 120); }

	// ---------------------------------------------------------------- riding home

	private Loan reach() { if (h.forced() || carrying() || h.rooted()) return null; for (Loan l : loans) if (l.near(h.pos)) return l; return null; }

	private void catchBlock() {
		if (m.tick < nextRide || !(h.in.pressed(Input.JUMP) || h.in.held(Input.JUMP) && !h.onGround)) return;
		Loan l = reach(); if (l == null) return;
		ride = l; rammed.clear(); nextRide = m.tick + 100; l.ride(); h.flags |= 2; h.aux[4] = l.stateId(); Vec3 from = h.pos, to = l.hole; double len = from.distanceTo(to); int n = Math.clamp((int) Math.ceil(len / 1.15), 7, 32); double lift = Math.min(3, 1 + len * 0.09);
		clip.cancel(); h.busy(n); h.play("grab"); m.fx("pomalu.lapie", h, from.add(0, 2, 0), to.subtract(from).normalize(), l.stateId(), 0); h.sound("pomalu.secondary", 1, 0.8f);
		h.path(n, i -> { double t = (i + 1.0) / n, e = t * 0.7 + t * t * 0.3; return from.lerp(to, e).add(0, lift * 4 * t * (1 - t), 0); }, 0, this::endRide);
	}

	private void ram() {
		for (Unit u : combat.enemiesIn(h, h.pos.add(0, 1.4, 0), 1.7)) if (rammed.add(u.id)) { combat.weapon(h, u, Loan.BACK, "pomalu.zwrot", u.center(), false); m.fx("pomalu.zahacza", u, u.center(), h.vel, h.aux[4], 0); }
		if (!h.forced()) endRide();
	}

	private void endRide() { if (ride == null) return; Loan l = ride; ride = null; h.flags &= ~2; h.free(); h.play("land"); l.rideEnds(h.pos); }

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		return switch (slot) {
			case 0 -> tearOut();
			case 1 -> notch();
			case 2 -> carpet();
			default -> bigLoan();
		};
	}

	/** Middle surface block at an aimed point. */
	private BlockPos under(Vec3 p) { return BlockPos.containing(p.x, p.y - 0.5, p.z); }

	private boolean tearOut() {
		if (carrying()) return false; BlockPos top = under(h.aimGround(6)); clip.cancel(); h.busy(DIG + 4); h.hold(DIG); h.play("a1", 0.72f); h.sound("pomalu.a1");
		m.zone(h, "pomalu.wyrwa.warn", Vec3.atBottomCenterOf(top).add(0, 1, 0), 2, DIG).spawn();
		h.afterUnlessStunned(DIG, () -> {
			Vec3 rim = Vec3.atBottomCenterOf(top).add(0, 1, 0); Pit.dig(m, Ground.small(top), 120); m.fx("pomalu.wyrwane", h, rim, Vec3.ZERO, 0, 0);
			m.zone(h, "pomalu.dol", rim, 1.9f, 120).onTick(z -> { for (Unit u : combat.enemiesIn(h, rim.add(0, -1, 0), 1.6)) if (u.pos.y < rim.y - 0.6) u.status.add(Status.Type.SLOW, "pomalu.dol", 0.35f, 6, h); }).spawn();
			clodMax = clod = CLOD_HP * h.stats.shield; carryUntil = m.tick + CARRY; h.flags |= 1; h.abilities[0].active = true;
		});
		return true;
	}

	private void carry() { if (m.tick >= carryUntil || h.in.pressed(Input.A1) && m.tick > carryUntil - CARRY + 5 && !h.isBusy()) hurlClod(); }

	private void dropClod() { clod = 0; h.flags &= ~1; h.abilities[0].active = false; }

	private void hurlClod() {
		if (h.status.stunned()) return; dropClod(); h.busy(10); h.play("a1_end"); h.sound("pomalu.a1", 1, 1.25f);
		h.afterUnlessStunned(4, () -> {
			Vec3 from = h.offset(0, 1.6, 1.4);
			m.projectile(h, "pomalu.bryla", from, arc(from, h.aimPoint(16), 1.2, 0.07)).radius(0.9).gravity(0.07).life(50).onUnit((p, hit) -> burst(hit.at())).onBlock((p, b) -> burst(b.getLocation().add(b.getDirection().getStepX() * 0.4, 0.2, b.getDirection().getStepZ() * 0.4))).onExpire(p -> burst(p.pos)).spawn();
		});
	}

	private void burst(Vec3 at) {
		m.fx("pomalu.rozbija", h, at, Vec3.ZERO, CLOD_RADIUS, 0); m.sound("pomalu.impact", at, 1.6f, 0.6f);
		combat.blast(h, at, CLOD_RADIUS, CLOD_HIT, 0.55f, "pomalu.bryla", u -> { if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, at, 1.2, 0.35); });
	}

	@Override protected void beforeHurt(Dmg d) {
		if (!carrying() || d.src == null || d.type == Dmg.Type.TRUE || d.type == Dmg.Type.DOT) return;
		Vec3 to = d.src.center().subtract(h.center()).multiply(1, 0, 1); if (to.lengthSqr() < 0.01 || to.normalize().dot(h.lookFlat()) < 0.3) return;
		float take = Math.min(clod, d.amount); clod -= take; d.amount -= take; m.fx("pomalu.oslona", h, d.at, h.lookFlat(), clod / clodMax, 0);
		if (clod <= 0) { dropClod(); h.play("hit"); m.fx("pomalu.peka", h, h.offset(0, 1.4, 1.3), Vec3.ZERO, 1, 0); h.sound("pomalu.impact", 1.3f, 0.7f); }
	}

	private boolean notch() {
		h.play("a2", 1.6f); h.sound("pomalu.a2"); h.noWeapon(10);
		h.afterUnlessStunned(5, () -> m.projectile(h, "pomalu.karb", h.offset(-0.6, 1.7, 1), h.aimDir(20).scale(1.9)).radius(0.45).life(11).filter(u -> h.hostile(u) && (u.kind == UnitKind.HERO || u.isBoss())).onUnit((p, hit) -> {
			combat.ability(h, hit.unit(), 20, "pomalu.karb"); if (!(hit.unit() instanceof Hero t) || !t.alive()) return;
			forgive(); notched = t; notchUntil = m.tick + 80; notches = 0; m.fx("pomalu.karb", t, hit.at()); h.sound("pomalu.a2", 1, 1.4f);
			stick = m.zone(h, "pomalu.karb.nosi", t.pos, 1.2f, 80).data(t.id, 0).onTick(z -> { if (!t.alive()) z.end(); else z.pos = t.pos; }).spawn(); callHome();
		}).spawn());
		return true;
	}

	/** Who carries the notch, if a block at this point should fly through them first. */
	Hero notched(Vec3 from) { return notched != null && m.tick < notchUntil && notches < NOTCHES && notched.alive() && notched.pos.distanceToSqr(from) < 26 * 26 ? notched : null; }

	void cut() { notches++; if (stick == null || stick.dead) return; stick.b = notches; m.sendZone(stick); if (notches >= NOTCHES) forgive(); }

	private void forgive() { if (stick != null && !stick.dead) stick.end(); stick = null; notched = null; }

	/** Is there enough ground that may be taken? Next to buildings there is not. */
	private boolean mine(List<BlockPos> cells, int enough) {
		int n = 0; for (BlockPos p : cells) if (!m.arena.isProtected(p) && !m.blocks.changed(p) && m.level.getBlockState(p).isSolidRender()) n++;
		if (n < enough) m.fxTo(h, "ui.deny", h, h.center(), Vec3.ZERO, 0, 0); return n >= enough;
	}

	private boolean carpet() {
		if (!mine(Ground.strip(m.level, m.ground(h.pos.add(0, 0.3, 0)), h.yaw), 12)) return false; new Carpet(this); h.busy(Ground.TELL + 6); h.hold(Ground.TELL + 4); h.play("a3"); h.sound("pomalu.a3", 0.8f, 0.8f); return true;
	}

	private boolean bigLoan() {
		BlockPos top = under(h.aimGround(18)); if (!mine(Ground.large(top), 90)) return false; clip.cancel(); h.busy(RUMBLE + 8); h.hold(RUMBLE + 4); h.play("ult"); h.sound("pomalu.ult", 1, 0.8f); h.status.add(Status.Type.UNSTOPPABLE, "pomalu.ult", 1, RUMBLE);
		m.zone(h, "pomalu.plat.warn", Vec3.atBottomCenterOf(top).add(0, 1, 0), 4.6f, RUMBLE).spawn(); h.afterUnlessStunned(RUMBLE, () -> new BigLoan(this, top)); return true;
	}

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		b.wantRange = carrying() ? 9 : 8; if (b.target == null) return; Unit t = b.target; b.aimAt(t, Loan.THROW);
		if (carrying()) { boolean late = m.tick > carryUntil - 14 || clod < clodMax * 0.3f; if (b.dist < 15 && b.sees && b.onTarget(9) && (late || b.dist < 8 && b.feels(2.5) || b.feels(0.7))) b.press(Input.PRIMARY); return; }
		if (hud[0] > 0 && worthCalling() && b.feels(9)) b.press(Input.SECONDARY);
		if (b.dist < 24 && b.sees && b.onTarget(8)) b.hold(Input.PRIMARY); else if (b.dist > 26 && clip.left < clip.size()) b.press(Input.RELOAD);
		if (!(t instanceof Hero foe)) return;
		// in trouble: a block at his own feet, a hop, and he is away
		if (b.hp() < 0.4 && m.tick >= nextRide) { if (reach() != null) { b.press(Input.JUMP); return; } if (!paw.isEmpty() && paw.peek().hole.distanceTo(foe.pos) > foe.dist(h) + 5) { b.aimAt(h.pos.add(h.lookFlat().scale(1.6))); b.hold(Input.PRIMARY); return; } }
		if (b.can(1) && b.dist < 18 && b.sees && (hud[0] >= 2 && b.feels(2.5) || b.feels(0.35))) b.cast(1, foe);
		if (b.can(0) && b.dist < 7 && b.sees && b.feels(1.3)) b.cast(0, foe.pos);
		if (b.can(2)) {
			Hero friend = b.hurtFriend(11, 0.4); if (friend != null && friend.dist(h) > 6 && friend.onGround && b.feels(2)) b.cast(2, friend.pos); // pull a friend out of the fight
			else if (b.dist > 5 && b.dist < 10.5 && foe.onGround && b.sees && b.feels(b.friends(9).isEmpty() ? 0.6 : 1.3)) b.cast(2, foe.pos);
		}
		int close = combat.enemyHeroesIn(h, foe.pos, 4.5).size(); if (b.can(3) && b.dist < 18 && b.sees && (close >= 2 || Brain.hp(foe) < 0.55) && b.feels(close >= 2 ? 1.6 : 0.6)) b.cast(3, foe.pos);
	}

	/** Would a block that lies outside hit somebody on its way home? */
	private boolean worthCalling() { for (Loan l : loans) if (l.out() && l.crosses()) return true; return false; }
}
