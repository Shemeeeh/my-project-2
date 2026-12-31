package niskowoda.hero.pomalu;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Body;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.match.Match;
import niskowoda.match.TempBlocks;

/** Dywan: a strip of ground slides to Pomalu with everybody on it, and slides back a little later. */
final class Carpet {
	private record Rider(Unit unit, Vec3 way) {}

	private final PomaluKit kit; private final Hero h; private final Match m; private final Vec3 feet; private final float yaw; private final Vec3 ahead; private final List<BlockPos> cells; private final List<Rider> riders = new ArrayList<>();
	private TempBlocks.Group taken; private double last;

	Carpet(PomaluKit kit) {
		this.kit = kit; h = kit.h; m = kit.m; feet = m.ground(h.pos.add(0, 0.3, 0)); yaw = h.yaw; ahead = Unit.dir(yaw, 0); cells = Ground.strip(m.level, feet, yaw);
		m.zone(h, "pomalu.dywan", feet, (float) Ground.FAR, Ground.TELL + Ground.PULL + Ground.STAY + Ground.BACK).yaw(yaw).data((float) Ground.FAR, (float) (Ground.HALF * 2)).onTick(this::tick).onEnd(z -> { if (taken != null) m.blocks.remove(taken); }).spawn();
	}

	boolean empty() { return cells.isEmpty(); }

	private void tick(Zone z) {
		if (z.age < Ground.TELL && (h.dead || h.status.stunned())) { z.end(); return; }
		if (z.age == Ground.TELL) pull(); else if (z.age == Ground.TELL + Ground.PULL + Ground.STAY) back();
		double now = Ground.pulled(z.age + 1), step = now - last; last = now;
		if (step != 0) for (Rider r : riders) if (r.unit.alive() && !(r.unit instanceof Hero)) Body.move(r.unit, r.way.scale(step), 1.05);
	}

	private void pull() {
		Map<BlockPos, BlockState> what = new HashMap<>(); double covered = Ground.FAR - Ground.SLIDE;
		// the near part stays covered by the strip, the far part is an open trench
		for (BlockPos p : cells) what.put(p, Ground.along(feet, yaw, Vec3.atCenterOf(p)) < covered ? Blocks.BARRIER.defaultBlockState() : null);
		taken = Pit.replace(m, what, 20 * 20);
		m.fx("pomalu.szarpie", h, feet, ahead, yaw, 0); m.sound("pomalu.a3", feet.add(ahead.scale(4)), 1.2f, 1);
		collect(0, -Ground.SLIDE, Ground.PULL);
		for (Rider r : riders) if (h.hostile(r.unit)) kit.combat.ability(h, r.unit, 30, "pomalu.dywan");
	}

	private void back() { m.sound("pomalu.secondary", feet.add(ahead.scale(4)), 1.2f, 0.7f); collect(Ground.SLIDE, Ground.SLIDE, Ground.BACK); }

	/** Finds everybody who stands on the strip and takes them along. Who is in the air at that moment stays. */
	private void collect(double moved, double way, int ticks) {
		riders.clear();
		for (Unit u : m.units()) {
			if (u == h || !Pit.walks(u) || u.isBoss() || !u.onGround || Math.abs(u.pos.y - feet.y) > 2.2 || !Ground.onStrip(feet, yaw, u.pos, moved)) continue;
			if (h.team.enemyOf(u.team) && (u.status.has(Status.Type.UNSTOPPABLE) || u.status.has(Status.Type.INVULNERABLE))) continue;
			double s = Ground.along(feet, yaw, u.pos), go = way < 0 ? Math.min(0, Math.max(2.6 - s, way)) : way; Vec3 d = ahead.scale(go); riders.add(new Rider(u, d.scale(1 / (way < 0 ? 1.0 : -1.0))));
			if (!(u instanceof Hero t)) continue; Vec3 from = t.pos; double start = moved > 0 ? Ground.TELL + Ground.PULL + Ground.STAY : Ground.TELL;
			t.path(ticks, i -> { double e = Ground.pulled(start + i + 1); return from.add(d.scale(moved > 0 ? 1 - e : e)).add(0, 0.06, 0); }, 0.15f, null);
		}
	}
}
