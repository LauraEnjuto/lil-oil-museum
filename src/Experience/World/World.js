import * as THREE from 'three'
import Experience from '../Experience.js'
import EventEmitter from '../Utils/EventEmitter.js'
import spring from '../Utils/spring.js'
import paintings from '../paintings.js'
import worlds from '../worlds.js'
import Walk from '../Walk.js'
import Canvas from './Canvas.js'
import Room from './Room.js'
import PaintedWorld from './PaintedWorld.js'

const MAX_DEPTH = 1.8
// Seconds of steady push in each direction; the spring rounds off both ends
const ENTER_TIME = 2.3
const LEAVE_TIME = 1.9
const SOFTNESS = 0.8
// The opening: a while inside the first painting, then a slow way out
const INTRO_HOLD = 3.4
const INTRO_LEAVE_TIME = 3.4
// How far it may approach while the layers are still loading: the canvas is still flat there
const FLAT = 0.05
const LEAN = 0.045

/**
 * States: loading → intro → leaving → gallery → entering → inside → leaving → gallery.
 * Entering and leaving are the same path in both directions, so they can be undone halfway.
 */
export default class World extends EventEmitter
{
    constructor()
    {
        super()
        this.experience = new Experience()
        this.camera = this.experience.camera
        this.time = this.experience.time
        this.pointer = this.experience.pointer
        this.walk = new Walk()
        this.state = 'loading'
        this.current = 0
        this.opened = - 1
        this.failed = - 1
        this.pull = 0
        this.goal = 0
        this.immersion = { value: 0, velocity: 0 }
        this.lean = { value: 0, velocity: 0 }
        this.invited = false
        this.leaveTime = LEAVE_TIME
        this.raycaster = new THREE.Raycaster()
        this.light = new THREE.Vector2()

        this.experience.resources.on('ready', () =>
        {
            this.canvases = paintings.map((data, index) => new Canvas(data, index))
            this.hang()
            this.room = new Room()
            this.open()
        })
    }

    /**
     * The visit starts inside a painting; coming out of it reveals the museum
     */
    async open()
    {
        const index = Math.min(1, paintings.length - 1)
        this.walk.start(index)
        this.current = index
        this.camera.view = worlds[paintings[index].id].view
        if(!this.experience.reducedMotion)
            await this.openWorld(index)
        if(!this.painted)
        {
            this.setState('gallery')
            return
        }
        this.goal = 1
        this.immersion.value = 1
        this.held = 0
        this.leaveTime = INTRO_LEAVE_TIME
        this.setState('intro')
    }

    setState(state)
    {
        this.state = state
        this.trigger('state', state)
    }

    pick(x, y)
    {
        if(!this.canvases)
            return - 1
        this.raycaster.setFromCamera(new THREE.Vector2(x, y), this.camera.instance)
        const [ hit ] = this.raycaster.intersectObjects(this.canvases.map(({ mesh }) => mesh))
        return hit?.object.userData.index ?? - 1
    }

    /**
     * Loads the layers of a painting. Only one world is kept in memory.
     */
    async openWorld(index)
    {
        if(this.opened === index)
            return
        this.closeWorld()
        this.opened = index

        const { resources, renderer } = this.experience
        const config = worlds[paintings[index].id]
        let items = null
        try
        {
            items = await resources.load(config.sources)
        }
        catch
        {
            if(this.opened === index)
            {
                this.opened = - 1
                this.failed = index
                if(this.state === 'entering')
                    this.leave()
                this.trigger('worldError')
            }
            return
        }

        // Everything reaches the graphics card now, not in the middle of the trip
        const painted = new PaintedWorld(this.canvases[index], config, items)
        await renderer.warmUp(painted.group, Object.values(items))

        // Another painting was chosen meanwhile
        if(this.opened !== index)
        {
            painted.destroy()
            return
        }
        this.painted = painted
    }

    closeWorld()
    {
        this.painted?.destroy()
        this.painted = null
        this.opened = - 1
    }

    /**
     * Takes a painting to the middle, or enters it if it's already there
     */
    choose(index)
    {
        if(this.state !== 'gallery')
            return
        if(index === this.walk.nearest)
            this.enter()
        else
            this.walk.goTo(index)
    }

    // Not every painting has its world yet
    canEnter(index)
    {
        return paintings[index].id in worlds
    }

    enter()
    {
        if(this.state === 'gallery' && !this.canEnter(this.walk.nearest))
            return
        if(this.state === 'gallery' && this.immersion.value < 0.05)
        {
            this.current = this.walk.nearest
            this.walk.goTo(this.current)
            this.failed = - 1
            this.openWorld(this.current)
        }
        else if(this.state !== 'leaving' && this.state !== 'gallery')
            return
        this.camera.view = worlds[paintings[this.current].id].view
        this.camera.depth = 0
        this.pull = 0
        this.leaveTime = LEAVE_TIME
        this.setState('entering')
    }

