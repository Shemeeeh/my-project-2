package niskowoda.world;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.stream.Stream;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.NoiseBiomeResolver;

/** Biomes painted per column in the arena file. */
public final class ArenaBiomes extends BiomeSource implements NoiseBiomeResolver {
	public static final MapCodec<ArenaBiomes> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(Biome.LIST_CODEC.fieldOf("biomes").forGetter(s -> s.biomes)).apply(i, ArenaBiomes::new));
	private final HolderSet<Biome> biomes; private Holder<Biome>[] byIndex;

	public ArenaBiomes(HolderSet<Biome> b) { biomes = b; }

	@Override protected Stream<Holder<Biome>> collectPossibleBiomes() { return biomes.stream(); }
	@Override public NoiseBiomeResolver createResolver(Climate.Sampler s) { return this; }
	@Override protected MapCodec<ArenaBiomes> codec() { return CODEC; }

	@SuppressWarnings("unchecked") @Override public Holder<Biome> getNoiseBiome(int qx, int qy, int qz) {
		ArenaFile f = ArenaFile.get();
		if (byIndex == null) { Holder<Biome>[] h = new Holder[Math.max(1, f.biomes.length)]; for (int i = 0; i < h.length; i++) { h[i] = biomes.get(0); for (Holder<Biome> b : biomes) if (i < f.biomes.length && b.unwrapKey().isPresent() && b.unwrapKey().get().identifier().toString().equals(f.biomes[i])) h[i] = b; } byIndex = h; }
		int x = Math.max(0, Math.min(f.sx - 1, qx * 4 + 2 - f.x0)), z = Math.max(0, Math.min(f.sz - 1, qz * 4 + 2 - f.z0)); return byIndex[Math.min(byIndex.length - 1, f.biome[z * f.sx + x] & 255)];
	}
}
