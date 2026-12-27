package niskowoda.core;

import java.util.function.Consumer;
import net.minecraft.world.phys.Vec3;
import niskowoda.match.Match;

/** An area on the ground (or in the air) with a client-side look and server-side rules. */
public final class Zone {
	public final Match match; public final int id; public final Unit src; public final Team team;
	/** Visual kind, registered on the client. */
	public final String kind;
	public Vec3 pos; public float radius; public float yaw; public float a, b;
	public int ticks, age; public boolean dead;
	/** Gravity for heroes inside, 1 = normal. */
	public float gravity = 1;
	/** Smoke: nobody sees further than {@link #SMOKE_DEPTH} blocks through it. */
	public boolean opaque;
	public static final double SMOKE_DEPTH = 3;
	/** When set, the zone is a ball-shaped wall: no shot crosses its surface in either direction, and shots of enemies hurt this unit. */
	public Unit barrier;
	private Consumer<Zone> onTick, onEnd;

	public Zone(Match match, Unit src, String kind, Vec3 pos, float radius, int ticks) {
		this.match = match; this.src = src; this.team = src == null ? Team.NEUTRAL : src.team; this.kind = kind; this.pos = pos; this.radius = radius; this.ticks = ticks; this.id = match.nextId();
	}

	public Zone yaw(float y) { yaw = y; return this; }
	/** Free numbers for the visual, for example length and width of a strip. */
	public Zone data(float a, float b) { this.a = a; this.b = b; return this; }
	public Zone gravity(float g) { gravity = g; return this; }
	public Zone opaque() { opaque = true; return this; }
	public Zone barrier(Unit health) { barrier = health; return this; }
	public Zone onTick(Consumer<Zone> c) { onTick = c; return this; }
	public Zone onEnd(Consumer<Zone> c) { onEnd = c; return this; }
	public Zone spawn() { match.addZone(this); return this; }

	public void tick() {
		if (dead) return;
		if (onTick != null) onTick.accept(this);
		if (++age >= ticks && !dead) end();
	}

	/** Ends it and runs the end hook. */
	public void end() { if (dead) return; dead = true; if (onEnd != null) onEnd.accept(this); match.endZone(this); }

	/** Ends it without the end hook. */
	public void cancel() { if (dead) return; dead = true; match.endZone(this); }

	public void moveTo(Vec3 p) { pos = p; match.sendZone(this); }

	/** Length of the part of a line that runs through a ball. */
	public static double inside(Vec3 a, Vec3 b, Vec3 c, double r) {
		Vec3 d = b.subtract(a), f = a.subtract(c); double len = d.length(); if (len < 1e-6) return 0;
		double p = f.dot(d) / len, q = p * p - f.lengthSqr() + r * r; if (q <= 0) return 0;
		q = Math.sqrt(q); return Math.max(0, Math.min(len, -p + q) - Math.max(0, -p - q));
	}

	/** Point inside a strip that starts at pos and runs along yaw; a = length, b = width. */
	public boolean inStrip(Vec3 p, double height) {
		Vec3 d = p.subtract(pos); Vec3 f = Unit.dir(yaw, 0), r = Unit.dir(yaw + 90, 0);
		double along = d.dot(f), side = d.dot(r);
		return along >= -0.4 && along <= a + 0.4 && Math.abs(side) <= b / 2 + 0.4 && d.y > -1.2 && d.y < height;
	}
}