    leave()
    {
        if([ 'intro', 'inside', 'entering' ].includes(this.state))
            this.setState('leaving')
    }

    /**
     * Wheel: walks along the wall. Inside, up moves closer to the bird and down moves away, until it leaves.
     */
    scroll(amount)
    {
        if(this.state === 'intro')
            this.leave()
        else if(this.state === 'gallery')
            this.walk.push(amount * 0.0022)
        else if(this.state === 'inside')
        {
            this.pull = amount > 0 && this.camera.depth === 0 ? this.pull + amount : 0
            this.camera.depth = THREE.MathUtils.clamp(this.camera.depth - amount * 0.002, 0, MAX_DEPTH)
            if(this.pull >= 200)
                this.leave()
        }
    }

    updateImmersion()
    {
        const { immersion } = this
        const delta = this.time.delta / 1000
        const entering = [ 'intro', 'entering', 'inside' ].includes(this.state)

        if(this.state === 'intro')
        {
            this.held += delta
            if(this.held > INTRO_HOLD)
                this.leave()
        }

        if(this.experience.reducedMotion)
            this.fadeImmersion(entering, delta)
        else
        {
            const limit = this.painted ? 1 : FLAT
            if(entering)
                this.goal = Math.min(this.goal + delta / ENTER_TIME, limit)
            else
                this.goal = Math.max(this.goal - delta / this.leaveTime, 0)
            spring(immersion, this.goal, SOFTNESS, delta)
        }

        if(this.state === 'entering' && immersion.value > 0.97)
            this.setState('inside')
        else if(this.state === 'leaving' && this.goal === 0 && immersion.value < 0.12)
            this.setState('gallery')

        // Leans towards the painting when it's pointed at: the invitation to go in
        const invited = this.invited && this.state === 'gallery' && !this.experience.reducedMotion
        spring(this.lean, invited ? LEAN : 0, 0.7, delta)

        this.camera.immersion = immersion.value + this.lean.value * (1 - immersion.value)
        this.painted?.setProgress(immersion.value)
    }

    /**
     * Reduced motion: fades out, jumps and fades in instead of travelling
     */
    fadeImmersion(entering, delta)
    {
        const { style } = this.experience.canvas
        const goal = entering && this.painted ? 1 : 0
        if(goal === this.immersion.value)
            return
        this.fade = (this.fade ?? 0) + delta
        style.opacity = 0
        if(this.fade > 0.35)
        {
            this.fade = 0
            this.goal = goal
            this.immersion.value = goal
            style.opacity = ''
        }
    }

    updateWalk()
    {
        const { walk } = this
        // Steps back from the painting before walking on
        if(this.immersion.value < 0.05)
            walk.update()
        this.hang()

        if(this.state === 'gallery' && walk.nearest !== this.current && this.immersion.value < 0.05)
            this.current = walk.nearest

        // Sharp paintings only around the visitor, and not while rushing past
        if(Math.abs(walk.velocity) < 4)
            this.canvases.forEach((canvas, index) => canvas.setNear(walk.distanceTo(index)))

        // Gets the world ready while the visitor looks at the painting
        if(this.state === 'gallery' && walk.settled && this.immersion.value < 0.01 && this.failed !== this.current && this.canEnter(this.current))
            this.openWorld(this.current)
    }

    /**
     * Each painting hangs on the lap closest to the visitor, so the last and the first are neighbours
     */
    hang()
    {
        const { walk } = this
        this.canvases?.forEach((canvas, index) => canvas.place(walk.placeOf(index) * walk.spacing))
        this.painted?.group.position.copy(this.painted.canvas.center)
    }

    resize()
    {
        this.hang()
    }

    update()
    {
        if(!this.canvases)
            return

        this.updateWalk()
        this.updateImmersion()
        this.room.update(this.walk)
        this.experience.sound.update(paintings[this.current].id, this.immersion.value)

        // Point on the wall under the pointer
        const { instance } = this.camera
        const reach = Math.tan(THREE.MathUtils.degToRad(instance.fov / 2)) * Math.max(instance.position.z, 3)
        this.light.set(
            instance.position.x + this.pointer.smoothX * reach * instance.aspect,
            instance.position.y + this.pointer.smoothY * reach + 0.25
        )
        this.canvases.forEach((canvas) => canvas.update(this.light))

        if(this.painted && !this.experience.reducedMotion)
            this.painted.uniforms.uTime.value = this.time.elapsed / 1000
    }

    destroy()
    {
        this.closeWorld()
        this.canvases?.forEach((canvas) => canvas.destroy())
        this.room?.destroy()
    }
}
