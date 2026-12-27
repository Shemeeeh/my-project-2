package niskowoda.client.mixin;

import niskowoda.client.world.CameraRig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** No vanilla arm in front of our own camera. */
@Mixin(net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer.class)
abstract class HandsMixin {
	@Inject(method = "submitHandsWithItems", at = @At("HEAD"), cancellable = true)
	private void niskowoda$noArm(CallbackInfo ci) { if (CameraRig.active()) ci.cancel(); }
}
