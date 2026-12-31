package niskowoda.hero.kafel;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Combat;
import niskowoda.core.Deployable;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.match.TempBlocks;

/** Kafel's table: waist-high cover eight blocks long, food for everybody around, and an empty chair for somebody who is missing. */
final class Table extends Deployable {
	private static final int LIFE = 160, CHAIR = 100, SERVE = 30;
	private static final float RADIUS = 6.5f, HP = 500, HEAL = 40;
	private final boolean alongX; private final KafelKit kit; private TempBlocks.Group wall; private Zone feast; private Hero back;

	Table(Hero owner, Vec3 at, float yaw) {
		super(owner, "kafel_stol", at, HP * (1 + 0.06f * (owner.level - 1)), LIFE); this.yaw = yaw; kit = (KafelKit) owner.kit;
		alongX = alongX(yaw); width = 4; height = 1.1f; shapes = List.of(HitShape.bar(-3.5, 0.6, 0, 3.5, 0.6, 0, 0.58));
		bait(); onTick(t -> serve()); onEnd(t -> clear());
	}

	private static boolean alongX(float yaw) { return Math.abs(Unit.dir(yaw, 0).z) > 0.5; }

	/** Middle of a row of eight blocks, one block deep. */
	static Vec3 snap(Vec3 p, float yaw) {
		double x = Math.floor(p.x), y = Math.ceil(p.y - 0.1), z = Math.floor(p.z);
		return alongX(yaw) ? new Vec3(Math.round(p.x), y, z + 0.5) : new Vec3(x + 0.5, y, Math.round(p.z));
	}

	@Override public AABB box(Vec3 p) { double x = alongX ? 4 : 0.6, z = alongX ? 0.6 : 4; return new AABB(p.x - x, p.y, p.z - z, p.x + x, p.y + 1, p.z + z); }

	/** The chair stands behind the table, on the side of the cook. */
	private Vec3 chair() { return match.ground(pos.subtract(lookFlat().scale(1.5)).add(0, 0.5, 0)); }

	void land() {
		Vec3 f = lookFlat(); AABB box = box();
		for (Unit u : match.units()) if (u.alive() && (u.kind == UnitKind.HERO || u.kind == UnitKind.MINION) && u.box().intersects(box)) u.push(f.scale(u.pos.subtract(pos).dot(f) >= 0 ? 0.45 : -0.45).add(0, 0.45, 0));
		Map<BlockPos, BlockState> row = new HashMap<>();
		for (int i = -4; i < 4; i++) { BlockPos p = BlockPos.containing(pos.x + (alongX ? i + 0.5 : 0), pos.y + 0.1, pos.z + (alongX ? 0 : i + 0.5)); if (match.level.getBlockState(p).getCollisionShape(match.level, p).isEmpty()) row.put(p, Blocks.BARRIER.defaultBlockState()); }
		wall = match.blocks.place(row, LIFE, null); match.nav.setBlocked(box, true);
		feast = match.zone(owner, "kafel.uczta", pos, RADIUS, LIFE).yaw(yaw).data(CHAIR, id).spawn();
		play("spawn"); match.fx("kafel.stol", this, pos, f, 0, 0); spawn();
	}

	private void serve() {
		int age = match.tick - bornTick; Combat c = match.combat; Vec3 mid = pos.add(0, 0.8, 0);
		if (age % 5 == 0) for (Hero a : c.allyHeroesIn(owner, mid, RADIUS, true)) a.status.add(Status.Type.REGEN, "kafel.stol", HEAL * owner.stats.healDone, 7, owner);
		if (age > 0 && age % SERVE == 0) kit.serve(mid, RADIUS);
		if (age < CHAIR || back != null) return;
		// whoever would wait longest comes back
		for (Hero a : match.heroes) if (a.team == team && a.dead && match.tick - a.lastHurtTick > 20 && a.respawnAt - match.tick > 10 && (back == null || a.respawnAt > back.respawnAt)) back = a;
		if (back == null) return;
		Vec3 at = chair(); back.respawn(); back.teleport(at); back.hp = back.maxHp / 2; back.yaw = yaw;
		feast.a = -1; feast.moveTo(pos); match.fx("kafel.wraca", back, at); match.sound("kafel.ult_end", at, 1.5f, 1);
	}

	private void clear() {
		match.blocks.remove(wall); match.nav.setBlocked(box(), false); feast.end();
		match.fx("kafel.stol_koniec", this, pos, lookFlat(), dead ? 1 : 0, alongX ? 1 : 0); match.sound(dead ? "kafel.clack" : "kafel.ult_end", center(), dead ? 1.5f : 0.8f, dead ? 0.75f : 1);
	}
}
