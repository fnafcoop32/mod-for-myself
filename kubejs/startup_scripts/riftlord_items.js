// Rift Lord custom weapon registry.
StartupEvents.registry('item', event => {
  event.create('rift_scythe')
    .maxStackSize(1)
    .fireResistant()
    .rarity('epic');
  console.info('[Rift Lord] Rift Scythe registered.');
});
