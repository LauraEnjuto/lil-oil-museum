import * as THREE from 'three'
import Experience from '../Experience.js'
import paintings from '../paintings.js'
import vertexShader from '../../shaders/wall/vertex.glsl'
import fragmentShader from '../../shaders/wall/fragment.glsl'

/**
 * Gallery wall. A single plane that follows the camera; its shader draws the lamps, the shadows
 * and the openings, so it costs the same with three paintings or with thirty.
 */
export default class Room
{
    constructor()
    {
        this.experience = new Experience()
        this.scene = this.experience.scene

        this.moods = paintings.map(({ mood }) => new THREE.Color(mood))
        this.material = new THREE.ShaderMaterial({
            vertexShader,
            fragmentShader,
            defines: { COUNT: paintings.length },
            uniforms:
            {
                uSizes: new THREE.Uniform(paintings.map(({ size }) => new THREE.Vector2(...size))),
                uColor: new THREE.Uniform(this.moods[0].clone()),
                uLampColor: new THREE.Uniform(new THREE.Color('#ffeedb')),
                uSpacing: new THREE.Uniform(3)
            }
        })
        this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), this.material)
        this.mesh.position.z = - 0.12

        // Only for the wooden frames
        this.ambient = new THREE.AmbientLight('#dfeee6', 1.1)
        this.lamp = new THREE.DirectionalLight('#ffe9cf', 2.2)
        this.lamp.position.set(0.4, 3, 3)

        this.scene.add(this.mesh, this.ambient, this.lamp)
    }

    update(walk)
    {
        this.mesh.position.x = walk.x
        this.material.uniforms.uSpacing.value = walk.spacing

        // The room takes on the colour of the painting in front
        const place = walk.wrap(walk.value)
        const index = Math.floor(place)
        const next = this.moods[(index + 1) % this.moods.length]
        this.material.uniforms.uColor.value.lerpColors(this.moods[index], next, THREE.MathUtils.smoothstep(place - index, 0.1, 0.9))
    }

    destroy()
    {
        this.scene.remove(this.mesh, this.ambient, this.lamp)
        this.mesh.geometry.dispose()
        this.material.dispose()
    }
}
