import * as THREE from 'three'
import Experience from '../Experience.js'
import createPaintMaterial from './paintMaterial.js'
import { VIEW_DISTANCE } from '../Camera.js'
import petalsVertexShader from '../../shaders/petals/vertex.glsl'
import petalsFragmentShader from '../../shaders/petals/fragment.glsl'

const { lerp, smoothstep } = THREE.MathUtils
const BACKGROUND_REACH = 1.8
// Just behind the wall, so its opening trims what goes past the canvas
const PRESSED = 0.16

/**
 * A painting in depth, described in worlds.js. On the wall all the layers are pressed flat against
 * the canvas; they unfold backwards as the camera comes in, growing with their distance.
 */
export default class PaintedWorld
{
    constructor(canvas, config, items)
    {
        this.experience = new Experience()
        this.items = items
        this.canvas = canvas
        this.config = config
        this.uniforms = canvas.uniforms

        this.group = new THREE.Group()
        this.group.visible = false
        this.group.position.copy(canvas.center)
        // The layers are measured in half heights of the canvas
        this.group.scale.set(canvas.data.size[1], canvas.data.size[1], 1)
        this.experience.scene.add(this.group)

        this.setLayers()
        this.setPetals()
        this.setDebug()
    }

    setLayers()
    {
        this.meshes = []
        this.config.layers.forEach((layer, index) => this.addLayer({ ...layer, order: index + 1 }))
        this.copies = this.config.copies.map((copy) => this.addLayer(copy))
    }

    addLayer({ name, depth, order, scale: resize = 1, x = 0, y = 0, mirror = false, sway = 0, volume = 0, breath = 1, size = 1, repeat = false, lying = false, stand = null, cup = null, pole = null })
    {
        const { image } = this.items[name]
        const segments = volume ? 160 : lying || stand || cup || pole ? 64 : 24
        const geometry = new THREE.PlaneGeometry(2 * size, 2 * size * image.height / image.width, segments, segments)
        if(name === 'background')
            this.extendPastEdges(geometry, this.items[name], repeat)
        const [ width, height ] = [ (mirror ? - resize : resize) * size / this.canvas.data.size[0] * this.canvas.data.size[1], resize * size * image.height / image.width ]
        const material = createPaintMaterial(this.items[name], this.uniforms, {
            onCanvas: [ 0.5 + (x * this.canvas.data.size[1] / this.canvas.data.size[0] - width) / 2, 0.5 + (y - height) / 2, width, height ],
            sway,
            volume,
            breath,
            softEdge: size === 1 && !volume,
            heightMap: volume ? this.items.volume : undefined
        })

        const mesh = new THREE.Mesh(geometry, material)
        Object.assign(mesh.userData, { depth, x, y, width: mirror ? - resize : resize, height: resize })
        // Shaped ones are turned round vertex by vertex, and would show their back
        if(mirror)
            material.side = THREE.DoubleSide
        if(cup)
            this.shape(mesh, (x, y) => this.cupDepth(cup, x, y))
        else if(pole)
            this.shape(mesh, (x, y) => this.poleDepth(pole, y))
        else if(lying || stand)
            this.shape(mesh, (x, y) => this.standDepth(stand, x, y))
        mesh.renderOrder = order
        // Vertices move in the shader
        mesh.frustumCulled = false
        this.group.add(mesh)
        this.meshes.push(mesh)
        return mesh
    }

    /**
     * Depth of the floor at a height of the canvas. It is a flat plane, so seen from the front nothing changes
     */
    floorDepth(y)
    {
        const { near, far, top = 1 } = this.config.floor
        const start = 1 / (VIEW_DISTANCE + near)
        const slope = (start - 1 / (VIEW_DISTANCE + far)) / (top + 1)
        const depth = 1 / Math.max(start - slope * (y + 1), 0.001) - VIEW_DISTANCE
        // A floor that ends at a wall doesn't go on behind it
        return Math.min(Math.max(depth, near * 0.9), top < 1 ? far : far * 1.8)
    }

