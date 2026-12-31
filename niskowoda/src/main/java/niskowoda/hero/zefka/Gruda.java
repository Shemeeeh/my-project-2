package niskowoda.hero.zefka;

import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Body;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/**
 * The stone while Zefka is somewhere else: sits where he was left, or runs to the nearest friend and clings to his back.
 * Wears the model "zefka" with variant 1, the client then hides the kite. aux[0]: 0 sits, 1 runs, 2 clings. Whatever hurts him hurts her by half.
 */
final class Gruda extends Unit {
	static final int SITS = 0, RUNS = 1, CLINGS = 2;
	private static final Vec3 SEAT = new Vec3(0, 0.75, -0.42);

	private final Hero owner; private final ZefkaKit kit; private final int runUntil;
	private int state; private Vec3 lastPos;
	Hero host;

	Gruda(Hero owner, ZefkaKit kit, boolean runs) {
		super(owner.match, UnitKind.DEPLOYABLE, owner.team, "zefka", owner.pos);
		this.owner = owner; this.kit = kit; variant = 1; width = 0.95f; height = 1.2f; shapes = List.of(HitShape.body(0, 1.25, 0.46)); hp = maxHp = owner.maxHp; yaw = owner.yaw; onGround = owner.onGround; lastPos = pos;
		state = runs ? RUNS : SITS; runUntil = match.tick + 50;
	}

	@Override public void tick() {
		prevPos = pos; aux[0] = state;
		if (!owner.alive()) { removed = true; return; }
		if (state == RUNS || state == CLINGS && !host.alive()) seek();
		if (state == CLINGS) { Vec3 f = host.lookFlat(); pos = host.pos.add(f.scale(SEAT.z)).add(0, host.height * SEAT.y - 0.35, 0); yaw = host.yaw; return; }
		Vec3 wish = Vec3.ZERO;
		if (state == RUNS && host != null) wish = new Vec3(host.pos.x - pos.x, 0, host.pos.z - pos.z).normalize();
		if (wish.lengthSqr() > 0.1) yaw = (float) Math.toDegrees(Math.atan2(-wish.x, wish.z));
		boolean stuck = match.tick % 4 == 0 && pos.distanceToSqr(lastPos) < 0.3; if (match.tick % 4 == 0) lastPos = pos;
		Body.walk(this, wish, 9.5, stuck && state == RUNS, 0.55, 1, 1.3);
	}

	/** Nearest living friend; without one he just sits down. */
	private void seek() {
		host = null; double best = 1e9;
		for (Hero h : owner.allies()) if (h.alive() && h.dist(this) < best) { best = h.dist(this); host = h; }
		if (host == null) { state = SITS; return; }
		if (best > 1.7 && match.tick < runUntil) { state = RUNS; return; }
		state = CLINGS; match.fx("zefka.cling", host, host.pos); match.sound("zefka.step", host.center(), 1, 0.8f);
		kit.clung(host);
	}

	/** Where Zefka lands when she comes back to him. */
	Vec3 spot() { return state == CLINGS ? host.pos : pos; }

	@Override public boolean targetable() { return state != CLINGS; }

	@Override protected void beforeHurt(Dmg d) { float a = d.amount; d.amount = 0; kit.hurtThroughStone(d, a); }

	@Override public void push(Vec3 v) { if (state != CLINGS) { vel = vel.add(v.scale(0.5)); if (v.y > 0.05) onGround = false; } }
}
