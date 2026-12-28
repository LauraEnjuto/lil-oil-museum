import * as THREE from 'three'
import Experience from './Experience.js'
import paintings from './paintings.js'
import worlds from './worlds.js'

/**
 * The paper label next to each painting. They are HTML, but hang on the wall: each frame they are
 * placed where the camera sees their spot.
 */
export default class Labels
{
    constructor()
    {
        this.experience = new Experience()
        this.world = this.experience.world
        this.spot = new THREE.Vector3()

        const container = document.querySelector('.labels')
        this.labels = paintings.map(({ id, name, details, note }) =>
        {
            const label = document.createElement('article')
            label.className = 'label'
            label.hidden = true

            const title = document.createElement('h2')
            title.textContent = name
            const technique = document.createElement('p')
            technique.textContent = details
            const origin = document.createElement('p')
            origin.className = 'label-note'
            origin.textContent = note
            const enter = document.createElement('button')
            enter.type = 'button'
            enter.textContent = 'Entrar en el cuadro'

            label.append(title, technique)
            if(note)
                label.append(origin)
            if(worlds[id])
            {
                label.append(enter)
                label.addEventListener('click', () => this.world.enter())
            }
            container.append(label)
            return label
        })
    }

    update()
    {
        const { camera, sizes } = this.experience
        const { walk, state } = this.world
        const { instance, wallDistance, immersion } = camera
        const tall = sizes.aspect < 1
        const present = 1 - THREE.MathUtils.smoothstep(immersion, 0.12, 0.35)

        this.labels.forEach((label, index) =>
        {
            // Only the painting in front shows its label, so there's no doubt whose it is
            const opacity = present * (1 - THREE.MathUtils.smoothstep(walk.distanceTo(index), 0.12, 0.45))
            const away = opacity === 0 || !this.world.canvases
            if(label.hidden !== away)
                label.hidden = away
            if(away)
                return

            // Beside the frame, low; or under it on tall screens
            const [ width, height ] = paintings[index].size
            const x = walk.placeOf(index) * walk.spacing + (tall ? - width - 0.07 : width + 0.2)
            this.spot.set(x, - height - (tall ? 0.32 : 0.07), - 0.12).project(instance)
            const left = (this.spot.x + 1) / 2 * sizes.width
            const top = (1 - this.spot.y) / 2 * sizes.height
            const scale = wallDistance / Math.max(instance.position.z, 0.1)
            label.style.transform = `translate(${left.toFixed(2)}px, ${top.toFixed(2)}px) scale(${scale.toFixed(4)}) translateY(${tall ? 0 : - 100}%)`
            label.style.opacity = opacity
            label.inert = index !== walk.nearest || state !== 'gallery'
        })
    }
}
