import * as THREE from 'three'
import Sizes from './Utils/Sizes.js'
import Time from './Utils/Time.js'
import Resources from './Utils/Resources.js'
import Pointer from './Utils/Pointer.js'
import Debug from './Utils/Debug.js'
import Camera from './Camera.js'
import Renderer from './Renderer.js'
import Sound from './Sound.js'
import Interface from './Interface.js'
import World from './World/World.js'
import sources from './sources.js'

let instance = null

export default class Experience
{
    constructor(canvas)
    {
        if(instance)
            return instance
        instance = this

        this.canvas = canvas
        this.reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches

        // Setup
        this.debug = new Debug()
        this.sizes = new Sizes()
        this.time = new Time()
        this.pointer = new Pointer()
        this.scene = new THREE.Scene()
        this.camera = new Camera()
        this.renderer = new Renderer()
        this.resources = new Resources(sources, this.renderer.instance.capabilities.getMaxAnisotropy())
        this.sound = new Sound()
        this.world = new World()
        this.interface = new Interface()

        this.sizes.on('resize', () => this.resize())
        this.time.on('tick', () => this.update())

        if(this.debug.active)
            window.experience = this
    }

    resize()
    {
        this.world.resize()
        this.camera.resize()
        this.renderer.resize()
    }

    update()
    {
        this.pointer.update(this.time.delta)
        this.world.update()
        this.camera.update()
        this.interface.update()
        this.renderer.update()
    }

    destroy()
    {
        this.sizes.destroy()
        this.time.destroy()
        this.pointer.destroy()
        this.interface.destroy()
        this.world.destroy()
        this.sound.destroy()
        this.resources.destroy()
        this.renderer.destroy()
        this.debug.destroy()
        instance = null
    }
}
