package niskowoda.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.zip.GZIPInputStream;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import niskowoda.Niskowoda;

/** The finished map, read once from our jar and shared by the chunk generator and the bots' navigation. */
public final class ArenaFile {
	public final int x0, y0, z0, sx, sy, sz;
	public final BlockState[] palette; public final String[] biomes;
	public final byte[] biome; private final short[] cells;
	private static ArenaFile instance; private static JsonObject markers, extra;

	private ArenaFile(DataInputStream in) throws IOException {
		byte[] magic = in.readNBytes(4); if (!new String(magic, StandardCharsets.US_ASCII).equals("NKA1")) throw new IOException("Not an arena file");
		x0 = in.readInt(); y0 = in.readInt(); z0 = in.readInt(); sx = in.readInt(); sy = in.readInt(); sz = in.readInt();
		palette = new BlockState[in.readInt()]; int bad = 0;
		for (int i = 0; i < palette.length; i++) { String s = in.readUTF(); try { palette[i] = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, s, false).blockState(); } catch (CommandSyntaxException e) { palette[i] = fallback(s); if (bad++ < 40) Niskowoda.LOG.warn("Arena uses unknown block state {}", s); } }
		if (bad > 0) Niskowoda.LOG.warn("{} unknown block states in the arena", bad);
		biomes = new String[in.readInt()]; for (int i = 0; i < biomes.length; i++) biomes[i] = in.readUTF();
		biome = in.readNBytes(sx * sz); byte[] raw = in.readNBytes(sx * sy * sz * 2); cells = new short[sx * sy * sz];
		for (int i = 0; i < cells.length; i++) cells[i] = (short) ((raw[i * 2] & 255) << 8 | raw[i * 2 + 1] & 255);
	}

	private static BlockState fallback(String s) { return s.contains("slab") || s.contains("prop") ? Blocks.AIR.defaultBlockState() : Blocks.SMOOTH_SANDSTONE.defaultBlockState(); }

	public boolean inside(int x, int y, int z) { return x >= x0 && x < x0 + sx && y >= y0 && y < y0 + sy && z >= z0 && z < z0 + sz; }
	public int index(int x, int y, int z) { return cells[((y - y0) * sz + (z - z0)) * sx + (x - x0)] & 0xFFFF; }
	public BlockState at(int x, int y, int z) { return inside(x, y, z) ? palette[index(x, y, z)] : Blocks.AIR.defaultBlockState(); }
	public String biomeAt(int x, int z) { if (biomes.length == 0) return "niskowoda:niskowoda"; int bx = Math.max(0, Math.min(sx - 1, x - x0)), bz = Math.max(0, Math.min(sz - 1, z - z0)); return biomes[Math.min(biomes.length - 1, biome[bz * sx + bx] & 255)]; }

	public static synchronized ArenaFile get() {
		if (instance == null) try (InputStream i = open("arena.bin.gz"); DataInputStream d = new DataInputStream(new BufferedInputStream(new GZIPInputStream(i, 1 << 16), 1 << 16))) { instance = new ArenaFile(d); } catch (IOException e) { throw new IllegalStateException("Cannot read the arena", e); }
		return instance;
	}

	public static synchronized JsonObject markers() {
		if (markers == null) try (InputStreamReader r = new InputStreamReader(open("markers.json"), StandardCharsets.UTF_8)) { markers = JsonParser.parseReader(r).getAsJsonObject(); } catch (IOException e) { throw new IllegalStateException("Cannot read arena markers", e); }
		return markers;
	}

	/** Geysers, slides, tracks and other things that are not needed to start a match. */
	public static synchronized JsonObject extra() {
		if (extra == null) try (InputStreamReader r = new InputStreamReader(open("layout_extra.json"), StandardCharsets.UTF_8)) { extra = JsonParser.parseReader(r).getAsJsonObject(); } catch (IOException e) { Niskowoda.LOG.warn("No extra map data"); extra = new JsonObject(); }
		return extra;
	}

	private static InputStream open(String name) throws IOException { InputStream i = ArenaFile.class.getResourceAsStream("/data/niskowoda/arena/" + name); if (i == null) throw new IOException("Missing " + name); return i; }
}
