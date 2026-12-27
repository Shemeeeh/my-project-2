package niskowoda.client.fx;

import niskowoda.client.world.UnitView;

/** Draws a placed object by code instead of its model; registered with {@link Looks#onUnit}. Keep per-unit things in {@code u.data}. */
public interface UnitLook {
	void draw(UnitView u, Draw d, float pt);
}
