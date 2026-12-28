import EventEmitter from './EventEmitter.js'

export default class Time extends EventEmitter
{
    constructor()
    {
        super()
        this.current = performance.now()
        this.elapsed = 0
        this.delta = 16

        const tick = () =>
        {
            const now = performance.now()
            // Clamped so nothing jumps when coming back to the tab
            this.delta = Math.min(now - this.current, 100)
            this.current = now
            this.elapsed += this.delta
            this.trigger('tick')
            this.frame = window.requestAnimationFrame(tick)
        }
        this.frame = window.requestAnimationFrame(tick)
    }

    destroy()
    {
        window.cancelAnimationFrame(this.frame)
        this.off('tick')
    }
}
