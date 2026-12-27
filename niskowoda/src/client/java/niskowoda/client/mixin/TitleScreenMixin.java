package niskowoda.client.mixin;

import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import niskowoda.client.screen.PlayButton;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(TitleScreen.class)
abstract class TitleScreenMixin extends Screen {
	protected TitleScreenMixin(Component title) { super(title); }
	@Inject(method = "init", at = @At("TAIL"))
	private void niskowoda$button(CallbackInfo ci) { addRenderableWidget(new PlayButton(width / 2 + 106, height / 4 + 48)); }
}
