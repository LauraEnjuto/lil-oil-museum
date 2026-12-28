/**
 * Paintings on the wall, from left to right. `mood` is the colour the room takes. `ratio` is width / height.
 * Those with a world in worlds.js can be entered.
 */
const paintings = [
    {
        id: 'robin-blue',
        mood: '#48708c',
        name: 'Petirrojo azul',
        details: 'Óleo sobre lienzo, 2026',
        note: 'Obra original de: Nataly Derevyanko'
    },
    {
        id: 'robin-pink',
        mood: '#8a6674',
        name: 'Petirrojo rosa',
        details: 'Óleo sobre lienzo, 2026',
        note: 'Obra original de: Nataly Derevyanko'
    },
    {
        id: 'robin-ochre',
        mood: '#8d7142',
        name: 'Petirrojo ocre',
        details: 'Óleo sobre lienzo, 2026',
        note: 'Obra original de: Nataly Derevyanko'
    },
    {
        id: 'the-kiss',
        mood: '#80682c',
        ratio: 0.654,
        name: 'El beso',
        details: 'Óleo sobre lienzo, 2014',
        note: 'Obra original de: Gustav Klimt'
    },
    {
        id: 'white-roses',
        mood: '#4f6468',
        ratio: 0.81,
        name: 'Rosas blancas',
        details: 'Óleo sobre lienzo, 2010',
        note: 'Obra original de: Lola Ades'
    },
    {
        id: 'autumn',
        mood: '#8a6236',
        ratio: 0.746,
        name: 'Otoño en el arroyo',
        details: 'Óleo sobre lienzo, 2011',
        note: ''
    },
    {
        id: 'pink-roses',
        mood: '#7d7762',
        ratio: 0.735,
        name: 'Rosas',
        details: 'Óleo sobre lienzo, 2010',
        note: 'Obra original de: Lola Ades'
    },
    {
        id: 'ballerinas',
        mood: '#8f6a66',
        ratio: 0.665,
        name: 'Bailarinas',
        details: 'Óleo sobre lienzo, 2016',
        note: 'Obra original de: Konstantin Razumov, «Is Mum out there?»'
    },
    {
        id: 'fruit',
        mood: '#7c7058',
        ratio: 1.741,
        name: 'Peras y manzanas',
        details: 'Óleo sobre lienzo, 2011',
        note: ''
    },
    {
        id: 'siesta',
        mood: '#4f7590',
        ratio: 1.222,
        name: 'Siesta entre flores',
        details: 'Óleo sobre lienzo, 2025',
        note: 'Obra original de: Konstantin Razumov'
    }
]

// Half width and half height on the wall: all of them take up about the same room
for(const painting of paintings)
{
    const { ratio = 1 } = painting
    const width = Math.min(Math.sqrt(ratio), 1.15)
    painting.size = [ width, width / ratio ]
}

// ?cuadros=20 repeats them, to see how a longer wall feels. Never fewer, or the ring would show gaps
const count = Math.min(Math.max(Number(new URLSearchParams(window.location.search).get('cuadros')) || 0, paintings.length), 60)

export default Array.from({ length: count }, (_, index) => paintings[index % paintings.length])
