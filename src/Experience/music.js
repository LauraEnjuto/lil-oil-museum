export const ROOM = 'room'

/**
 * One piece per painting, by its id, plus the one of the room. The files are in static/music/.
 * `level` evens them out: they were recorded at very different volumes.
 */
export const tracks = {
    // Erik Satie, Gymnopédie no. 1
    'room': { level: 0.98 },
    // Camille Saint-Saëns, «Volière» (The Carnival of the Animals)
    'robin-blue': { level: 1.27 },
    // Edvard Grieg, «Morning Mood» (Peer Gynt)
    'robin-pink': { level: 0.38 },
    // Claude Debussy, Arabesque no. 2
    'robin-ochre': { level: 0.9 },
    // Gustav Mahler, Adagietto (Symphony no. 5)
    'the-kiss': { level: 1.22 },
    // Franz Liszt, Consolation no. 3
    'white-roses': { level: 0.45 },
    // Antonio Vivaldi, «Autumn», 2nd movement (The Four Seasons)
    'autumn': { level: 2.45 },
    // Franz Liszt, Liebestraum no. 3
    'pink-roses': { level: 0.6 },
    // Léo Delibes, Pizzicato (Sylvia)
    'ballerinas': { level: 1.66 },
    // Jean-Philippe Rameau, Gavotte
    'fruit': { level: 0.58 },
    // Claude Debussy, «La fille aux cheveux de lin»
    'siesta': { level: 1.96 }
}
