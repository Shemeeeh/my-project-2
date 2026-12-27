package niskowoda.world;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.levelgen.NoiseColumn;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;

/** Copies the finished arena into chunks. Everything outside is empty. */
public final class ArenaGenerator extends ChunkGenerator {
	public static final MapCodec<ArenaGenerator> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(BiomeSource.CODEC.fieldOf("biome_source").forGetter(g -> g.biomeSource)).apply(i, ArenaGenerator::new));

	public ArenaGenerator(BiomeSource b) { super(b); }

	@Override protected MapCodec<? extends ChunkGenerator> codec() { return CODEC; }
	@Override public void spawnOriginalMobs(WorldGenRegion r) {}
	@Override public int getGenDepth() { return 192; }
	@Override public int getSeaLevel() { return 0; }
	@Override public int getMinY() { return 0; }
	@Override public int getSpawnHeight(LevelHeightAccessor h) { return 70; }
	@Override public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor h, RandomState r) { return new NoiseColumn(h.getMinY(), 0); }
	@Override public void addDebugScreenInfo(BiConsumer<String, String> a, RandomState r, BlockPos p, net.minecraft.world.level.levelgen.densityfunction.SamplerContext c) {}

	@Override public CompletableFuture<ChunkAccess> buildTerrain(ChunkAccess chunk, Blender b, RandomState r, StructureManager s, WorldGenRegion region, Set<Holder<Biome>> possible) {
		ArenaFile f = ArenaFile.get(); int cx = chunk.getPos().getMinBlockX(), cz = chunk.getPos().getMinBlockZ(); if (cx + 15 < f.x0 || cz + 15 < f.z0 || cx >= f.x0 + f.sx || cz >= f.z0 + f.sz) return CompletableFuture.completedFuture(chunk); BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
		for (int y = 0; y < f.sy; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) { int wx = cx + x, wy = f.y0 + y, wz = cz + z; if (!f.inside(wx, wy, wz)) continue; int i = f.index(wx, wy, wz); if (i == 0) continue; BlockState st = f.palette[i]; if (!st.isAir()) chunk.setBlockState(p.set(wx, wy, wz), st); }
		return CompletableFuture.completedFuture(chunk);
	}
}
