package niskowoda.hero;

/**
 * Fixed facts about one ability; both sides know them.
 * @param id short id; texts are lang keys {@code hero.niskowoda.<hero>.<id>} and {@code ....<id>.desc}, icon {@code textures/gui/ability/<hero>_<id>.png}
 * @param cooldown seconds
 * @param charges 1 for normal abilities
 * @param aim how the key works and which marker the client draws while it is held
 * @param range blocks from the hero
 * @param size radius for GROUND/SELF/ALLY, width for LINE, half angle in degrees for CONE
 */
public record AbilityDef(String id, float cooldown, int charges, Aim aim, float range, float size, boolean duet) {
	public enum Aim {
		/** Cast at once when the key goes down. */
		PRESS,
		/** Hold to see a circle on the ground at the aimed point, release to cast. */
		GROUND,
		/** Hold to see a strip from the feet, release to cast. */
		LINE,
		/** Hold to see a cone, release to cast. */
		CONE,
		/** Hold to see a circle around the hero, release to cast. */
		SELF,
		/** Hold to highlight the ally nearest to the crosshair, release to cast. */
		ALLY,
		/** The kit handles key down and key up itself (channels, charges). */
		HOLD
	}
}
