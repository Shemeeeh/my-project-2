package niskowoda.client.hero;

import java.util.HashMap;
import java.util.Map;
import niskowoda.Niskowoda;
import niskowoda.hero.Heroes;

/** Finds the client classes of heroes by name. */
public final class HeroClients {
	private static final Map<String, HeroClient> ALL = new HashMap<>();
	private static final HeroClient NONE = new HeroClient() {};

	private HeroClients() {}

	public static void init() {
		for (String id : Heroes.IDS) {
			HeroClient c = NONE;
			try { c = (HeroClient) Class.forName("niskowoda.client.hero." + id + "." + Character.toUpperCase(id.charAt(0)) + id.substring(1) + "Client").getConstructor().newInstance(); c.register(); }
			catch (ClassNotFoundException e) { Niskowoda.LOG.warn("Hero {} has no client class", id); }
			catch (ReflectiveOperationException e) { Niskowoda.LOG.error("Client class of {} is broken", id, e); }
			ALL.put(id, c);
		}
	}

	public static HeroClient get(String id) { return ALL.getOrDefault(id, NONE); }
}
