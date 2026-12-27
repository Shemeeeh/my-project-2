package niskowoda.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/** Timed effects on one unit. Effects with the same type and tag refresh instead of stacking. */
public final class Status {
	public enum Type {
		SLOW, HASTE, ROOT, STUN, SILENCE, GROUNDED, BURN, RESIST, VULNERABLE, WEAKEN, EMPOWER, REVEAL, UNSEEN, SMOKED, MUFFLED,
		INVULNERABLE, UNSTOPPABLE, SLOW_IMMUNE, FLOAT, REGEN, FROZEN, TRAPPED,
		/** Stunned until the time is up or somebody hurts the sleeper. */
		SLEEP
	}

	public static final class Effect {
		public final Type type; public final String tag; public float strength; public int until; public Unit src;
		Effect(Type type, String tag) { this.type = type; this.tag = tag; }
	}

	public static final class Mark { public int count; public int until; }

	private final Unit owner;
	private final List<Effect> list = new ArrayList<>();
	private final Map<String, Mark> marks = new HashMap<>();

	Status(Unit owner) { this.owner = owner; }

	/** Adds or refreshes an effect. Strength: 0.3 = 30 % for slow/haste/resist..., damage or healing per second for burn/regen. */
	public void add(Type type, String tag, float strength, int ticks, Unit src) {
		boolean hard = type == Type.STUN || type == Type.ROOT || type == Type.SLOW || type == Type.SILENCE || type == Type.GROUNDED || type == Type.FROZEN || type == Type.SLEEP;
		if (hard && (has(Type.UNSTOPPABLE) || has(Type.INVULNERABLE)) && src != null && src.team.enemyOf(owner.team)) return;
		if (type == Type.SLOW && has(Type.SLOW_IMMUNE)) return;
		if (type == Type.STUN || type == Type.ROOT || type == Type.FROZEN || type == Type.SLEEP) {
			ticks = Math.min(ticks, 30); // 1.5 s is the longest hard control in the game
			if (owner.kind == UnitKind.STRUCTURE || owner.isBoss()) return;
		}
		Effect e = null;
		for (Effect x : list) if (x.type == type && x.tag.equals(tag)) { e = x; break; }
		if (e == null) list.add(e = new Effect(type, tag));
		e.strength = Math.max(strength, e.until > owner.match.tick ? e.strength : 0);
		e.until = Math.max(e.until, owner.match.tick + ticks);
		e.src = src;
		if (type == Type.STUN || type == Type.FROZEN || type == Type.SLEEP) owner.onStunned();
	}

	public void add(Type type, String tag, float strength, int ticks) { add(type, tag, strength, ticks, null); }

	public boolean has(Type t) { for (Effect e : list) if (e.type == t) return true; return false; }

	public boolean has(Type t, String tag) { for (Effect e : list) if (e.type == t && e.tag.equals(tag)) return true; return false; }

	/** Combined strength: the strongest counts in full, each further one by half of the one before. */
	public float sum(Type t) {
		float best = 0, rest = 0;
		for (Effect e : list) if (e.type == t) { if (e.strength > best) { rest += best; best = e.strength; } else rest += e.strength; }
		return best + rest * 0.5f;
	}

	public void remove(Type t) { list.removeIf(e -> e.type == t); }

	public void remove(Type t, String tag) { list.removeIf(e -> e.type == t && e.tag.equals(tag)); }

	/** Removes one harmful effect, the hardest first. */
	public boolean cleanse() {
		for (Type t : new Type[]{Type.STUN, Type.FROZEN, Type.SLEEP, Type.ROOT, Type.SILENCE, Type.SLOW, Type.BURN, Type.VULNERABLE, Type.WEAKEN, Type.GROUNDED, Type.MUFFLED})
			if (has(t)) { remove(t); return true; }
		return false;
	}

	public void clear() { list.clear(); marks.clear(); }

	/** Counts stacks of something custom ("kafel.fed"). Returns the new count. */
	public int mark(String tag, int add, int max, int ticks) {
		Mark m = marks.computeIfAbsent(tag, k -> new Mark());
		if (m.until <= owner.match.tick) m.count = 0;
		m.count = Math.min(max, m.count + add);
		m.until = owner.match.tick + ticks;
		return m.count;
	}

	public int marks(String tag) { Mark m = marks.get(tag); return m == null || m.until <= owner.match.tick ? 0 : m.count; }

	public void clearMark(String tag) { marks.remove(tag); }

	public boolean stunned() { return has(Type.STUN) || has(Type.FROZEN) || has(Type.TRAPPED) || has(Type.SLEEP); }

	void tick() {
		for (Iterator<Effect> it = list.iterator(); it.hasNext(); ) {
			Effect e = it.next();
			if (e.until <= owner.match.tick) { it.remove(); continue; }
		}
		if (owner.match.tick % 5 == 0) {
			for (Effect e : new ArrayList<>(list)) {
				if (e.type == Type.BURN) owner.match.combat.deal(e.src, owner, e.strength / 4f, Dmg.Type.DOT, e.tag, owner.center(), false);
				else if (e.type == Type.REGEN) owner.match.combat.heal(e.src, owner, e.strength / 4f);
			}
		}
	}

	/** Bits the client needs to draw overlays. Order must match client UnitView.S_*. */
	public int bits() {
		int b = 0;
		for (Effect e : list) b |= 1 << e.type.ordinal();
		return b;
	}
}
