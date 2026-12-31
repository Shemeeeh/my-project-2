package niskowoda.hero.pomalu;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Combat;
import niskowoda.core.Deployable;
import niskowoda.core.Dmg;
import niskowoda.core.Projectile;
import niskowoda.core.Unit;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.match.Match;
import niskowoda.match.TempBlocks;

/** One borrowed block on its way: out of its hole, through the paw and the air, and back in a straight line. */
final class Loan {
	enum Kind { PLAIN, STONE, WOOD, CORAL }
	private enum Phase { HELD, THROWN, LYING, WAKING, RETURNING, RIDDEN, LANDING, PAID }

	static final float HIT = 55, STONE_EXTRA = 10, BACK = 35, SPLASH = 2.5f;
	static final double THROW = 1.4, WOOD_THROW = 1.8, DROP = 0.055;
	/** Ticks until a block goes home by itself. */
	private static final int WAIT = 80;
	private static final double HOME = 1.4;

	final BlockState state; final Kind kind; final Vec3 hole;
	private final PomaluKit kit; private final Hero h; private final Match m;
	private final TempBlocks.Group dug;
	/** The hole on the ground: a = block, b = 0 in the paw, 1 out, 2 coming. */
	private final Zone mark;
	private Phase phase = Phase.HELD; private Zone lying; private Projectile flying; private Deployable body; private Vec3 at; private int next; private boolean turn;

	private Loan(PomaluKit kit, BlockPos cell) {
		this.kit = kit; h = kit.h; m = kit.m; state = m.level.getBlockState(cell); kind = kind(state); hole = Vec3.atBottomCenterOf(cell).add(0, 1, 0); at = hole;
		// a barrier looks like a real hole, but nobody trips over it
		dug = m.blocks.place(cell, Blocks.BARRIER.defaultBlockState(), 20 * 600, null);
		mark = m.zone(h, "pomalu.dziura", hole, 0.7f, 1_000_000).data(Block.getId(state), 0).spawn();
	}

	/** Takes the loose block closest to a point, or returns null where the ground must not be touched. */
	static Loan dig(PomaluKit kit, Vec3 near) {
		Match m = kit.m; BlockPos o = BlockPos.containing(near.x, near.y - 0.4, near.z), best = null; double bd = 1e9;
		for (int x = -2; x <= 2; x++) for (int z = -2; z <= 2; z++) for (int y = 1; y >= -2; y--) {
			BlockPos p = o.offset(x, y, z); double d = p.distToCenterSqr(near.x, near.y - 0.5, near.z);
			if (d < bd && !m.blocks.changed(p) && !m.arena.isProtected(p) && Ground.loose(m.level, p)) { bd = d; best = p; }
		}
		return best == null ? null : new Loan(kit, best);
	}

	private static Kind kind(BlockState s) {
		if (s.is(BlockTags.LOGS) || s.is(BlockTags.PLANKS)) return Kind.WOOD;
		String id = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
		if (id.contains("coral") || id.contains("reef")) return Kind.CORAL;
		if (id.contains("wood") || id.contains("plank") || id.contains("deck")) return Kind.WOOD;
		for (String soft : List.of("sand", "gravel", "clay", "mud", "terracotta", "plaster", "snow", "salt", "silt")) if (id.contains(soft)) return Kind.PLAIN;
		return Kind.STONE;
	}

	int stateId() { return Block.getId(state); }
	boolean out() { return phase == Phase.THROWN || phase == Phase.LYING; }
	boolean paid() { return phase == Phase.PAID; }

	private void mark(int b) { if (mark.dead) return; mark.b = b; m.sendZone(mark); }

	// ---------------------------------------------------------------- out

	void hurl(Vec3 from, float range) {
		boolean wood = kind == Kind.WOOD; double speed = wood ? WOOD_THROW : THROW; phase = Phase.THROWN; mark(1);
		Vec3 v = PomaluKit.arc(from, h.aimPoint(wood ? range * 1.36 : range), speed, DROP);
		flying = m.projectile(h, "pomalu.rzut", from, v).radius(0.5).gravity(DROP).life(70).data(mark.id)
			.onUnit((p, hit) -> { hits(hit, v); lie(hit.at()); })
			.onBlock((p, b) -> { Vec3 q = b.getLocation().add(b.getDirection().getStepX() * 0.5, b.getDirection().getStepY() * 0.1, b.getDirection().getStepZ() * 0.5); splash(q, null); lie(q); })
			.onExpire(p -> lie(p.pos)).spawn();
	}

	private void hits(Combat.Hit hit, Vec3 v) {
		kit.combat.weapon(h, hit.unit(), HIT + (kind == Kind.STONE ? STONE_EXTRA : 0), "pomalu.rzut", hit.at(), hit.weak());
		m.fx("pomalu.trafia", hit.unit(), hit.at(), v, stateId(), 0); m.sound("pomalu.impact", hit.at(), 1, 1); splash(hit.at(), hit.unit());
	}

	private void splash(Vec3 c, Unit not) {
		if (kind != Kind.CORAL) return; m.fx("pomalu.rozprysk", null, c, Vec3.ZERO, SPLASH, stateId());
		for (Unit u : kit.combat.enemiesIn(h, c, SPLASH)) if (u != not) kit.combat.weapon(h, u, HIT * 0.6f, "pomalu.rzut", u.center(), false);
	}

