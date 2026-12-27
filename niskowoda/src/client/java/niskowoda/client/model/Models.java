package niskowoda.client.model;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.NativeImage;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import niskowoda.Niskowoda;

/** Loads models on first use and forgets them on a resource reload. */
public final class Models {
	private static final Map<String, NkModel> LOADED = new HashMap<>();
	private static final Set<String> MISSING = new HashSet<>();
	/** Raised on every reload so instances rebuild their pose. */
	public static int generation;

	private Models() {}

	public static void clear() { LOADED.clear(); MISSING.clear(); generation++; }

	/** Null when there is no such model. */
	public static NkModel get(String id) {
		NkModel m = LOADED.get(id); if (m != null) return m; if (MISSING.contains(id)) return null;
		try {
			JsonObject geo = json("nkmodels/" + id + ".geo.json"); if (geo == null) { MISSING.add(id); Niskowoda.LOG.warn("No model {}", id); return null; }
			m = new NkModel(id); try (NativeImage tex = image("textures/entity/" + id + ".png"); NativeImage glow = image("textures/entity/" + id + "_glow.png")) { m.geometry(geo, tex, glow); }
			JsonObject rig = json("nkmodels/" + id + ".rig.json"), anim = json("nkmodels/" + id + ".animation.json"); if (rig != null) m.rig(rig); if (anim != null) m.animations(anim); LOADED.put(id, m); return m;
		} catch (Exception e) { MISSING.add(id); Niskowoda.LOG.error("Broken model {}", id, e); return null; }
	}

	private static Resource res(String path) { return Minecraft.getInstance().getResourceManager().getResource(Identifier.fromNamespaceAndPath("niskowoda", path)).orElse(null); }
	public static JsonObject json(String path) throws Exception { Resource r = res(path); if (r == null) return null; try (InputStreamReader in = new InputStreamReader(r.open(), StandardCharsets.UTF_8)) { return JsonParser.parseReader(in).getAsJsonObject(); } }
	private static NativeImage image(String path) throws Exception { Resource r = res(path); if (r == null) return null; try (InputStream in = r.open()) { return NativeImage.read(in); } }
}
