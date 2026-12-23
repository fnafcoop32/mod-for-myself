// Rift Lord recipes managed through KubeJS.
 // This mirrors the built-in data recipe, but makes the recipe easy to tune
 // without rebuilding the mod. If KubeJS is not installed, the normal JSON
 // recipe inside Rift Lord remains active.
ServerEvents.recipes(event => {
  event.remove({ output: 'riftlord:rift_kunai' });

  event.shaped('riftlord:rift_kunai', [
    'PEP',
    'AKA',
    ' N '
  ], {
    P: 'minecraft:crying_obsidian',
    E: 'minecraft:ender_pearl',
    A: 'minecraft:amethyst_shard',
    K: 'riftlord:rift_core',
    N: 'riftlord:refined_netherite'
  }).id('riftlord:rift_kunai');

  event.shaped('kubejs:rift_scythe', [
    ' MR',
    ' CK',
    ' N '
  ], {
    M: 'riftlord:monarch_metal',
    R: 'riftlord:refined_netherite',
    C: 'riftlord:rift_core',
    K: 'minecraft:crying_obsidian',
    N: 'minecraft:netherite_ingot'
  }).id('riftlord:rift_scythe');

  console.info('[Rift Lord] KubeJS recipe integration loaded.');
});
