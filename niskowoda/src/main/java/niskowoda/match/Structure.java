package niskowoda.match;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/** Lane buildings, gates and the Bell. aux[0] = light direction (lamp) or arm direction (crane), aux[1] = attack progress, aux[2] = cracks (bell). */
public final class Structure extends Unit {
	public enum Type {
		LAMP_SMALL("latarnia_mala", 2800, 22, 2.2f, 8), LAMP_BIG("latarnia_wielka", 6000, 25, 2.8f, 11), CRANE_SMALL("dzwig_maly", 2800, 22, 2.2f, 7), CRANE_BIG("dzwig_wielki", 6000, 25, 2.8f, 10), GATE("brama", 5000, 0, 5f, 7), BELL("dzwon", 10000, 0, 4.5f, 7);
		public final String model; final float hp; final double range; final float w, h;
		Type(String m, float hp, double range, float w, float h) { model = m; this.hp = hp; this.range = range; this.w = w; this.h = h; }
		public boolean attacks() { return range > 0; }
		public boolean big() { return this == LAMP_BIG || this == CRANE_BIG; }
	}

	public final Type type; public final int lane;
	private int nextAttack; public int cracks; private final List<BlockPos> body = new ArrayList<>(); private Unit focus;

	Structure(Match m, Team team, Type type, int lane, Vec3 pos, float yaw) {
		super(m, UnitKind.STRUCTURE, team, type.model, pos);
		this.type = type; this.lane = lane; this.yaw = yaw; hp = maxHp = type.hp; width = type.w; height = type.h; nextAttack = 60;
		double r = type.w / 2;
		shapes = type == Type.GATE ? List.of(HitShape.bar(-3, 1.6, 0, 3, 1.6, 0, 1.6), HitShape.bar(-3, 4.4, 0, 3, 4.4, 0, 1.6)) : List.of(HitShape.body(0, type.h, r));
		blocks();
	}

	/** Invisible solid core, so nobody walks through. */
	private void blocks() {
		int r = Math.max(0, (int) Math.floor(type.w / 2 - 0.3));
		boolean alongZ = Math.abs(Math.sin(Math.toRadians(yaw))) > 0.7;
		for (int dx = -4; dx <= 4; dx++) for (int dz = -4; dz <= 4; dz++) for (int dy = 0; dy < Math.min(type.h, 6); dy++) {
			boolean in = type != Type.GATE && Math.abs(dx) <= r && Math.abs(dz) <= r;
			if (!in) continue;
			BlockPos p = BlockPos.containing(pos).offset(dx, dy, dz);
			if (match.level.getBlockState(p).isAir()) { body.add(p); match.level.setBlock(p, Blocks.BARRIER.defaultBlockState(), 2 | 16); }
		}
		match.arena.protect(box().inflate(4, 4, 4)); if (type != Type.GATE) match.nav.setBlocked(core(r), true);
	}

	private AABB core(int r) { return new AABB(pos.x - r, pos.y, pos.z - r, pos.x + r, pos.y + 1, pos.z + r); }

	/** The gate stands open for its own team and pushes everybody else back. aux[0] = how far the leaves are open, 0..1. */
	private void guard() {
		boolean open = false; Vec3 f = dir(yaw, 0), r = dir(yaw + 90, 0);
		for (Unit u : match.units()) {
			if (!u.alive() || u.kind == UnitKind.STRUCTURE || u.kind == UnitKind.DEPLOYABLE) continue; Vec3 d = u.pos.subtract(pos); double along = d.dot(f), side = d.dot(r); if (Math.abs(side) > 4.6 || d.y < -2 || d.y > 7) continue;
			if (u.team == team) { if (Math.abs(along) < 5) open = true; continue; }
			if (Math.abs(along) < 1.3 && !(u instanceof Manta) && !u.isBoss()) { double s = along >= 0 ? 1 : -1; if (u instanceof Hero h && match.tick % 3 == 0) { h.stopPath(); h.push(f.scale(s * 0.5).add(0, 0.12, 0)); match.fxTo(h, "gate.push", this, u.center(), f.scale(s), 0, 0); } else if (!(u instanceof Hero)) u.pos = u.pos.add(f.scale(s * 0.2)); }
		}
		aux[0] += Math.max(-0.08f, Math.min(0.12f, (open ? 1 : 0) - aux[0]));
	}

	void clearBlocks() { if (type != Type.GATE && !body.isEmpty()) match.nav.setBlocked(core(Math.max(0, (int) Math.floor(type.w / 2 - 0.3))), false); for (BlockPos p : body) if (match.level.getBlockState(p).is(Blocks.BARRIER)) match.level.setBlock(p, Blocks.AIR.defaultBlockState(), 2 | 16); body.clear(); }

	public boolean owns(BlockPos p) { return body.contains(p); }

	/** Cannot be hurt until the building in front of it falls. */
	public boolean locked() { return match.director.locked(this); }

	@Override public void tick() {
		if (type == Type.GATE) { guard(); return; }
		if (!type.attacks() || !match.running()) return;
		if (status.stunned()) return;
		if (focus == null || !valid(focus) || match.tick % 20 == 0) focus = pick();
		if (focus == null) { aux[0] = wrap(aux[0] + 1.5f); aux[1] = 0; return; }
		float want = (float) Math.toDegrees(Math.atan2(-(focus.pos.x - pos.x), focus.pos.z - pos.z)) - yaw;
		float d = wrap(want - aux[0]); aux[0] = wrap(aux[0] + Math.max(-9, Math.min(9, d)));
		if (match.tick >= nextAttack && Math.abs(d) < 12) fire(focus);
	}

