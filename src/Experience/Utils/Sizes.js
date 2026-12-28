import EventEmitter from './EventEmitter.js'

export default class Sizes extends EventEmitter
{
    constructor()
    {
        super()
        this.measure()

        this.onResize = () =>
        {
            this.measure()
            this.trigger('resize')
        }
        window.addEventListener('resize', this.onResize)
    }

    measure()
    {
        this.width = Math.max(window.innerWidth, 1)
        this.height = Math.max(window.innerHeight, 1)
        this.aspect = this.width / this.height
        this.pixelRatio = Math.min(window.devicePixelRatio, 2)
    }

    destroy()
    {
        window.removeEventListener('resize', this.onResize)
        this.off('resize')
    }
}