    /**
     * Gives each vertex its own depth
     */
    shape({ geometry, userData }, depthAt)
    {
        const { array } = geometry.attributes.position
        const flat = array.slice()
        const depths = new Float32Array(flat.length / 3)
        for(let i = 0; i < depths.length; i++)
        {
            flat[i * 3] = flat[i * 3] * userData.width + userData.x
            flat[i * 3 + 1] = flat[i * 3 + 1] * userData.height + userData.y
            depths[i] = depthAt(flat[i * 3], flat[i * 3 + 1])
        }
        Object.assign(userData, { flat, depths, unfolded: - 1 })
    }

    /**
     * That of the floor under it, or that of the place where it stands
     */
    standDepth(stand, x, y)
    {
        const [ foot, lean ] = stand ? this.footAt(stand, x) : [ y, 1 ]
        return this.floorDepth(y > foot ? lerp(foot, y, lean) : y)
    }

    /**
     * Hollow, like an open parasol: from its hub to the points of its rim
     */
    cupDepth({ hub, rim }, x, y)
    {
        const [ px, py ] = [ x - hub[0], y - hub[1] ]
        for(let i = 0; i < rim.length; i++)
        {
            const [ from, to ] = [ rim[i], rim[(i + 1) % rim.length] ]
            const [ ax, ay, bx, by ] = [ from[0] - hub[0], from[1] - hub[1], to[0] - hub[0], to[1] - hub[1] ]
            const area = ax * by - ay * bx
            const a = (px * by - py * bx) / area
            const b = (ax * py - ay * px) / area
            if(a < - 0.0001 || b < - 0.0001)
                continue
            const out = a + b
            if(out < 0.0001)
                return hub[2]
            return lerp(hub[2], (from[2] * a + to[2] * b) / out, Math.pow(Math.min(out, 1), 1.4))
        }
        return hub[2]
    }

    poleDepth([ top, bottom ], y)
    {
        const amount = Math.min(Math.max((top[0] - y) / (top[0] - bottom[0]), 0), 1)
        return lerp(top[1], bottom[1], amount)
    }

    /**
     * Height at which something touches the floor and how much it lies back, along a line of [ x, y, lean ] points
     */
    footAt(points, x)
    {
        const next = points.findIndex(([ start ]) => start > x)
        if(next === 0)
            return points[0].slice(1)
        if(next < 0)
            return points[points.length - 1].slice(1)
        const [ from, to ] = [ points[next - 1], points[next] ]
        const amount = (x - from[0]) / (to[0] - from[0])
        return [ lerp(from[1], to[1], amount), lerp(from[2], to[2], amount) ]
    }

    unfoldFloor({ geometry, userData }, from, amount, [ asideX, asideY ])
    {
        const key = [ from, amount, asideX, asideY ].join()
        if(userData.unfolded === key)
            return
        userData.unfolded = key
        const { position } = geometry.attributes
        const { flat, depths } = userData
        for(let i = 0; i < depths.length; i++)
        {
            const depth = lerp(PRESSED, depths[i], amount)
            const growth = (from + depth) / from
            position.setXYZ(i, flat[i * 3] * growth - asideX * (growth - 1), flat[i * 3 + 1] * growth - asideY * (growth - 1), - depth)
        }
        position.needsUpdate = true
    }

    /**
     * The background goes on past its own edges, mirrored unless it was painted to be repeated: wide screens see further than it was painted
     */
    extendPastEdges(geometry, texture, repeat)
    {
        geometry.scale(BACKGROUND_REACH, BACKGROUND_REACH, 1)
        const { uv } = geometry.attributes
        for(let i = 0; i < uv.array.length; i++)
            uv.array[i] = (uv.array[i] - 0.5) * BACKGROUND_REACH + 0.5
        texture.wrapS = repeat ? THREE.RepeatWrapping : THREE.MirroredRepeatWrapping
        texture.wrapT = repeat === 'both' ? THREE.RepeatWrapping : THREE.MirroredRepeatWrapping
    }

