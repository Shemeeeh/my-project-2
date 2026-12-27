package niskowoda.core;

import java.util.List;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/** Walking physics for units without a vanilla body: bots, minions, bosses. Tuned to match a vanilla player. */
public final class Body {
	public static final double GRAVITY = 0.08, JUMP = 0.42;

	private Body() {}

	/** Moves with collisions and automatic step-up. Returns the real movement. */
	public static Vec3 move(Unit u, Vec3 motion, double step) {
		AABB box = u.box();
		Vec3 got = Entity.collideBoundingBox(CollisionContext.empty(), motion, box, u.match.level, List.of());
		boolean blockedX = got.x != motion.x, blockedZ = got.z != motion.z, landed = got.y != motion.y && motion.y < 0;
		if (step > 0 && (landed || u.onGround) && (blockedX || blockedZ)) {
			Vec3 up = Entity.collideBoundingBox(CollisionContext.empty(), new Vec3(0, step, 0), box, u.match.level, List.of());
			AABB raised = box.move(up);
			Vec3 flat = Entity.collideBoundingBox(CollisionContext.empty(), new Vec3(motion.x, 0, motion.z), raised, u.match.level, List.of());
			if (flat.horizontalDistanceSqr() > got.horizontalDistanceSqr() + 1e-7) {
				Vec3 down = Entity.collideBoundingBox(CollisionContext.empty(), new Vec3(0, -up.y - 0.01, 0), raised.move(flat), u.match.level, List.of());
				got = new Vec3(flat.x, up.y + down.y, flat.z);
				landed = true; blockedX = got.x != motion.x; blockedZ = got.z != motion.z;
			}
		}
		u.pos = u.pos.add(got);
		u.onGround = landed;
		u.vel = new Vec3(blockedX ? 0 : u.vel.x, landed || got.y != motion.y && motion.y > 0 ? 0 : u.vel.y, blockedZ ? 0 : u.vel.z);
		return got;
	}

	/**
	 * One tick of vanilla-like walking.
	 * @param wish wanted horizontal direction, length 0..1
	 * @param speed blocks per second at full input
	 */
	public static void walk(Unit u, Vec3 wish, double speed, boolean jump, double jumpPower, double gravityMul, double step, double airControl) {
		double perTick = speed / 20;
		double friction = u.onGround ? 0.546 : 0.91;
		// Steady speed is accel / (1 - friction), so this reaches exactly the wanted speed, on the ground and in the air.
		double accel = perTick * (1 - friction) * (u.onGround ? 1 : airControl);
		Vec3 v = u.vel;
		if (u.onGround && jump) v = new Vec3(v.x, jumpPower, v.z);
		v = v.add(wish.x * accel, 0, wish.z * accel);
		u.vel = v;
		move(u, v, jump ? 0 : step);
		v = u.vel;
		u.vel = new Vec3(v.x * friction, (v.y - GRAVITY * gravityMul) * 0.98, v.z * friction);
	}

	public static void walk(Unit u, Vec3 wish, double speed, boolean jump, double jumpPower, double gravityMul, double step) { walk(u, wish, speed, jump, jumpPower, gravityMul, step, 1); }
}
