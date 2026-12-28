import * as THREE from 'three'
import EventEmitter from './EventEmitter.js'

export default class Resources extends EventEmitter
{
    constructor(sources, anisotropy)
    {
        super()
        this.items = {}
        this.anisotropy = anisotropy
        // Decodes away from the main thread, so the page doesn't stutter
        this.loader = new THREE.ImageBitmapLoader()
        this.loader.setOptions({ imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })

        this.load(sources).then(
            (items) =>
            {
                this.items = items
                this.trigger('ready')
            },
            (error) => this.trigger('error', error)
        )
    }

    /**
     * Returns the textures by name. Whoever asks for them disposes of them.
     */
    async load(sources)
    {
        const textures = await Promise.all(sources.map((source) => this.loadTexture(source)))
        return Object.fromEntries(textures.map((texture, index) => [ sources[index].name, texture ]))
    }

    async loadTexture({ path, type })
    {
        const image = await this.loader.loadAsync(path)
        const texture = new THREE.Texture(image)
        texture.flipY = false
        texture.needsUpdate = true
        texture.addEventListener('dispose', () => image.close())
        if(type === 'texture')
        {
            texture.colorSpace = THREE.SRGBColorSpace
            texture.anisotropy = this.anisotropy
        }
        return texture
    }

    destroy()
    {
        for(const texture of Object.values(this.items))
            texture.dispose()
        this.off('ready')
        this.off('error')
    }
}
