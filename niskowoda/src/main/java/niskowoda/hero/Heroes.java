package niskowoda.hero;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Finds hero kits by name, so the core never depends on a hero package. */
public final class Heroes {
	public static final List<String> IDS = List.of("hopsa", "krynia", "kafel", "pomalu", "sirkiel", "zefka", "bolko", "glusza");
	private static final Map<String, Class<? extends Kit>> KITS = new LinkedHashMap<>();
	private static final Map<String, HeroDef> DEFS = new LinkedHashMap<>();

	private Heroes() {}

	static {
		for (String id : IDS) {
			String name = "niskowoda.hero." + id + "." + Character.toUpperCase(id.charAt(0)) + id.substring(1) + "Kit";
			try {
				Class<? extends Kit> c = Class.forName(name).asSubclass(Kit.class);
				DEFS.put(id, (HeroDef) c.getField("DEF").get(null));
				KITS.put(id, c);
			} catch (ClassNotFoundException e) {
				DEFS.put(id, DummyKit.def(id)); KITS.put(id, DummyKit.class);
			} catch (ReflectiveOperationException e) {
				throw new IllegalStateException("Hero kit " + name + " is broken", e);
			}
		}
	}

	public static HeroDef def(String id) { HeroDef d = DEFS.get(id); if (d == null) throw new IllegalArgumentException("Unknown hero " + id); return d; }

	public static boolean exists(String id) { return DEFS.containsKey(id); }

	static Kit create(Hero h) {
		try {
			return KITS.get(h.def.id).getConstructor(Hero.class).newInstance(h);
		} catch (ReflectiveOperationException e) {
			throw new IllegalStateException("Cannot create kit for " + h.def.id, e);
		}
	}
}
