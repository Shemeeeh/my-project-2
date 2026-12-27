package niskowoda.client.fx;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.UnitView;

/** One visual event from the server ({@code Match.fx}). {@code on} may be null. */
public record FxEvent(String kind, UnitView on, Vec3 at, Vec3 dir, float a, float b) {
	/** Socket of the unit, or the event's point when there is no unit. */
	public Vec3 socket(String s) { return on == null ? at : on.socket(s); }
}
