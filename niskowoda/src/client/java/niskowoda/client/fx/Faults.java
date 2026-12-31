package niskowoda.client.fx;

import java.util.HashMap;
import java.util.Map;
import niskowoda.Niskowoda;

/** One broken effect must not close the player's game: it is written to the log a few times and left out. */
public final class Faults {
	private Faults() {}

	private static final Map<String, Integer> SEEN = new HashMap<>();

	public static void note(String what, RuntimeException e) { if (SEEN.merge(what, 1, Integer::sum) <= 3) Niskowoda.LOG.error("Exception while showing {}", what, e); }

	public static void run(String what, Runnable r) { try { r.run(); } catch (RuntimeException e) { note(what, e); } }
}
