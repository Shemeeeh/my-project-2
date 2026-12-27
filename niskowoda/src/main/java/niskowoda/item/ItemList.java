package niskowoda.item;

import java.util.LinkedHashMap;
import java.util.Map;
import niskowoda.item.ItemDef.Cat;

/** All items in shop order. */
public final class ItemList {
	public static final Map<String, ItemDef> ALL = new LinkedHashMap<>();

	private ItemList() {}

	private static ItemDef add(String id, int tier, Cat cat) { ItemDef d = new ItemDef(id, tier, cat); ALL.put(id, d); return d; }

	static {
		add("ostry_haczyk", 1, Cat.WEAPON).stats(s -> s.weapon += 0.12f);
		add("sucharki", 1, Cat.BODY).stats(s -> { s.maxHp += 90; s.regen += 1.5f; });
		add("lekkie_sandaly", 1, Cat.MOVE).stats(s -> s.speed += 0.06f);
		add("kreda", 1, Cat.ABILITY).stats(s -> s.power += 0.12f);
	}
}
