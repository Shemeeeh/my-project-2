package niskowoda.item;

import java.util.ArrayList;
import java.util.List;
import niskowoda.core.Dmg;
import niskowoda.core.Unit;
import niskowoda.hero.Hero;
import niskowoda.hero.Input;
import niskowoda.hero.Stats;

/** A hero's inventory: 6 places, at most 2 used by key. */
public final class Items {
	public static final int SLOTS = 6, MAX_ACTIVE = 2;

	public static final class Slot { public final ItemDef def; public final ItemEffect fx; public int readyAt; Slot(ItemDef d, ItemEffect f) { def = d; fx = f; } }

	private final Hero h;
	public final List<Slot> slots = new ArrayList<>();

	public Items(Hero h) { this.h = h; }

	public boolean has(String id) { for (Slot s : slots) if (s.def.id.equals(id)) return true; return false; }

	public List<Slot> actives() { List<Slot> l = new ArrayList<>(); for (Slot s : slots) if (s.def.activeCooldown > 0) l.add(s); return l; }

	/** Null when the item can be bought, otherwise a lang key with the reason. */
	public String whyNot(ItemDef d) {
		if (d == null) return "shop.niskowoda.unknown";
		if (has(d.id)) return "shop.niskowoda.owned";
		if (slots.size() >= SLOTS) return "shop.niskowoda.full";
		if (d.activeCooldown > 0 && actives().size() >= MAX_ACTIVE) return "shop.niskowoda.active_full";
		if (h.amber < d.price()) return "shop.niskowoda.poor";
		if (!h.dead && !h.match.inShop(h)) return "shop.niskowoda.far";
		return null;
	}

	public boolean buy(ItemDef d) {
		if (whyNot(d) != null) return false;
		h.amber -= d.price(); slots.add(new Slot(d, d.effect == null ? null : d.effect.apply(h))); h.recompute(); return true;
	}

	public boolean sell(String id) {
		if (!h.dead && !h.match.inShop(h)) return false;
		for (Slot s : slots) if (s.def.id.equals(id)) { slots.remove(s); h.amber += s.def.price() / 2; h.recompute(); return true; }
		return false;
	}

	public void apply(Stats st) { for (Slot s : slots) s.def.stats.accept(st); }

	public void act() {
		List<Slot> a = null;
		for (int i = 0; i < MAX_ACTIVE; i++) {
			if (!h.in.pressed(Input.ITEM1 << i)) continue;
			if (a == null) a = actives();
			if (i >= a.size()) continue;
			Slot s = a.get(i);
			if (h.match.tick >= s.readyAt && s.fx.use()) s.readyAt = h.match.tick + Math.round(s.def.activeCooldown * 20);
		}
	}

	public void tick() { for (Slot s : slots) if (s.fx != null) s.fx.tick(); }
	public void onCast(int slot) { for (Slot s : slots) if (s.fx != null) s.fx.onCast(slot); }
	public void beforeHurt(Dmg d) { for (Slot s : slots) if (s.fx != null) s.fx.beforeHurt(d); }
	public void afterHurt(Dmg d) { for (Slot s : slots) if (s.fx != null) s.fx.afterHurt(d); }
	public void beforeDeal(Dmg d) { for (Slot s : slots) if (s.fx != null) s.fx.beforeDeal(d); }
	public void afterDeal(Dmg d) { for (Slot s : slots) if (s.fx != null) s.fx.afterDeal(d); }
	public void onKill(Unit v) { for (Slot s : slots) if (s.fx != null) s.fx.onKill(v); }
	public void onDeath() { for (Slot s : slots) if (s.fx != null) s.fx.onDeath(); }
}
