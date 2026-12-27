package niskowoda.client.fx;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.ProjectileView;

/** How one kind of projectile looks. One shared object per kind; keep per-projectile things in {@code p.state}. */
public interface ProjectileLook {
	default void start(ProjectileView p) {}
	/** Every client tick (20 per second): leave particles here. */
	default void tick(ProjectileView p) {}
	/** Every frame. */
	default void draw(ProjectileView p, Draw d, float pt) {}
	/** how: 0 faded, 1 hit a unit, 2 hit a block, 3 destroyed */
	default void end(ProjectileView p, Vec3 at, int how) {}
}
