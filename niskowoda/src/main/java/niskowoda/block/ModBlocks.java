package niskowoda.block;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.sounds.BlockSoundSet;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import niskowoda.Niskowoda;

/** Registers every block listed in data/niskowoda/blocks.json. The list is made by the art scripts; no code per block. */
public final class ModBlocks {
	public static final Map<String, Block> ALL = new LinkedHashMap<>();
	/** "cutout", "translucent" or absent for solid; the client maps these to chunk layers. */
	public static final Map<Block, String> RENDER = new LinkedHashMap<>();

	private ModBlocks() {}

	public static void init() { read("blocks"); read("props"); Niskowoda.LOG.info("Registered {} blocks", ALL.size()); }

	private static void read(String file) {
		try (InputStream in = ModBlocks.class.getResourceAsStream("/data/niskowoda/" + file + ".json")) {
			if (in == null) { Niskowoda.LOG.warn("No {}.json", file); return; }
			JsonElement root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)); JsonArray list = root.isJsonArray() ? root.getAsJsonArray() : root.getAsJsonObject().getAsJsonArray("blocks");
			for (JsonElement e : list) register(e.getAsJsonObject());
		} catch (IOException e) { throw new IllegalStateException("Cannot read " + file + ".json", e); }
	}

	private static void register(JsonObject o) {
		String id = o.get("id").getAsString(), kind = o.has("kind") ? o.get("kind").getAsString() : "cube"; if (ALL.containsKey(id)) return; boolean full = kind.equals("cube") || kind.equals("pillar"); boolean solid = !o.has("solid") || o.get("solid").getAsBoolean(); int light = o.has("light") ? o.get("light").getAsInt() : 0;
		BlockBehaviour.Properties p = BlockBehaviour.Properties.of().strength(o.has("hardness") ? o.get("hardness").getAsFloat() : 2, 6).noLootTable(); ResourceKey<BlockSoundSet> s = sound(o.has("sound") ? o.get("sound").getAsString() : "stone"); if (s != null) p = p.sound(s);
		if (light > 0) p = p.lightLevel(b -> light); if (!full && !kind.equals("stairs") && !kind.equals("slab")) p = p.noOcclusion(); if (!solid || kind.equals("cross") || kind.equals("carpet") && !solid) p = p.noCollision();
		VoxelShape shape = Shapes.block(); if (o.has("shape")) { JsonArray a = o.getAsJsonArray("shape"); shape = Block.box(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble(), a.get(5).getAsDouble()); } final VoxelShape sh = shape;
		Function<BlockBehaviour.Properties, Block> f = switch (kind) {
			case "pillar" -> RotatedPillarBlock::new; case "stairs" -> q -> new StairBlock(net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), q); case "slab" -> SlabBlock::new; case "wall" -> WallBlock::new; case "fence" -> FenceBlock::new; case "pane" -> IronBarsBlock::new;
			case "carpet" -> CarpetBlock::new; case "trapdoor" -> q -> new TrapDoorBlock(BlockSetType.DEFAULT_WOOD, q); case "glass" -> TransparentBlock::new; case "leaves" -> Block::new; case "cross" -> q -> new ShapeBlock(q, Block.box(2, 0, 2, 14, 13, 14)); case "prop" -> q -> new PropBlock(q, sh, solid); default -> Block::new; };
		ResourceKey<Block> key = ResourceKey.create(Registries.BLOCK, Niskowoda.id(id)); Block b = Registry.register(BuiltInRegistries.BLOCK, key, f.apply(p.setId(key)));
		ResourceKey<Item> ik = ResourceKey.create(Registries.ITEM, Niskowoda.id(id)); Registry.register(BuiltInRegistries.ITEM, ik, new BlockItem(b, new Item.Properties().setId(ik).useBlockDescriptionPrefix())); ALL.put(id, b);
		String r = o.has("render") ? o.get("render").getAsString() : switch (kind) { case "cross", "leaves", "prop", "pane", "trapdoor" -> "cutout"; case "glass" -> "translucent"; default -> "solid"; }; if (!r.equals("solid")) RENDER.put(b, r);
	}

	@SuppressWarnings("unchecked") private static ResourceKey<BlockSoundSet> sound(String n) { try { return (ResourceKey<BlockSoundSet>) net.minecraft.world.level.block.sounds.BlockSoundSets.class.getField(n.toUpperCase(Locale.ROOT)).get(null); } catch (ReflectiveOperationException e) { Niskowoda.LOG.warn("Unknown block sound {}", n); return null; } }

	/** Plant-like block. */
	public static class ShapeBlock extends Block { private final VoxelShape shape; public ShapeBlock(Properties p, VoxelShape s) { super(p); shape = s; } @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shape; } }

	/** Decoration with its own model that can face four ways. The listed shape is for facing north. */
	public static class PropBlock extends Block {
		private final VoxelShape[] shapes = new VoxelShape[4]; private final boolean solid;
		public PropBlock(Properties p, VoxelShape s, boolean solid) { super(p); this.solid = solid; registerDefaultState(stateDefinition.any().setValue(HorizontalDirectionalBlock.FACING, Direction.NORTH)); var b = s.bounds(); shapes[Direction.NORTH.get2DDataValue()] = s; shapes[Direction.SOUTH.get2DDataValue()] = Shapes.box(1 - b.maxX, b.minY, 1 - b.maxZ, 1 - b.minX, b.maxY, 1 - b.minZ); shapes[Direction.EAST.get2DDataValue()] = Shapes.box(1 - b.maxZ, b.minY, b.minX, 1 - b.minZ, b.maxY, b.maxX); shapes[Direction.WEST.get2DDataValue()] = Shapes.box(b.minZ, b.minY, 1 - b.maxX, b.maxZ, b.maxY, 1 - b.minX); }
		@Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(HorizontalDirectionalBlock.FACING); }
		@Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, c.getHorizontalDirection().getOpposite()); }
		@Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shapes[s.getValue(HorizontalDirectionalBlock.FACING).get2DDataValue()]; }
		@Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return solid ? getShape(s, l, p, c) : Shapes.empty(); }
	}
}
