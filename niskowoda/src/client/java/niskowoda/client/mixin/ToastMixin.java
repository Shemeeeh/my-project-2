package niskowoda.client.mixin;

import net.minecraft.client.gui.components.toasts.Toast;
import net.minecraft.client.gui.components.toasts.ToastManager;
import niskowoda.client.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** No recipes and tutorial cards during a match. */
@Mixin(ToastManager.class)
abstract class ToastMixin {
	@Inject(method = "addToast", at = @At("HEAD"), cancellable = true)
	private void niskowoda$quiet(Toast toast, CallbackInfo ci) { if (World.arena) ci.cancel(); }
}
