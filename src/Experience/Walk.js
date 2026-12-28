import Experience from './Experience.js'
import paintings from './paintings.js'
import spring from './Utils/spring.js'

const COUNT = paintings.length
const NUDGE = 0.12

/**
 * Walk along the wall. Positions are counted in paintings: 0 is the first, 1 the second…
 * The wall is a ring: after the last comes the first again, so positions go on without end
 * in both directions. Indices always stay between 0 and the last painting.
 */
export default class Walk
{
    constructor()
    {
        this.experience = new Experience()
        this.time = this.experience.time
        this.value = 0
        this.velocity = 0
        this.target = 0
        this.stop = 0
        this.dragging = false
        this.idle = 0
        this.pace = 0.5
    }

    // Distance between paintings: the label goes in between, or below on tall screens
    get spacing()
    {
        return this.experience.sizes.aspect < 1 ? 2.5 : 3.7
    }

    get x()
    {
        return this.value * this.spacing
    }

    get nearest()
    {
        return this.wrap(Math.round(this.value))
    }

    get settled()
    {
        return !this.dragging && Math.abs(this.value - this.stop) < 0.02 && Math.abs(this.velocity) < 0.08
    }

    // Position within the first lap
    wrap(position)
    {
        return (position % COUNT + COUNT) % COUNT
    }

    /**
     * Position of a painting in the lap that leaves it closest to the visitor
     */
    placeOf(index)
    {
        return index + Math.round((this.value - index) / COUNT) * COUNT
    }

    distanceTo(index)
    {
        return Math.abs(this.placeOf(index) - this.value)
    }

    start(index)
    {
        Object.assign(this, { value: index, target: index, stop: index, velocity: 0 })
    }

    /**
     * To a painting, by the shortest way round
     */
    goTo(index)
    {
        this.go(this.placeOf(index))
    }

    go(position)
    {
        this.stop = position
        this.target = position
        // Longer walks take a little longer
        this.pace = 0.5 + Math.min(Math.abs(this.target - this.value), 10) * 0.06
    }

    /**
     * Free movement with the wheel; it stops at a painting when the wheel does
     */
    push(amount)
    {
        this.target += amount
        this.idle = 0
        this.pace = 0.5
    }

    startDrag()
    {
        this.dragging = true
        this.target = this.value
    }

    drag(amount)
    {
        this.target += amount
    }

    endDrag()
    {
        this.dragging = false
        // A flick carries on to the next ones
        const carried = this.value + this.velocity * 0.22
        const from = this.stop
        let stop = Math.round(carried)
        if(stop === from && Math.abs(carried - from) > NUDGE)
            stop += Math.sign(carried - from)
        this.go(stop)
    }

    update()
    {
        const delta = this.time.delta / 1000

        if(!this.dragging && this.target !== this.stop)
        {
            this.idle += delta
            if(this.idle > 0.16)
            {
                // Even a small push reaches the next painting
                const moved = this.target - this.stop
                const direction = Math.sign(moved)
                this.go(this.stop + direction * Math.max(Math.round(Math.abs(moved)), Math.abs(moved) > NUDGE ? 1 : 0))
            }
        }

        if(this.experience.reducedMotion)
            Object.assign(this, { value: this.target, velocity: 0 })
        else
            spring(this, this.target, this.dragging ? 0.07 : this.pace, delta)
    }
}
