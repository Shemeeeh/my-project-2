package niskowoda.client.fx;

import niskowoda.client.world.ZoneView;

/** How one kind of zone looks. One shared object per kind; keep per-zone things in {@code z.state}. */
public interface ZoneLook {
	default void start(ZoneView z) {}
	default void tick(ZoneView z) {}
	default void draw(ZoneView z, Draw d, float pt) {}
	default void end(ZoneView z) {}
}