	private static float wrap(float a) { a %= 360; return a > 180 ? a - 360 : a < -180 ? a + 360 : a; }

	private boolean valid(Unit u) { return hostile(u) && flat(u) < type.range && u.kind != UnitKind.NEUTRAL; }

	private double flat(Unit u) { return Math.hypot(u.pos.x - pos.x, u.pos.z - pos.z); }

	private Unit pick() {
		Unit best = null; double bs = 1e9;
		for (Unit u : match.units()) {
			if (!valid(u) || u.kind == UnitKind.DEPLOYABLE || !match.combat.sees(top(), u.eye()) && !match.combat.sees(top(), u.center())) continue;
			double s = flat(u) + (u.kind == UnitKind.HERO ? 30 : 0);
			if (u instanceof Hero h) for (Hero a : match.heroes) if (a.team == team && a.lastAttacker == h && match.tick - a.lastHurtTick < 50 && flat(a) < type.range) s -= 60;
			if (s < bs) { bs = s; best = u; }
		}
		return best;
	}

	private Vec3 top() { return pos.add(0, type.h + 0.3, 0); }

	private void fire(Unit t) {
		boolean lamp = type == Type.LAMP_SMALL || type == Type.LAMP_BIG; float k = (type.big() ? 1.35f : 1) * (1 + 0.03f * match.tick / 1200f);
		play("attack");
		Vec3 lead = t.vel.scale(lamp ? 6 : 8); Vec3 at = match.ground(t.pos.add(lead.x, 0.6, lead.z));
		int wind = lamp ? 15 : 24; float radius = lamp ? 1.9f : 2.6f; float dmg = (lamp ? 85 : 180) * k;
		nextAttack = match.tick + (lamp ? 34 : 76);
		match.zone(this, lamp ? "lamp.mark" : "crane.mark", at, radius, wind).onEnd(z -> {
			for (Unit u : match.combat.enemiesIn(this, at.add(0, 0.8, 0), radius)) match.combat.deal(this, u, u.kind == UnitKind.MINION ? dmg * 1.4f : dmg, Dmg.Type.STRUCTURE, type.model, u.center(), false);
			match.fx(lamp ? "lamp.burst" : "crane.drop", this, at, Vec3.ZERO, radius, 0); match.sound(lamp ? "latarnia.uderzenie" : "dzwig.kotwica", at, 1, 1);
			if (!lamp) anchor(at);
		}).spawn();
		match.sound(lamp ? "latarnia.namierza" : "dzwig.skrzyp", top(), 1, 1);
	}

	private void anchor(Vec3 at) {
		Map<BlockPos, BlockState> m = new HashMap<>(); BlockPos b = BlockPos.containing(at.add(0, 0.2, 0));
		for (int y = 0; y < 2; y++) { BlockPos p = b.above(y); if (match.level.getBlockState(p).isAir() && match.heroes.stream().noneMatch(h -> h.box().intersects(new AABB(p)))) m.put(p, Blocks.BARRIER.defaultBlockState()); }
		if (!m.isEmpty()) match.blocks.place(m, 120, null);
		match.zone(this, "crane.anchor", at, 1, 120).spawn();
	}

	@Override protected void beforeHurt(Dmg d) {
		if (locked()) { d.amount = 0; if (match.tick % 10 == 0) match.fx("hit.immune", this, d.at); return; }
		if (d.src != null) {
			if (d.src instanceof Hero h) {
				if (h.pos.distanceTo(pos) > 24 + type.w / 2) d.amount *= 0.3f;
				boolean own = false; for (Unit u : match.units()) if (u.alive() && u.team == h.team && (u.kind == UnitKind.MINION || u instanceof Boss) && u.dist(this) < 22) { own = true; break; }
				if (!own) d.amount *= 0.3f;
				if (d.type == Dmg.Type.DOT) d.amount *= 0.5f;
			}
		}
		if (match.tick > 18 * 1200) d.amount *= 1.5f;
		if (type == Type.BELL) d.amount = Math.min(d.amount, hp - maxHp * (3 - cracks) / 4f + 0.01f); // one crack at a time
	}

	@Override protected void afterHurt(Dmg d) {
		if (match.tick % 4 == 0) match.sound(type == Type.BELL ? "dzwon.trafienie" : "budowla.trafienie", d.at, 0.6f, 1);
		if (type == Type.BELL && hp > 0 && hp <= maxHp * (3 - cracks) / 4f + 0.05f) crack();
	}

	private void crack() {
		cracks++; aux[2] = cracks; play("crack_" + cracks); status.add(Status.Type.INVULNERABLE, "crack", 1, 80);
		match.event("dzwon_peka", team, "" + cracks); match.fx("bell.crack", this, center(), Vec3.ZERO, cracks, 0);
		for (Unit u : match.combat.enemiesIn(this, center(), 14)) { match.combat.deal(this, u, u.kind == UnitKind.MINION ? 400 : 40, Dmg.Type.STRUCTURE, "dzwon", u.center(), false); Hero.knock(u, pos, 7, 0.45); }
	}

	@Override protected void onDeath(Dmg d) { dead = true; play("death"); clearBlocks(); match.fx("structure.break", this, center(), Vec3.ZERO, type.w, type.h); match.sound("budowla.upadek", center(), 2, 1); }
}
