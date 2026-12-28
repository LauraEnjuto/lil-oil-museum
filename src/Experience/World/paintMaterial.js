import * as THREE from 'three'
import vertexShader from '../../shaders/paint/vertex.glsl'
import fragmentShader from '../../shaders/paint/fragment.glsl'

// Used by every layer without volume
const flatHeight = new THREE.DataTexture(new Uint8Array([ 0, 0, 0, 255 ]), 1, 1)
flatHeight.needsUpdate = true

/**
 * Oil paint lit by a raking light. `shared` holds the uniforms common to a whole painting.
 */
export default function createPaintMaterial(map, shared, { sway = 0, volume = 0, breath = 1, heightMap = flatHeight, softEdge = false, onCanvas = [ 0, 0, 1, 1 ] } = {})
{
    return new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader,
        transparent: true,
        depthWrite: false,
        uniforms:
        {
            uMap: new THREE.Uniform(map),
            uHeightMap: new THREE.Uniform(heightMap),
            uSway: new THREE.Uniform(sway),
            uVolume: new THREE.Uniform(volume),
            uBreath: new THREE.Uniform(breath),
            uSoftEdge: new THREE.Uniform(softEdge ? 1 : 0),
            uOnCanvas: new THREE.Uniform(new THREE.Vector4(...onCanvas)),
            uOpacity: new THREE.Uniform(1),
            ...shared
        }
    })
}
