import Experience from './Experience.js'
import paintings from './paintings.js'
import Labels from './Labels.js'

const CLICK_SLACK = 6

/**
 * HTML around the canvas: labels, index of paintings, sound, mouse, touch and keyboard
 */
export default class Interface
{
    constructor()
    {
        this.experience = new Experience()
        this.world = this.experience.world
        this.walk = this.world.walk
        this.canvas = this.experience.canvas
        this.touch = window.matchMedia('(pointer: coarse)').matches
        this.shown = - 1
        this.walked = false

        this.labels = new Labels()
        this.setBar()
        this.setIndex()
        this.setSound()
        this.setDrag()
        this.setWheel()
        this.setKeyboard()

        this.world.on('worldError', () => this.showHint('No se ha podido abrir este cuadro. Prueba otra vez.', 6000))
        this.world.on('state', (state) => this.show(state))
        this.experience.resources.on('error', () => this.showError())
    }

    setBar()
    {
        this.back = document.querySelector('.back')
        this.hint = document.querySelector('.hint')
        this.announcer = document.querySelector('.announcer')
        this.back.addEventListener('click', () => this.world.leave())
    }

    /**
     * Every painting with its name, to go straight to one
     */
    setIndex()
    {
        this.index = document.querySelector('.index')
        const list = document.querySelector('.index-list')
        this.entries = paintings.map(({ id, name }, index) =>
        {
            const item = document.createElement('li')
            const button = document.createElement('button')
            button.type = 'button'
            const image = document.createElement('img')
            image.src = `paintings/small/${id}.webp`
            image.alt = ''
            image.loading = 'lazy'
            button.append(image, name)
            button.addEventListener('click', () =>
            {
                this.index.close()
                this.walk.goTo(index)
            })
            item.append(button)
            list.append(item)
            return button
        })

        document.querySelector('.open-index').addEventListener('click', () =>
        {
            this.index.showModal()
            this.entries[this.walk.nearest].focus()
        })
        document.querySelector('.close-index').addEventListener('click', () => this.index.close())
    }

    setSound()
    {
        const { sound } = this.experience
        const button = document.querySelector('.sound')
        const slider = document.querySelector('.sound-level input')
        const show = () =>
        {
            const level = sound.on ? Math.round(sound.volume * 100) : 0
            button.ariaLabel = sound.on ? 'Quitar el sonido' : 'Poner el sonido'
            button.classList.toggle('is-off', !sound.on)
            slider.value = level
            slider.ariaValueText = `${level} %`
            slider.style.setProperty('--level', `${level}%`)
        }
        const { isOpen, open } = this.setSoundLevel(slider)
        // Its own click must not count as the gesture that starts the sound
        button.addEventListener('pointerup', (event) => event.stopPropagation())
        let touched = false
        button.addEventListener('pointerdown', (event) => { touched = event.pointerType === 'touch' })
        button.addEventListener('click', () =>
        {
            // A finger can't hover: the first tap shows the slider, and the next ones switch the sound
            const reveals = touched && !isOpen()
            touched = false
            if(reveals)
                open()
            if(!reveals || !sound.on)
                sound.toggle()
            show()
        })

        // Sliding down to silence must not leave the volume at a whisper for the next time
        let before = sound.volume
        slider.addEventListener('input', () =>
        {
            sound.setVolume(slider.value / 100)
            show()
        })
        slider.addEventListener('change', () =>
        {
            if(sound.on)
                before = sound.volume
            else
                sound.keepVolume(before)
        })
        show()
    }

    /**
     * The volume slider hangs from the button: it shows up under the mouse, with a tap or with the keyboard
     */
    setSoundLevel(slider)
    {
        const control = document.querySelector('.sound-control')
        const isOpen = () => control.classList.contains('is-open')
        const open = () =>
        {
            window.clearTimeout(this.levelTimer)
            control.classList.add('is-open')
        }
        const close = () =>
        {
            window.clearTimeout(this.levelTimer)
            control.classList.remove('is-open')
        }

        control.addEventListener('pointerenter', (event) => { if(event.pointerType !== 'touch') open() })
        control.addEventListener('pointerleave', (event) =>
        {
            // The mouse may wander off while it holds the slider
            if(event.pointerType !== 'touch' && !event.buttons)
                this.levelTimer = window.setTimeout(close, 300)
        })
        slider.addEventListener('pointerup', (event) =>
        {
            if(event.pointerType !== 'touch' && !control.matches(':hover'))
                close()
        })
        control.addEventListener('focusin', (event) => { if(event.target.matches(':focus-visible')) open() })
        control.addEventListener('focusout', (event) =>
        {
            if(!control.contains(event.relatedTarget) && !control.matches(':hover'))
                close()
        })
        this.onOutside = (event) => { if(!control.contains(event.target)) close() }
        window.addEventListener('pointerdown', this.onOutside)

        // The arrows move the slider, not the visitor
        control.addEventListener('keydown', (event) =>
        {
            const closes = event.key === 'Escape' && isOpen()
            if(closes)
                close()
            if(closes || event.target === slider && event.key !== 'Escape')
                event.stopPropagation()
        })
        return { isOpen, open }
    }

    /**
     * Asked every frame: the wall also moves under a still mouse
     */
    updatePointer()
    {
        const free = this.pointing && this.world.state === 'gallery' && !this.walk.dragging
        const over = free ? this.world.pick(this.experience.pointer.x, this.experience.pointer.y) : - 1
        this.world.invited = over >= 0 && over === this.walk.nearest && this.world.canEnter(over)
        this.canvas.classList.toggle('is-dragged', this.walk.dragging)
        this.canvas.classList.toggle('is-over', this.world.invited || over >= 0 && over !== this.walk.nearest)
    }