	private void lie(Vec3 p) {
		Vec3 g = m.ground(p); at = g.add(0, 0.36, 0); flying = null; phase = Phase.LYING; next = m.tick + WAIT;
		lying = m.zone(h, "pomalu.blok", at, 0.7f, WAIT + 40).data(mark.id, (float) Math.max(0, p.y - at.y)).spawn();
		kit.blockSound(state, at, true, 0.7f, 0.8f);
		if (p.y - g.y > 12 || m.combat.clip(at.add(0, 0.5, 0), at.add(0, -1.5, 0)) == null) { giveBack(0); return; } // over an abyss
		target(g);
	}

	/** Enemies can shoot the block to pieces from the moment it lies down. */
	private void target(Vec3 feet) {
		if (body != null) return; body = new Deployable(h, "", feet, 40 * (1 + 0.06f * (h.level - 1)), 0).size(1, 1).onKilled(this::crumble).spawn();
	}

	private void crumble(Dmg d) { m.fx("pomalu.kruszy", null, body.pos.add(0, 0.5, 0), Vec3.ZERO, stateId(), 0); kit.blockSound(state, body.pos, false, 1, 0.9f); close(); }

	// ---------------------------------------------------------------- back

	/** Sends the block home; it shakes itself awake first. */
	void giveBack(int delay) {
		if (!out()) return;
		if (phase == Phase.THROWN) { at = flying.pos; flying.end(at, 0); flying = null; target(at.add(0, -0.5, 0)); launch(); return; }
		phase = Phase.WAKING; next = m.tick + delay + 4; lying.b = -(delay + 4); m.sendZone(lying); mark(2);
	}

	private void launch() {
		drop(); phase = Phase.RETURNING; mark(2); Hero via = kit.notched(at);
		flying = m.projectile(h, "pomalu.zwrot", at.add(0, 0.55, 0), Vec3.ZERO).ghost().radius(0.65).pierce(99).data(mark.id)
			.onUnit((p, hit) -> {
				kit.combat.weapon(h, hit.unit(), BACK, "pomalu.zwrot", hit.at(), false); m.fx("pomalu.zahacza", hit.unit(), hit.at(), p.vel, stateId(), 0); m.sound("pomalu.impact", hit.at(), 0.8f, 1.25f);
				if (hit.unit() == p.homing) { kit.cut(); turn = true; }
			})
			.onTick(p -> { if (turn || p.homing != null && (kit.notched(p.pos) != p.homing || p.age > 45)) { turn = false; straight(p); p.resync(); } if (body != null) body.pos = p.pos.add(0, -0.5, 0); })
			.onExpire(p -> land());
		if (via != null) { flying.vel = via.center().subtract(flying.pos).normalize().scale(HOME); flying.home(via, 0.55).life(200); } else straight(flying);
		flying.spawn(); m.sound("pomalu.secondary", at, 0.6f, 1.2f);
	}

	private void straight(Projectile p) {
		p.homing = null; Vec3 d = hole.add(0, 0.6, 0).subtract(p.pos); int n = Math.max(3, (int) Math.ceil(d.length() / HOME)); p.vel = d.scale(1.0 / n); p.life = p.age + n;
	}

	/** Above its hole: drops in two ticks later, so that everybody sees it go in. */
	private void land() { phase = Phase.LANDING; next = m.tick + 2; flying = null; m.fx("pomalu.wraca", h, hole, Vec3.ZERO, stateId(), 0); m.sound("pomalu.impact", hole, 0.9f, 0.7f); }

	void tick() {
		if (dug.alive() && dug.until < m.tick + 40) dug.until = m.tick + 20 * 60;
		if (phase != Phase.LYING && phase != Phase.WAKING && phase != Phase.LANDING || m.tick < next) return;
		if (phase == Phase.LYING) giveBack(0);
		else if (phase == Phase.WAKING) launch();
		else { kit.blockSound(state, hole, true, 1, 0.75f); close(); kit.paid(); }
	}

	/** Is an enemy hero, or a crowd of creatures, standing on the way home right now? */
	boolean crosses() {
		Vec3 d = hole.subtract(at); double len = d.length(); if (phase != Phase.LYING || len < 1) return false; int n = 0;
		for (Unit u : m.units()) if (h.hostile(u) && !u.model.isEmpty() && Combat.rayCapsule(at.add(0, 0.5, 0), d.scale(1 / len), len, u.pos.add(0, 0.5, 0), u.center(), 1.1) >= 0) n += u instanceof Hero ? 2 : 1;
		return n >= 2;
	}

	// ---------------------------------------------------------------- riding

	/** Can he catch this block from here? A flying one is easier to reach than one that still lies there. */
	boolean near(Vec3 p) {
		if (hole.distanceToSqr(p) < 20) return false; Vec3 q = phase == Phase.RETURNING && flying != null ? flying.pos : at;
		double r = phase == Phase.RETURNING || phase == Phase.WAKING ? 3.2 : phase == Phase.LYING ? 2.3 : -1; return r > 0 && q.distanceToSqr(p.add(0, 1, 0)) < r * r;
	}

	void ride() { drop(); if (flying != null) { flying.end(flying.pos, 0); flying = null; } if (body != null) { body.finish(); body = null; } phase = Phase.RIDDEN; mark(2); }

	/** The ride is over: into the hole, or on without him when something stopped them. */
	void rideEnds(Vec3 where) { if (phase != Phase.RIDDEN) return; if (where.distanceToSqr(hole) < 9) land(); else { at = where.add(0, 1, 0); target(where); launch(); } }

	// ---------------------------------------------------------------- end

	private void drop() { if (lying != null) { lying.end(); lying = null; } }

	/** Puts the ground back at once. */
	void close() {
		if (paid()) return; phase = Phase.PAID; drop(); if (flying != null) { flying.end(flying.pos, 0); flying = null; } if (body != null) body.finish();
		m.blocks.remove(dug); mark.end();
	}
}
