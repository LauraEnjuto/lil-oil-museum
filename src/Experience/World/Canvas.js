import * as THREE from 'three'
import Experience from '../Experience.js'
import createPaintMaterial from './paintMaterial.js'

const canvasGeometry = new THREE.PlaneGeometry(2, 2)
const barGeometry = new THREE.BoxGeometry(1, 0.07, 0.2)
const frameMaterial = new THREE.MeshStandardMaterial({ color: '#b98a5e', roughness: 0.7 })

/**
 * One painting hanging on the wall, with its thin wooden frame
 */
export default class Canvas
{
    constructor(data, index)
    {
        this.experience = new Experience()
        this.data = data
        this.index = index
        this.center = new THREE.Vector3()
        this.group = new THREE.Group()
        this.experience.scene.add(this.group)

        this.setMesh()
        this.setFrame()
    }

    setMesh()
    {
        this.uniforms = {
            uTime: new THREE.Uniform(0),
            uInside: new THREE.Uniform(0),
            uLight: new THREE.Uniform(new THREE.Vector2(0.5, 1)),
            uLightStrength: new THREE.Uniform(1)
        }
        this.material = createPaintMaterial(this.experience.resources.items[this.data.id], this.uniforms)
        this.mesh = new THREE.Mesh(canvasGeometry, this.material)
        this.mesh.scale.set(...this.data.size, 1)
        this.mesh.renderOrder = 20
        this.mesh.userData.index = this.index
        this.group.add(this.mesh)
    }

    setFrame()
    {
        const [ width, height ] = this.data.size
        for(let side = 0; side < 4; side++)
        {
            const angle = side * Math.PI / 2
            const bar = new THREE.Mesh(barGeometry, frameMaterial)
            bar.scale.x = (side % 2 ? height : width) * 2 + 0.14
            bar.position.set(Math.sin(angle) * (width + 0.035), Math.cos(angle) * (height + 0.035), - 0.05)
            bar.rotation.z = - angle
            this.group.add(bar)
        }
    }

    /**
     * Swaps the small copy for the sharp painting when the visitor gets near, and frees it when far
     */
    async setNear(distance)
    {
        if(distance > 4 && this.sharp)
        {
            this.material.uniforms.uMap.value = this.experience.resources.items[this.data.id]
            this.sharp.dispose()
            this.sharp = null
        }
        if(distance > 2.2 || this.sharp || this.loading)
            return

        this.loading = true
        try
        {
            this.sharp = await this.experience.resources.loadTexture({ type: 'texture', path: `paintings/${this.data.id}.webp` })
            this.experience.renderer.instance.initTexture(this.sharp)
            this.material.uniforms.uMap.value = this.sharp
            this.loading = false
        }
        catch
        {
            // The small copy stays; tries again after a while
            window.setTimeout(() => { this.loading = false }, 5000)
        }
    }

    place(x)
    {
        this.center.set(x, 0, 0)
        this.group.position.copy(this.center)
    }

    setOpacity(opacity)
    {
        this.material.uniforms.uOpacity.value = opacity
        this.mesh.visible = opacity > 0.001
    }

    update(light)
    {
        const [ width, height ] = this.data.size
        this.uniforms.uLight.value.set((light.x - this.center.x) / width / 2 + 0.5, (light.y - this.center.y) / height / 2 + 0.5)
    }

    destroy()
    {
        this.sharp?.dispose()
        this.material.dispose()
    }
}
