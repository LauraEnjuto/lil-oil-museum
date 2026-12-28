import paintings from './paintings.js'

/**
 * Loaded at the start: a small copy of every painting. The sharp ones load as you walk past,
 * and the layers of a world when you stop in front of it.
 */
export default paintings.map(({ id }) => ({ name: id, type: 'texture', path: `paintings/small/${id}.webp` }))
