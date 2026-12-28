/**
 * What is inside each painting.
 * - layers: from far to near. `depth` is the distance behind the canvas.
 * - size: how many canvases wide; the height follows the shape of the image.
 * - repeat: a background painted to be repeated ('across' or 'both' ways) instead of mirrored.
 * - floor: `near` and `far` are its depths at the bottom and the top of the canvas, or at the height `top` if it ends at a wall. Layers `lying` on it follow it;
 *   those with `stand` rise from it, along the line of [ x, y, lean ] points where they touch it. `lean`: 0 upright, 1 lying.
 * - cup: hollow like a parasol, with the [ x, y, depth ] of its hub and its rim. `pole`: the [ y, depth ] of both ends.
 * - volume: how much it swells towards the visitor, following `volumeMap`. Birds breathe; `breath: 0` keeps it still.
 * - copies: repeated pieces that fade in on the way, so the scene goes on past the edges.
 *   `x` and `y` are in half canvases; `order` places them between the layers (1, 2, 3…).
 * - view: where the camera ends up. `tallFov` is for phones.
 */
const worlds = {
    'robin-blue': {
        files: [ 'background', 'dabs', 'signature', 'bird', 'branch', 'twig', 'flowers', 'blossom', 'petal' ],
        layers: [
            { name: 'background', depth: 26, size: 3, repeat: 'across' },
            { name: 'signature', depth: 25 },
            { name: 'bird', depth: 8.4, volume: 0.6 },
            { name: 'branch', depth: 8, sway: 0.004 },
            { name: 'flowers', depth: 7, sway: 0.014 },
            { name: 'blossom', depth: 5, sway: 0.02 }
        ],
        copies: [
            { name: 'dabs', depth: 17, size: 3, order: 1.5 },
            { name: 'twig', depth: 8.1, x: - 0.32, y: 0.28, sway: 0.004, order: 3.6 },
            { name: 'twig', depth: 8.2, x: - 0.64, y: 0.56, sway: 0.004, order: 3.5 },
            { name: 'twig', depth: 8.3, x: - 0.96, y: 0.84, sway: 0.004, order: 3.4 },
            { name: 'twig', depth: 8.4, x: - 1.28, y: 1.12, sway: 0.004, order: 3.3 },
            { name: 'flowers', depth: 7.6, x: - 0.62, y: 0.62, scale: 0.8, sway: 0.014, order: 3.8 },
            { name: 'blossom', depth: 9.5, x: 0.8, y: 0.95, scale: 1.2, sway: 0.02, order: 2.6 },
            { name: 'flowers', depth: 11, x: 1.7, y: 0.25, mirror: true, sway: 0.014, order: 2.4 },
            { name: 'flowers', depth: 11, x: 3.56, y: 0.25, sway: 0.014, order: 2.4 },
            { name: 'blossom', depth: 6, x: 0.5, y: 0.4, scale: 1.1, sway: 0.02, order: 5.5 }
        ],
        petalSize: [ 0.16, 0.27 ],
        view: { x: 0.1, y: 0.7, targetY: 0.75, fov: 54, tallFov: 74 }
    },
    'robin-pink': {
        files: [ 'background', 'dabs', 'signature', 'bird', 'branch', 'branch-bare', 'branch-end', 'flowers', 'blossom', 'petal' ],
        layers: [
            { name: 'background', depth: 26, size: 3, repeat: 'across' },
            { name: 'signature', depth: 25 },
            { name: 'bird', depth: 8.4, volume: 0.6 },
            { name: 'branch', depth: 8, sway: 0.004 },
            { name: 'flowers', depth: 4.6, sway: 0.02 },
            { name: 'blossom', depth: 2.6, sway: 0.02 }
        ],
        copies: [
            { name: 'dabs', depth: 17, size: 3, order: 1.5 },
            { name: 'branch-bare', depth: 8.2, x: - 0.91, y: 0.48, sway: 0.004, order: 3.5 },
            // Goes on where the canvas cut it, under the leaves of the branch and behind the flowers
            { name: 'branch-end', depth: 8, x: 1.409, y: - 0.953, size: 1.628, sway: 0.004, order: 3.6 },
            { name: 'flowers', depth: 5.4, x: 0.72, y: - 0.2, sway: 0.02, order: 4.5 },
            // In a chain, each one covering the edge where the canvas cut the one before
            { name: 'flowers', depth: 5.3, x: 1.3, y: - 0.32, sway: 0.02, order: 4.6 },
            { name: 'flowers', depth: 5.2, x: 1.85, y: - 0.16, sway: 0.02, order: 4.7 },
            { name: 'flowers', depth: 11.4, x: 1.5, y: 0.56, sway: 0.02, order: 2.41 },
            { name: 'flowers', depth: 11.3, x: 2.05, y: 0.74, sway: 0.02, order: 2.42 },
            { name: 'flowers', depth: 11, x: - 1.9, y: - 0.35, mirror: true, sway: 0.02, order: 2.5 },
            { name: 'flowers', depth: 11.5, x: 0.95, y: 0.7, sway: 0.02, order: 2.4 }
        ],
        petalSize: [ 0.3, 0.24 ],
        view: { x: 0.2, y: 0.9, targetY: 1, fov: 53, tallFov: 74 }
    },
    'robin-ochre': {
        files: [ 'background', 'signature', 'bird', 'dabs', 'grass-far', 'grass-middle', 'grass-ground', 'grass-near', 'tail', 'grass', 'legs', 'petal' ],
        layers: [
            { name: 'background', depth: 30, size: 3, repeat: 'both' },
            { name: 'signature', depth: 28 },
            { name: 'bird', depth: 8.4, volume: 0.6 },
            { name: 'grass', depth: 8.2, sway: 0.006 },
            { name: 'legs', depth: 8 }
        ],
        copies: [
            { name: 'tail', depth: 8.45, x: - 0.431, y: - 0.023, scale: 0.72, order: 2.9 },
            // Real dabs of the painting, in planes that slide over each other
            { name: 'dabs', depth: 19, size: 3, order: 1.5 },
            { name: 'grass-far', depth: 16, y: - 0.85, size: 3, order: 1.7, sway: 0.003 },
            { name: 'grass-middle', depth: 11, y: - 1.08, size: 3, order: 2.4, sway: 0.004 },
            { name: 'grass-ground', depth: 8.3, y: - 1.66, size: 3, order: 3.5, sway: 0.005 },
            { name: 'grass-near', depth: 4.6, y: - 1.56, size: 3, order: 6, sway: 0.01 }
        ],
        petalSize: [ 0.2, 0.22 ],
        view: { x: 0, y: - 0.45, targetY: - 0.2, fov: 60, tallFov: 80, sway: 1.1 }
    },
    // The meadow ends in the air on the right, as it was painted. The couple stay as they are, in one piece
    'the-kiss': {
        files: [ 'background', 'gold', 'meadow', 'couple', 'near', 'petal' ],
        volumeMap: 'volume',
        layers: [
            { name: 'background', depth: 24, size: 3 },
            { name: 'meadow', depth: 8.7, y: - 1.57, size: 3 },
            { name: 'couple', depth: 8.5, volume: 0.35, breath: 0 }
        ],
        copies: [
            // Loose gold from the wall, only around the canvas
            { name: 'gold', depth: 15, size: 3, order: 1.5 },
            { name: 'near', depth: 5.6, y: - 1.736, size: 3, sway: 0.006, order: 4 }
        ],
        petalSize: [ 0.17, 0.2 ],
        petalsCount: 40,
        view: { x: 0, y: 0, targetY: - 0.42, fov: 59, tallFov: 68, sway: 1 }
    },
    // The cloth lies on the table up to the fold, and from there it goes up and away to the wall
    'white-roses': {
        files: [ 'background', 'cloth', 'rose-top', 'vase', 'leaves', 'rose-right', 'rose-left', 'petal' ],
        volumeMap: 'volume',
        floor: { near: 7, far: 40 },
        layers: [
            { name: 'background', depth: 20, size: 3 },
            { name: 'cloth', stand: [ [ 0, - 0.81, 0.3 ] ], size: 3 },
            { name: 'rose-top', depth: 7.9, volume: 0.45, breath: 0 },
            { name: 'vase', depth: 7.45, volume: 0.2, breath: 0 },
            { name: 'leaves', depth: 7.3 },
            { name: 'rose-right', depth: 7, volume: 0.45, breath: 0 },
            { name: 'rose-left', depth: 6.8, volume: 0.55, breath: 0 }
        ],
        copies: [],
        petalSize: [ 0.34, 0.26 ],
        petalsCount: 0,
        view: { x: 0, y: 0, targetY: - 0.3, fov: 56, tallFov: 70, sway: 1 }
    },
    // Only the bouquet, in the air as it was painted. The stem is taller than the canvas and goes on below it
    'pink-roses': {
        files: [ 'background', 'foliage', 'stem', 'leaves', 'rose-left', 'rose-red', 'rose-pink', 'bud', 'rose-small', 'petal' ],
        volumeMap: 'volume',
        layers: [
            { name: 'background', depth: 20, size: 3 },
            { name: 'foliage', depth: 8.7, sway: 0.003 },
            { name: 'stem', depth: 8.3, y: - 0.651 },
            { name: 'leaves', depth: 8, sway: 0.003 },
            { name: 'rose-left', depth: 7.9, volume: 0.45, breath: 0 },
            { name: 'rose-red', depth: 7.7, volume: 0.6, breath: 0 },
            { name: 'rose-pink', depth: 7.3, volume: 0.6, breath: 0 },
            { name: 'bud', depth: 7.9, volume: 0.25, breath: 0 },
            { name: 'rose-small', depth: 7.2, volume: 0.45, breath: 0 }
        ],
        copies: [],
        petalSize: [ 0.12, 0.17 ],
        petalsCount: 22,
        view: { x: 0, y: 0, targetY: - 0.05, fov: 54, tallFov: 68, sway: 1 }
    },
    // The floor comes from the wall to the visitor, and each girl stands where her shoes touch it
    'ballerinas': {
        files: [ 'background', 'curtain', 'floor', 'blue', 'pink', 'petal' ],
        volumeMap: 'volume',
        floor: { near: 6.6, far: 12, top: - 0.5 },
        layers: [
            { name: 'background', depth: 12.2, size: 3 },
            { name: 'curtain', depth: 11.8, y: 1.125, size: 3 },
            { name: 'floor', lying: true, y: - 1.719, size: 3 },
            { name: 'blue', depth: 11, volume: 0.3, breath: 0 },
            { name: 'pink', depth: 9.8, volume: 0.35, breath: 0 }
        ],
        copies: [],
        petalSize: [ 0.1, 0.13 ],
        petalsCount: 18,
        view: { x: 0, y: 0, targetY: - 0.15, fov: 54, tallFov: 66, sway: 1 }
    },
    // Every plane is painted wider than the canvas, so they all belong to the layers
    // One floor lying down, from the water to the meadow, and the trees standing on it
    'autumn': {
        files: [ 'background', 'ground', 'trunk-left', 'trunk-right', 'canopy', 'petal' ],
        floor: { near: 5.5, far: 17, top: 0.2 },
        layers: [
            { name: 'background', depth: 17, y: 0.1302, size: 3 },
            { name: 'ground', lying: true, y: - 0.651, size: 3 },
            // Along the roots
            { name: 'trunk-left', stand: [ [ - 0.62, - 0.085, 0 ], [ - 0.5, - 0.11, 0 ], [ - 0.34, - 0.17, 0 ] ], x: - 0.4596, y: 0.1471, size: 0.2083 },
            { name: 'trunk-right', stand: [ [ 0, - 0.08, 0 ] ], x: 0.3542, y: 0.2253, size: 0.1107 },
            { name: 'canopy', depth: 10.8, y: 0.9349, size: 3, sway: 0.005 }
        ],
        copies: [
            { name: 'trunk-right', stand: [ [ 0, - 0.06, 0 ] ], x: - 1.28, y: 0.245, size: 0.1107, mirror: true, order: 2.4 },
            { name: 'trunk-left', stand: [ [ 0, - 0.1, 0 ] ], x: - 2.05, y: 0.18, size: 0.2083, mirror: true, order: 2.6 },
            { name: 'trunk-right', stand: [ [ 0, - 0.06, 0 ] ], x: 1.12, y: 0.245, size: 0.1107, mirror: true, order: 2.4 },
            { name: 'trunk-left', stand: [ [ 0, - 0.08, 0 ] ], x: 1.85, y: 0.2, size: 0.2083, mirror: true, order: 2.6 }
        ],
        petalSize: [ 0.24, 0.12 ],
        view: { x: 0, y: 0.05, targetY: - 0.05, fov: 52, tallFov: 66, sway: 1 }
    },
    // The canvas is wide: 1.7415 is the square its layers were painted in, 5.2245 three of them
    'fruit': {
        files: [ 'background', 'table', 'cloth', 'behind', 'apple-top', 'pear-left', 'pear-front', 'apple-middle', 'apple-right', 'near', 'petal' ],
        volumeMap: 'volume',
        layers: [
            { name: 'background', depth: 22, size: 5.2245 },
            { name: 'table', depth: 9.2, y: - 1.578, size: 5.2245 },
            { name: 'cloth', depth: 9, size: 1.7415 },
            { name: 'behind', depth: 8.95, size: 1.7415 },
            { name: 'apple-top', depth: 8.9, size: 1.7415, volume: 0.5, breath: 0 },
            { name: 'pear-left', depth: 8.75, size: 1.7415, volume: 0.6, breath: 0 },
            { name: 'pear-front', depth: 8.6, size: 1.7415, volume: 0.6, breath: 0 },
            { name: 'apple-middle', depth: 8.65, size: 1.7415, volume: 0.6, breath: 0 },
            { name: 'apple-right', depth: 8.55, size: 1.7415, volume: 0.7, breath: 0 },
            { name: 'near', depth: 5.6, y: - 2.19, size: 5.2245 }
        ],
        // Nothing else around: only the plain canvas
        copies: [],
        petalSize: [ 0.12, 0.1 ],
        petalsCount: 0,
        view: { x: 0, y: 0.1, targetY: - 0.05, fov: 45, tallFov: 84, sway: 1 }
    },
    // 1.222 is the square its layers were painted in, 3.666 three of them. The figure stays as it was painted
    'siesta': {
        files: [ 'background', 'bush', 'grass', 'sheet', 'figure', 'parasol', 'pole', 'flowers', 'petal' ],
        floor: { near: 6.6, far: 15 },
        layers: [
            { name: 'background', lying: true, size: 3.666 },
            { name: 'bush', stand: [ [ 0, 0.75, 0 ] ], y: 1.279, size: 3.666, sway: 0.004 },
            { name: 'grass', lying: true, y: - 0.928, size: 3.666 },
            { name: 'sheet', lying: true, y: - 0.511, size: 3.666 },
            // From the foot to the hip and the elbow: the knees rise, the head rests on the pillow
            { name: 'figure', stand: [ [ - 0.983, - 0.543, 0.5 ], [ - 0.045, - 0.185, 0.55 ], [ 0.5, - 0.08, 0.9 ], [ 0.823, - 0.018, 0.9 ] ], size: 1.222 },
            {
                name: 'parasol', x: - 1.15, y: 0.499, size: 0.5012,
                cup: { hub: [ - 1.206, 0.674, 12.5 ], rim: [
                    [ - 1.126, 0.876, 9.8 ], [ - 0.904, 0.806, 9.9 ], [ - 0.71, 0.784, 10 ], [ - 0.667, 0.666, 10.1 ],
                    [ - 0.687, 0.519, 10.2 ], [ - 0.853, 0.43, 10.4 ], [ - 0.983, 0.36, 10.5 ], [ - 1.173, 0.265, 10.5 ],
                    [ - 1.346, 0.208, 10.3 ], [ - 1.426, 0.179, 10.1 ], [ - 1.545, 0.265, 10.1 ], [ - 1.612, 0.367, 10 ],
                    [ - 1.502, 0.529, 9.9 ], [ - 1.411, 0.744, 9.8 ], [ - 1.348, 0.815, 9.8 ], [ - 1.222, 0.873, 9.8 ]
                ] }
            },
            { name: 'pole', x: - 1.15, y: 0.499, size: 0.5012, pole: [ [ 0.674, 12.5 ], [ 0.109, 9.98 ] ] },
            { name: 'flowers', depth: 5.6, y: - 0.809, size: 3.666, sway: 0.01 }
        ],
        copies: [],
        petalSize: [ 0.1, 0.08 ],
        petalsCount: 45,
        view: { x: 0, y: 0.1, targetY: - 0.05, fov: 50, tallFov: 76, sway: 1 }
    }
}

for(const [ id, world ] of Object.entries(worlds))
{
    world.id = id
    world.sources = [
        ...world.files.map((name) => ({ name, type: 'texture', path: `worlds/${id}/${name}.webp` })),
        ...(world.layers.some(({ volume }) => volume) ? [ { name: 'volume', type: 'data', path: `worlds/${id}/${world.volumeMap ?? 'bird-height'}.png` } ] : [])
    ]
}

export default worlds