    setPetals()
    {
        this.petals = this.createPetals(() =>
        {
            const depth = 3.5 + Math.random() * 11
            return [ (Math.random() - 0.5) * (4 + depth), 0, - depth ]
        })
        this.petals.renderOrder = 10
    }

    createPetals(place)
    {
        const { petalsCount = 70 } = this.config
        const plane = new THREE.PlaneGeometry(...this.config.petalSize)
        const geometry = new THREE.InstancedBufferGeometry()
        geometry.index = plane.index
        geometry.attributes.position = plane.attributes.position
        geometry.attributes.uv = plane.attributes.uv
        geometry.instanceCount = petalsCount

        const offsets = new Float32Array(petalsCount * 3)
        const seeds = new Float32Array(petalsCount)
        for(let i = 0; i < petalsCount; i++)
        {
            offsets.set(place(), i * 3)
            seeds[i] = Math.random()
        }
        geometry.setAttribute('aOffset', new THREE.InstancedBufferAttribute(offsets, 3))
        geometry.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seeds, 1))

        const material = new THREE.ShaderMaterial({
            vertexShader: petalsVertexShader,
            fragmentShader: petalsFragmentShader,
            transparent: true,
            depthWrite: false,
            side: THREE.DoubleSide,
            uniforms:
            {
                uMap: new THREE.Uniform(this.items.petal),
                uTime: this.uniforms.uTime,
                uInside: this.uniforms.uInside
            }
        })
        const mesh = new THREE.Mesh(geometry, material)
        mesh.frustumCulled = false
        this.group.add(mesh)
        return mesh
    }

    setDebug()
    {
        const { debug } = this.experience
        if(!debug.active)
            return
        this.folder = debug.ui.addFolder(this.config.id)
        this.folder.add(this.uniforms.uInside, 'value', 0, 1).name('inside').listen()
        this.folder.add(this.uniforms.uLightStrength, 'value', 0, 1.5).name('light')
    }

    /**
     * `amount` goes from 0, pressed behind the canvas, to 1, with all its depth
     */
    unfold(amount)
    {
        // While they are flat, seen from wherever the camera is they fall exactly on the canvas
        const { position: eye } = this.experience.camera.instance
        const from = Math.max(eye.z, VIEW_DISTANCE)
        const height = this.canvas.data.size[1]
        const aside = [ eye.x - this.canvas.center.x, eye.y - this.canvas.center.y ].map((each) => each / height * (1 - amount))
        for(const mesh of this.meshes)
        {
            const { position, scale, userData } = mesh
            if(userData.depths)
            {
                this.unfoldFloor(mesh, from, amount, aside)
                continue
            }
            const depth = lerp(PRESSED, userData.depth, amount)
            const growth = (from + depth) / from
            position.set(userData.x * growth - aside[0] * (growth - 1), userData.y * growth - aside[1] * (growth - 1), - depth)
            scale.set(userData.width * growth, userData.height * growth, 1)
        }
    }

    /**
     * 0 is the flat canvas on the wall, 1 is standing inside
     */
    setProgress(progress)
    {
        this.group.visible = progress > 0.05
        // The canvas melts away while the layers are still flat behind it, so the change can't be seen
        this.canvas.setOpacity(1 - smoothstep(progress, 0.05, 0.14))
        this.unfold(smoothstep(progress, 0.14, 0.95))

        const inside = smoothstep(progress, 0.2, 0.9)
        this.uniforms.uInside.value = inside
        // Gentler relief up close, where every brushstroke is already huge
        this.uniforms.uLightStrength.value = 1 - inside * 0.5
        this.copies.forEach(({ material }) => { material.uniforms.uOpacity.value = smoothstep(progress, 0.18, 0.42) })
    }

    destroy()
    {
        this.folder?.destroy()
        this.canvas.setOpacity(1)
        this.group.removeFromParent()
        this.group.traverse((child) =>
        {
            child.geometry?.dispose()
            child.material?.dispose()
        })
        Object.values(this.items).forEach((texture) => texture.dispose())
    }
}
