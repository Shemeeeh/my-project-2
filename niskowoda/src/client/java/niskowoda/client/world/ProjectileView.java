package niskowoda.client.world;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.ProjectileLook;

/** Client copy of a flying projectile: flies by the same rules between the server's messages. */
public final class ProjectileView {
	public final int id; public String kind; public int owner; public Vec3 pos, prev, vel; public double gravity, drag; public int life, age; public float size; public int data, homing; public double turn; public ProjectileLook look;
	/** Free storage for the look, for example a trail. */
	public Object state;

	public ProjectileView(int id) { this.id = id; }

	public UnitView source() { return World.unit(owner); }
	public Vec3 at(float pt) { return prev.lerp(pos, pt); }
	public Vec3 dir() { return vel.lengthSqr() < 1e-8 ? new Vec3(0, 0, 1) : vel.normalize(); }

	boolean tick() {
		prev = pos; age++; UnitView h = homing == 0 ? null : World.unit(homing); if (h != null) { double sp = vel.length(); vel = vel.normalize().scale(1 - turn).add(h.center(1).subtract(pos).normalize().scale(turn)).normalize().scale(sp); }
		vel = vel.add(0, -gravity, 0); if (drag > 0) vel = vel.scale(1 - drag); pos = pos.add(vel); if (look != null) look.tick(this); return age > life + 10;
	}
}
