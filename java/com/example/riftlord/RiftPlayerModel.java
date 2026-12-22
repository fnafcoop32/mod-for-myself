package com.example.riftlord;

import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;

/** Обычная модель игрока, к которой позы применяются ПОСЛЕ стандартной анимации. */
final class RiftPlayerModel extends PlayerModel<AbstractClientPlayer> {
    RiftPlayerModel(ModelPart root, boolean slim) { super(root, slim); }

    @Override
    public void setupAnim(AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                          float age, float headYaw, float headPitch) {
        super.setupAnim(player, limbSwing, limbSwingAmount, age, headYaw, headPitch);
        Client.pose(this, player, age - player.tickCount);
        hat.copyFrom(head);
        jacket.copyFrom(body);
        rightSleeve.copyFrom(rightArm);
        leftSleeve.copyFrom(leftArm);
        rightPants.copyFrom(rightLeg);
        leftPants.copyFrom(leftLeg);
    }
}
