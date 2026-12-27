import com.google.gson.*;
import java.io.*;
import java.util.*;
import java.util.zip.GZIPOutputStream;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.phys.AABB;

/** Dumps ids, properties, defaults, collision boxes, light and occlusion of every vanilla block state.
  java -cp "$(paste -sd: build/dev-classpath.txt)" tools/map/dev/DumpStates.java tools/map/nkmap/data/vanilla_states.json.gz */
public class DumpStates {
    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        JsonObject root = new JsonObject();
        JsonArray shapes = new JsonArray();
        Map<String, Integer> shapeIndex = new HashMap<>();
        JsonObject blocks = new JsonObject();
        for (Block b : BuiltInRegistries.BLOCK) {
            JsonObject o = new JsonObject();
            JsonObject props = new JsonObject();
            for (Property p : b.getStateDefinition().getProperties()) {
                JsonArray vals = new JsonArray();
                for (Object v : p.getPossibleValues()) vals.add(p.getName((Comparable) v));
                props.add(p.getName(), vals);
            }
            o.add("props", props);
            JsonObject def = new JsonObject();
            for (Property p : b.getStateDefinition().getProperties())
                def.addProperty(p.getName(), p.getName((Comparable) b.defaultBlockState().getValue(p)));
            o.add("default", def);
            // states in definition order: [shape, light, flags]; flags 1 = occludes, 2 = has fluid
            StringBuilder sb = new StringBuilder();
            JsonArray st = new JsonArray();
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                JsonArray boxes = new JsonArray();
                try {
                    for (AABB x : s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).toAabbs()) {
                        JsonArray q = new JsonArray();
                        for (double d : new double[]{x.minX, x.minY, x.minZ, x.maxX, x.maxY, x.maxZ}) q.add(Math.round(d * 16 * 100) / 100.0);
                        boxes.add(q);
                    }
                } catch (Throwable t) { boxes = new JsonArray(); }
                String key = boxes.toString();
                Integer si = shapeIndex.get(key);
                if (si == null) { si = shapes.size(); shapeIndex.put(key, si); shapes.add(boxes); }
                int flags = (s.canOcclude() ? 1 : 0) | (!s.getFluidState().isEmpty() ? 2 : 0);
                JsonArray r = new JsonArray();
                r.add(si); r.add(s.getLightEmission()); r.add(flags);
                st.add(r);
            }
            // collapse if all equal
            boolean same = true;
            for (JsonElement e : st) same &= e.equals(st.get(0));
            if (same) { JsonArray one = new JsonArray(); one.add(st.get(0)); st = one; }
            o.add("states", st);
            // order of properties in getPossibleStates
            JsonArray order = new JsonArray();
            for (Property p : b.getStateDefinition().getProperties()) order.add(p.getName());
            o.add("order", order);
            o.addProperty("class", b.getClass().getSimpleName());
            blocks.add(BuiltInRegistries.BLOCK.getKey(b).toString(), o);
        }
        root.add("shapes", shapes);
        root.add("blocks", blocks);
        try (Writer w = new OutputStreamWriter(new GZIPOutputStream(new FileOutputStream(a[0])), "UTF-8")) { w.write(root.toString()); }
        System.out.println(blocks.size() + " blocks, " + shapes.size() + " shapes");
        System.exit(0);
    }
}