    pick(event)
    {
        return this.world.pick(
            event.clientX / window.innerWidth * 2 - 1,
            - (event.clientY / window.innerHeight * 2 - 1)
        )
    }

    /**
     * The wall is dragged like a long sheet of paper; a press without moving chooses a painting
     */
    setDrag()
    {
        let start = null
        let last = 0
        let moved = false

        this.canvas.addEventListener('pointerdown', (event) =>
        {
            if(start !== null || event.button !== 0 || this.world.state !== 'gallery')
                return
            start = last = event.clientX
            moved = false
            this.canvas.setPointerCapture(event.pointerId)
        })

        this.canvas.addEventListener('pointermove', (event) =>
        {
            if(start === null)
            {
                this.pointing = !this.touch
                return
            }
            if(!moved && Math.abs(event.clientX - start) > CLICK_SLACK)
            {
                moved = true
                last = event.clientX
                this.walk.startDrag()
            }
            if(moved)
            {
                this.walk.drag((last - event.clientX) * this.paintingsPerPixel)
                last = event.clientX
            }
        })

        const finish = (event) =>
        {
            if(start === null)
                return
            start = null
            if(moved)
                this.walk.endDrag()
            else if(event.type === 'pointerup')
            {
                const index = this.pick(event)
                if(index >= 0)
                    this.world.choose(index)
            }
        }
        this.canvas.addEventListener('pointerleave', () => { this.pointing = false })
        this.canvas.addEventListener('pointerup', finish)
        this.canvas.addEventListener('pointercancel', finish)
    }

    // So the wall stays under the finger
    get paintingsPerPixel()
    {
        const { camera, sizes } = this.experience
        const height = 2 * camera.wallDistance * Math.tan(camera.instance.fov * Math.PI / 360)
        return height / sizes.height / this.walk.spacing
    }

    setWheel()
    {
        let lastTime = 0
        let startedIn = null

        this.canvas.addEventListener('wheel', (event) =>
        {
            event.preventDefault()
            // What is left of a gesture must not act on the next place
            if(event.timeStamp - lastTime > 180)
                startedIn = this.world.state
            lastTime = event.timeStamp
            if(startedIn !== this.world.state)
                return

            const amount = Math.abs(event.deltaX) > Math.abs(event.deltaY) ? event.deltaX : event.deltaY
            this.world.scroll(amount * (event.deltaMode === WheelEvent.DOM_DELTA_LINE ? 33 : 1))
        }, { passive: false })
    }

    setKeyboard()
    {
        this.onKey = (event) =>
        {
            if(event.key === 'Escape')
                this.world.leave()
            if(this.world.state !== 'gallery' || this.index.open)
                return

            const goals = {
                ArrowLeft: this.walk.stop - 1,
                ArrowRight: this.walk.stop + 1,
                Home: this.walk.placeOf(0),
                End: this.walk.placeOf(paintings.length - 1)
            }
            if(event.key in goals)
            {
                event.preventDefault()
                this.walk.go(goals[event.key])
            }
            else if(event.key === 'Enter' && document.activeElement === document.body)
                this.world.enter()
        }
        window.addEventListener('keydown', this.onKey)

        // Anything skips the opening
        this.onSkip = (event) =>
        {
            if(this.world.state === 'intro' && !event.target.closest?.('.sound-control'))
                this.world.leave()
        }
        window.addEventListener('pointerdown', this.onSkip)
        window.addEventListener('keydown', this.onSkip)
    }

    show(state)
    {
        document.body.dataset.state = state
        window.clearTimeout(this.hintTimer)
        this.hint.classList.add('is-hidden')

        if(state === 'inside')
            this.showHint(this.touch
                ? 'Desliza el dedo para mirar alrededor'
                : 'Mueve el ratón para mirar. Con la rueda te acercas o sales', 6000)
        else if(state === 'gallery' && !this.walked)
            this.showHint(this.touch
                ? 'Desliza para pasear por la sala. Toca un cuadro para entrar'
                : 'Arrastra o usa la rueda para pasear por la sala. Haz clic en un cuadro para entrar')
    }

    showHint(text, duration)
    {
        window.clearTimeout(this.hintTimer)
        this.hint.textContent = text
        this.hint.classList.remove('is-hidden')
        if(duration)
            this.hintTimer = window.setTimeout(() => this.hint.classList.add('is-hidden'), duration)
    }

    showError()
    {
        this.showHint('No se han podido cargar los cuadros. Recarga la página para volver a intentarlo.')
    }

    update()
    {
        this.updatePointer()
        this.labels.update()

        const { nearest, settled } = this.walk
        if(nearest !== this.shown)
        {
            this.entries[this.shown]?.removeAttribute('aria-current')
            this.entries[nearest].setAttribute('aria-current', 'true')
            if(this.shown >= 0 && !this.walked && this.world.state === 'gallery')
            {
                this.walked = true
                this.hint.classList.add('is-hidden')
            }
            this.shown = nearest
        }

        if(settled && this.announced !== nearest)
        {
            this.announced = nearest
            this.announcer.textContent = `${paintings[nearest].name}, ${nearest + 1} de ${paintings.length}`
        }
    }

    destroy()
    {
        window.removeEventListener('keydown', this.onKey)
        window.removeEventListener('pointerdown', this.onSkip)
        window.removeEventListener('keydown', this.onSkip)
        window.removeEventListener('pointerdown', this.onOutside)
        window.clearTimeout(this.levelTimer)
        window.clearTimeout(this.hintTimer)
    }
}
