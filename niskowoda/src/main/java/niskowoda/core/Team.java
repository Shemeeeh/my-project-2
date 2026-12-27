package niskowoda.core;

public enum Team {
	A, B, NEUTRAL;

	public Team opposite() { return this == A ? B : this == B ? A : NEUTRAL; }

	/** Neutral units are hostile to both teams but never to each other. */
	public boolean enemyOf(Team o) { return this != o; }

	public static Team of(int i) { return values()[i]; }
}
