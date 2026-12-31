package niskowoda.core;

import java.util.HashSet;
import java.util.Set;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.function.Predicate;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.match.Match;

/**
 * A server-side projectile. The client gets its start values once and flies its own copy, so keep changes of course rare;
 * after changing pos or vel call {@link #resync()}.
 * Built with chained calls: {@code match.projectile(hero, "hopsa.pestka", from, vel).radius(.25).life(20).onUnit(...).spawn()}.
 */
public final class Projectile {
	public final Match match;
	public final int id;
	public final Unit src;
	/** Visual kind, registered on the client. */
	public final String kind;
	public Vec3 pos, vel;
	public double radius = 0.25, gravity = 0, drag = 0;
	public int life = 40, age;
	public int pierce = 0, bounces = 0;
	public float bounceKeep = 0.7f;
	/** Can be destroyed by enemy fire when above zero. */
	public float hp = 0;
	/** Size and free data for the visual. */
	public float size = 1; public int data;
	public boolean dead;
	private boolean ghost;
	public Unit homing; public double homingTurn = 0;
	/** Other units can use it as a target of area effects (gusts) when true. */
	public boolean pushable = true;
	public Object userData;
	private Predicate<Unit> filter; private boolean picky;
	private BiConsumer<Projectile, Combat.Hit> onUnit;
	private BiConsumer<Projectile, BlockHitResult> onBlock;
	private Consumer<Projectile> onExpire, onTick;
	private final Set<Integer> hit = new HashSet<>();

	public Projectile(Match match, Unit src, String kind, Vec3 pos, Vec3 velPerTick) {
		this.match = match; this.src = src; this.kind = kind; this.pos = pos; this.vel = velPerTick; this.id = match.nextId();
		this.filter = u -> src == null || src.hostile(u);
	}

	public Projectile radius(double r) { radius = r; return this; }
	public Projectile gravity(double perTick) { gravity = perTick; return this; }
	public Projectile drag(double d) { drag = d; return this; }
	public Projectile life(int ticks) { life = ticks; return this; }
	public Projectile pierce(int n) { pierce = n; return this; }
	/** Flies through blocks. */
	public Projectile ghost() { ghost = true; return this; }
	public Projectile bounce(int n, float keep) { bounces = n; bounceKeep = keep; return this; }
	public Projectile size(float s) { size = s; return this; }
	public Projectile data(int d) { data = d; return this; }
	public Projectile hp(float h) { hp = h; return this; }
	public Projectile home(Unit u, double turn) { homing = u; homingTurn = turn; return this; }
	public Projectile filter(Predicate<Unit> f) { filter = f; picky = true; return this; }
	/** Called for each unit it touches (once per unit). */
	public Projectile onUnit(BiConsumer<Projectile, Combat.Hit> c) { onUnit = c; return this; }
	/** Called when it hits a block and has no bounces left. Without it the projectile just ends. */
	public Projectile onBlock(BiConsumer<Projectile, BlockHitResult> c) { onBlock = c; return this; }
	/** Called when its time runs out. */
	public Projectile onExpire(Consumer<Projectile> c) { onExpire = c; return this; }
	public Projectile onTick(Consumer<Projectile> c) { onTick = c; return this; }

	public Projectile spawn() { match.addProjectile(this); return this; }

	/** Tells clients about a new position and speed. */
	public void resync() { match.sendProjectile(this); }

	public void end(Vec3 at, int how) { if (dead) return; dead = true; match.endProjectile(this, at, how); }

	public void hurt(Unit by, float dmg) { if (hp <= 0 || dead) return; hp -= dmg; if (hp <= 0) end(pos, 3); }

	public void tick() {
		age++;
		if (onTick != null) { onTick.accept(this); if (dead) return; }
		if (homing != null && homing.alive()) {
			double sp = vel.length();
			Vec3 want = homing.center().subtract(pos).normalize();
			vel = vel.normalize().scale(1 - homingTurn).add(want.scale(homingTurn)).normalize().scale(sp);
		}
		vel = vel.add(0, -gravity, 0);
		if (drag > 0) vel = vel.scale(1 - drag);
		double left = 1;
		for (int guard = 0; guard < 4 && left > 1e-4 && !dead; guard++) {
			Vec3 step = vel.scale(left), next = pos.add(step);
			double len = step.length();
			if (len < 1e-6) break;
			Vec3 dir = step.scale(1 / len);
			BlockHitResult b = ghost ? null : match.combat.clip(pos, next);
			Combat.Wall glass = match.combat.wall(pos, b == null ? next : b.getLocation());
			double max = glass != null ? glass.dist() : b == null ? len : b.getLocation().distanceTo(pos);
			match.combat.breakFriendly(src, pos, dir, max, radius);
			// Units first, nearest first. No rewind: projectiles are meant to be dodged.
			while (!dead) {
				Combat.Hit best = null;
				for (Unit u : match.units()) {
					if (!u.alive() || !u.targetable() || hit.contains(u.id) || !filter.test(u)) continue;
					if (u.pos.distanceToSqr(pos) > (len + 10) * (len + 10)) continue;
					Combat.Hit h = Combat.test(u, u.pos, u.yaw, pos, dir, max, radius);
					if (h != null && (best == null || h.dist() < best.dist())) best = h;
				}
				if (best == null) break;
				hit.add(best.unit().id); best.unit().touched(best.at());
				if (onUnit != null) onUnit.accept(this, best);
				if (!dead && pierce-- <= 0) end(best.at(), 1);
			}
			if (dead) return;
			if (glass != null) {
				pos = glass.at(); Unit w = glass.zone().barrier;
				if (onUnit != null && src != null && src.team.enemyOf(w.team) && (!picky || filter.test(w))) onUnit.accept(this, new Combat.Hit(w, pos, max, false));
				end(pos, 2); return;
			}
			if (b != null) {
				if (bounces > 0) {
					bounces--;
					Vec3 n = new Vec3(b.getDirection().getStepX(), b.getDirection().getStepY(), b.getDirection().getStepZ());
					vel = vel.subtract(n.scale(2 * vel.dot(n))).scale(bounceKeep);
					pos = b.getLocation().add(n.scale(0.05));
					left *= 1 - max / len;
					hit.clear();
					resync();
					continue;
				}
				pos = b.getLocation(); Unit wall = match.blocks.unitAt(b.getBlockPos());
				if (wall != null && filter.test(wall) && hit.add(wall.id) && onUnit != null) { onUnit.accept(this, new Combat.Hit(wall, pos, max, false)); if (dead) return; }
				if (onBlock != null) onBlock.accept(this, b);
				end(pos, 2);
				return;
			}
			pos = next; left = 0;
		}
		if (!dead && age >= life) { if (onExpire != null) onExpire.accept(this); end(pos, 0); }
	}

	public void forget(Unit u) { hit.remove(u.id); }
}
