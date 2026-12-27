package niskowoda.client.input;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

/** Key bindings. Weapon buttons are the vanilla attack and use keys, jump is the vanilla jump key. */
public final class Keys {
	private static final KeyMapping.Category CAT = KeyMapping.Category.register(Identifier.fromNamespaceAndPath("niskowoda", "game"));
	public static final KeyMapping A1 = key("a1", InputConstants.KEY_Q), A2 = key("a2", InputConstants.KEY_E), A3 = key("a3", InputConstants.KEY_F), ULT = key("ult", InputConstants.KEY_R), DODGE = key("dodge", InputConstants.KEY_LSHIFT), RELOAD = key("reload", InputConstants.KEY_X), ITEM1 = key("item1", InputConstants.KEY_1), ITEM2 = key("item2", InputConstants.KEY_2), CROUCH = key("crouch", InputConstants.KEY_LCONTROL),
		SHOP = key("shop", InputConstants.KEY_B), SCORE = key("score", InputConstants.KEY_TAB), SHOULDER = key("shoulder", InputConstants.KEY_V), PING = key("ping", InputConstants.KEY_G), EMOTE = key("emote", InputConstants.KEY_H), MAP = key("map", InputConstants.KEY_M), HELP = key("help", InputConstants.KEY_N);
	public static final KeyMapping[] ABILITIES = {A1, A2, A3, ULT};

	private Keys() {}

	private static KeyMapping key(String id, int code) { return KeyMappingHelper.registerKeyMapping(new KeyMapping("key.niskowoda." + id, code, CAT)); }

	public static void init() {}

	/** Short key name for the HUD. */
	public static String name(KeyMapping k) { String s = k.getTranslatedKeyMessage().getString(); return s.length() <= 3 ? s.toUpperCase() : s.replace("Left ", "L").replace("Lewy ", "L").replace("Right ", "R").replace("Prawy ", "P").replace("Button ", "M"); }

	/** Vanilla keys that would do something unwanted during a match. */
	public static void swallow(Minecraft mc) { var o = mc.options; KeyMapping[] all = {o.keyAttack, o.keyUse, o.keyDrop, o.keyInventory, o.keySwapOffhand, o.keyPickItem, o.keyAdvancements, o.keyOtherPlayers, o.keyQuickActions, o.keyFriends, o.keyTogglePerspective}; for (KeyMapping k : all) if (k != null) while (k.consumeClick()) { } for (KeyMapping k : o.keyHotbarSlots) while (k.consumeClick()) { } }
}
