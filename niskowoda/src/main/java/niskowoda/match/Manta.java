package niskowoda.match;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;
import niskowoda.hero.Input;

/** Flying ray that carries up to two heroes from the base to their lane. Waits at its dock, flies, drops the riders, comes back. aux[0] = riders. */
public final class Manta extends Unit {
	private final Arena.Track track; public final int lane; private double s; private int state, wait; private final List<Hero> riders = new ArrayList<>(); private int boardAt = -1;
	Manta(Match m, Team team, int lane, Arena.Track t) { super(m, UnitKind.DEPLOYABLE, team, "plaszczka", t.at(0)); track = t; this.lane = lane; width = 3.4f; height = 0.8f; hp = maxHp = 1; face(1); }
	@Override public boolean targetable() { return false; }
	private void face(double ahead) { Vec3 d = track.at(s + ahead).subtract(track.at(s)); if (d.horizontalDistanceSqr() > 1e-6) { yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)); pitch = (float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())); } }
	public boolean docked() { return state == 0; }
	@Override public void tick() {
		prevPos = pos;
		if (state == 0) {
			for (Hero h : match.heroes) if (h.team == team && !h.dead && riders.size() < 2 && !riders.contains(h) && h.carrier == null && h.pos.distanceToSqr(pos) < 6.5) {
				if (riders.isEmpty()) boardAt = match.tick; riders.add(h); h.attach(this, new Vec3(riders.size() == 1 ? 0 : 0, 0.75, riders.size() == 1 ? 0.5 : -0.9), 600, null); match.sound("plaszczka.wsiadanie", pos, 1, 1);
			}
			if (!riders.isEmpty() && (riders.size() == 2 || match.tick - boardAt > 24)) { state = 1; play("start"); match.sound("plaszczka.lot", pos, 1, 1); }
		} else if (state == 1) {
			double len = track.length(), v = Math.min(1.15, 0.2 + s * 0.06); v = Math.min(v, 0.3 + (len - s) * 0.08); s += v; face(1.5); pos = track.at(s);
			for (Hero h : new ArrayList<>(riders)) if (h.carrier != this || h.in.pressed(Input.JUMP) && s > 12) { riders.remove(h); if (h.carrier == this) drop(h); }
			if (s >= len - 0.3) { for (Hero h : riders) if (h.carrier == this) drop(h); riders.clear(); state = 2; wait = match.tick + 50; play("leave"); }
			else if (riders.isEmpty()) { state = 2; wait = match.tick + 30; play("leave"); }
		} else if (match.tick >= wait) { s = 0; pos = prevPos = track.at(0); face(1); state = 0; play("spawn"); }
		aux[0] = riders.size();
	}
	private void drop(Hero h) { h.detach(); h.status.add(Status.Type.FLOAT, "manta", 1, 50); h.launch(lookFlat().scale(0.45).add(0, 0.25, 0)); }
}
