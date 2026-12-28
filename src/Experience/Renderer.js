import * as THREE from 'three'
import Experience from './Experience.js'

export default class Renderer
{
    constructor()
    {
        this.experience = new Experience()
        this.sizes = this.experience.sizes

        this.instance = new THREE.WebGLRenderer({ canvas: this.experience.canvas, antialias: true })
        this.instance.setClearColor('#1f2f2a')
        this.resize()
    }

    resize()
    {
        this.instance.setPixelRatio(this.sizes.pixelRatio)
        this.instance.setSize(this.sizes.width, this.sizes.height)
    }

    /**
     * Uploads textures one per frame and compiles the shaders of an object still hidden
     */
    async warmUp(object, textures)
    {
        for(const texture of textures)
        {
            this.instance.initTexture(texture)
            await new Promise((resolve) => window.requestAnimationFrame(resolve))
        }

        object.visible = true
        const compiling = this.instance.compileAsync(object, this.experience.camera.instance, this.experience.scene)
        object.visible = false
        await compiling
    }

    update()
    {
        this.instance.render(this.experience.scene, this.experience.camera.instance)
    }

    destroy()
    {
        this.instance.dispose()
    }
}
