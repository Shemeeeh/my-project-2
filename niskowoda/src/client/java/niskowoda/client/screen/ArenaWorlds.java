package niskowoda.client.screen;

import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPreset;
import net.minecraft.world.level.storage.LevelStorageSource;
import niskowoda.Niskowoda;

/** Makes a fresh arena world and enters it. The world holds nothing worth keeping, so an old one is thrown away. */
public final class ArenaWorlds {
	private static final String ID = "niskowoda_arena";
	private ArenaWorlds() {}

	public static void open() {
		Minecraft mc = Minecraft.getInstance(); LevelStorageSource src = mc.getLevelSource();
		if (src.levelExists(ID)) try (var a = src.createAccess(ID)) { a.deleteLevel(); } catch (Exception e) { Niskowoda.LOG.warn("Old arena world stays", e); }
		LevelSettings s = new LevelSettings("Niskowoda", GameType.ADVENTURE, LevelSettings.DifficultySettings.DEFAULT, false, WorldDataConfiguration.DEFAULT);
		mc.createWorldOpenFlows().createFreshLevel(ID, s, new WorldOptions(1, false, false), p -> p.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(ResourceKey.<WorldPreset>create(Registries.WORLD_PRESET, Identifier.fromNamespaceAndPath("niskowoda", "arena"))).value().createWorldDimensions(), mc.gui.screen());
	}
}
