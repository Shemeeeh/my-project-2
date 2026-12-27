package niskowoda.client.mixin;

import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.input.Motion;
import niskowoda.client.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Dashes and air steering of our own hero. */
@Mixin(Player.class)
abstract class PlayerMixin {
	@Inject(method = "travel", at = @At("HEAD"), cancellable = true)
	private void niskowoda$travel(Vec3 input, CallbackInfo ci) { if ((Object) this instanceof LocalPlayer p && World.playing() && Motion.travel(p)) ci.cancel(); }
	// 0.0918: steady speed in the air equals the push per tick divided by the 9 % lost to drag
	@Inject(method = "getFlyingSpeed", at = @At("HEAD"), cancellable = true)
	private void niskowoda$air(CallbackInfoReturnable<Float> cir) { if ((Object) this instanceof LocalPlayer p && World.playing() && !p.getAbilities().flying) cir.setReturnValue(World.moveSpeed / 20 * 0.0918f * World.airControl); }
}
