import * as THREE from 'three'
import Experience from './Experience.js'

const { lerp, smoothstep, degToRad, radToDeg } = THREE.MathUtils
const FOV = 40
const HALF_TAN = Math.tan(degToRad(FOV / 2))

// The layers are drawn to be seen from here
export const VIEW_DISTANCE = 3.35
// Where the camera ends up, behind the wall
const INSIDE_Z = - 0.6
// Keeps the approach even: without it the frame would rush past at the end
const APPROACH = 2.2
const MAX_ASPECT = 1.85

/**
 * Its place depends only on two numbers: where along the wall (Walk) and how deep into a painting
 * (`immersion`, from 0 on the wall to 1 inside). So any move can be stopped or undone halfway.
 */
export default class Camera
{
    constructor()
    {
        this.experience = new Experience()
        this.sizes = this.experience.sizes
        this.time = this.experience.time
        this.pointer = this.experience.pointer

        this.instance = new THREE.PerspectiveCamera(FOV, this.sizes.aspect, 0.05, 80)
        this.target = new THREE.Vector3()
        this.immersion = 0
        this.view = { x: 0, y: 0, targetY: 0, fov: FOV, tallFov: FOV }
        this.depth = 0
        this.smoothDepth = 0
    }

    /**
     * From the wall: one painting in the middle with its label, and room for the next to peek in
     */
    get wallDistance()
    {
        const { aspect } = this.sizes
        return Math.max(4.7, (aspect < 1 ? 1.42 : 2.75) / aspect / HALF_TAN)
    }

    resize()
    {
        this.instance.aspect = this.sizes.aspect
        this.instance.updateProjectionMatrix()
    }

    update()
    {
        const { instance, target, view, immersion, pointer, wallDistance } = this

        this.smoothDepth += (this.depth - this.smoothDepth) * (1 - Math.exp(- this.time.delta * 0.004))

        // Straight ahead through the middle of the frame…
        const start = wallDistance + APPROACH
        const z = start * Math.pow((INSIDE_Z + APPROACH) / start, immersion) - APPROACH
        // …and towards the spot of each world only once the frame is out of sight
        const settle = smoothstep(immersion, 0.45, 1)
        // On tall screens the painting hangs above the middle, leaving room for its label
        const drop = (this.sizes.aspect < 1 ? - 0.2 : 0) * wallDistance * HALF_TAN * (1 - smoothstep(immersion, 0, 0.5))

        const x = this.experience.world.walk.x + view.x * settle
        const sway = lerp(0.22, view.sway ?? 0.75, immersion)
        instance.position.set(
            x + pointer.smoothX * sway,
            view.y * settle + drop + pointer.smoothY * sway * 0.55,
            z - this.smoothDepth * smoothstep(immersion, 0.4, 1)
        )
        // Looks a little ahead while walking
        const lead = this.experience.world.walk.velocity * 0.09 * (1 - settle)
        target.set(x + lead, view.targetY * settle + drop, - 8 * smoothstep(immersion, 0, 0.7))
        instance.lookAt(target)

        // Tall screens open the angle, or the bird wouldn't fit
        const { aspect } = this.sizes
        let wide = aspect < 1 ? view.tallFov : view.fov
        // and very wide ones close it, or they would see past the end of the scene
        if(aspect > MAX_ASPECT)
            wide = 2 * radToDeg(Math.atan(Math.tan(degToRad(wide / 2)) * MAX_ASPECT / aspect))
        const fov = lerp(FOV, wide, settle)
        if(fov !== instance.fov)
        {
            instance.fov = fov
            instance.updateProjectionMatrix()
        }
        instance.updateMatrixWorld()
    }
}
