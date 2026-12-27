package niskowoda.client.world;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.ZoneLook;
import niskowoda.core.Team;

/** Client copy of an area effect. */
public final class ZoneView {
	public final int id; public String kind; public Team team; public int owner; public Vec3 pos, prev; public float radius, yaw, a, b; public int ticks, age; public ZoneLook look; public Object state; public boolean ended;

	public ZoneView(int id) { this.id = id; }

	public Vec3 at(float pt) { return prev.lerp(pos, pt); }
	/** Age in ticks with fraction. */
	public float time(float pt) { return age + pt; }
	/** 0 at the start, 1 at the end. */
	public float progress(float pt) { return ticks <= 0 ? 1 : Math.min(1, (age + pt) / ticks); }
	public boolean enemy() { return team != World.team; }

	boolean tick() { prev = pos; age++; if (look != null) look.tick(this); return ended || age > ticks + 20; }
}
