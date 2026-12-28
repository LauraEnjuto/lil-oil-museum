/**
 * Pointer in -1..1, plus a smoothed copy for the camera and the light
 */
export default class Pointer
{
    constructor()
    {
        this.x = 0
        this.y = 0
        this.smoothX = 0
        this.smoothY = 0

        this.onMove = (event) =>
        {
            this.x = event.clientX / window.innerWidth * 2 - 1
            this.y = - (event.clientY / window.innerHeight * 2 - 1)
        }
        window.addEventListener('pointermove', this.onMove)
    }

    update(delta)
    {
        const ease = 1 - Math.exp(- delta * 0.004)
        this.smoothX += (this.x - this.smoothX) * ease
        this.smoothY += (this.y - this.smoothY) * ease
    }

    destroy()
    {
        window.removeEventListener('pointermove', this.onMove)
    }
}
