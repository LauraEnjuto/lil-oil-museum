import Experience from './Experience.js'

const STORAGE_KEY = 'lil-oil-museum-sound'
const VOLUME = 0.5
// Pitch of the song and strength of the wind in each painting
const VOICES = {
    'robin-blue': { pitch: 1.08, wind: 0.8 },
    'robin-pink': { pitch: 1, wind: 0.55 },
    'robin-ochre': { pitch: 0.84, wind: 1 }
}

/**
 * Off until the visitor asks for it. Wind and birdsong, made on the spot without audio files. From the wall they sound muffled, as if
 * they came from behind the canvas, and they open up on the way in.
 */
export default class Sound
{
    constructor()
    {
        this.experience = new Experience()
        this.on = this.recall()
        this.voice = VOICES['robin-pink']

        // Browsers only allow sound after a click or a key
        this.onGesture = () => this.start()
        window.addEventListener('pointerup', this.onGesture)
        window.addEventListener('keydown', this.onGesture)
        this.onVisibility = () => this.fade()
        document.addEventListener('visibilitychange', this.onVisibility)
    }

    recall()
    {
        try { return window.localStorage.getItem(STORAGE_KEY) === 'on' }
        catch { return false }
    }

    toggle()
    {
        this.on = !this.on
        try { window.localStorage.setItem(STORAGE_KEY, this.on ? 'on' : 'off') }
        catch { /* Private windows: it just isn't remembered */ }
        this.start()
        this.fade()
    }

    start()
    {
        if(this.context || !this.on)
            return
        this.context = new AudioContext()
        this.context.resume()
        this.build(this.context)
        this.fade()
        this.nextSong = this.context.currentTime + 1.2
    }

    build(context)
    {
        this.master = context.createGain()
        this.master.gain.value = 0
        this.master.connect(context.destination)

        // The canvas between the visitor and the bird
        this.veil = context.createBiquadFilter()
        this.veil.type = 'lowpass'
        this.veil.frequency.value = 1800
        this.veil.connect(this.master)

        // Open air: a long, soft echo
        this.air = context.createConvolver()
        this.air.buffer = this.createNoise(context, 2.6, (t) => Math.pow(1 - t, 3.2))
        const airLevel = context.createGain()
        airLevel.gain.value = 0.5
        this.air.connect(airLevel).connect(this.veil)

        // Wind: noise that swells slowly
        const wind = context.createBufferSource()
        wind.buffer = this.createNoise(context, 6, () => 0.5)
        wind.loop = true
        const band = context.createBiquadFilter()
        band.type = 'bandpass'
        band.frequency.value = 420
        band.Q.value = 0.6
        const swell = context.createOscillator()
        swell.frequency.value = 0.11
        const swellAmount = context.createGain()
        swellAmount.gain.value = 190
        swell.connect(swellAmount).connect(band.frequency)
        this.wind = context.createGain()
        this.wind.gain.value = 0.1
        wind.connect(band).connect(this.wind).connect(this.veil)
        wind.start()
        swell.start()
    }

    createNoise(context, seconds, envelope)
    {
        const length = Math.floor(seconds * context.sampleRate)
        const buffer = context.createBuffer(2, length, context.sampleRate)
        for(let channel = 0; channel < 2; channel++)
        {
            const data = buffer.getChannelData(channel)
            for(let i = 0; i < length; i++)
                data[i] = (Math.random() * 2 - 1) * envelope(i / length)
        }
        return buffer
    }

    /**
     * A robin's phrase: a few thin whistles that slide, some of them trilled
     */
    sing(start)
    {
        const { context, voice } = this
        const place = context.createStereoPanner()
        place.pan.value = Math.random() * 0.8 - 0.4
        place.connect(this.veil)
        place.connect(this.air)

        let time = start
        const notes = 4 + Math.floor(Math.random() * 6)
        for(let i = 0; i < notes; i++)
        {
            const duration = 0.07 + Math.random() * 0.2
            const pitch = (2300 + Math.random() * 2300) * voice.pitch
            const whistle = context.createOscillator()
            const level = context.createGain()
            whistle.frequency.setValueAtTime(pitch, time)
            whistle.frequency.exponentialRampToValueAtTime(pitch * (0.72 + Math.random() * 0.6), time + duration)

            if(Math.random() < 0.35)
            {
                const trill = context.createOscillator()
                const trillAmount = context.createGain()
                trill.frequency.value = 22 + Math.random() * 14
                trillAmount.gain.value = 260
                trill.connect(trillAmount).connect(whistle.frequency)
                trill.start(time)
                trill.stop(time + duration)
            }

            level.gain.setValueAtTime(0, time)
            level.gain.linearRampToValueAtTime(0.045 + Math.random() * 0.03, time + duration * 0.3)
            level.gain.linearRampToValueAtTime(0, time + duration)
            whistle.connect(level).connect(place)
            whistle.start(time)
            whistle.stop(time + duration + 0.02)
            time += duration + 0.03 + Math.random() * 0.12
        }
        return time
    }

    fade()
    {
        if(!this.context)
            return
        const heard = this.on && !document.hidden
        this.master.gain.setTargetAtTime(heard ? VOLUME : 0, this.context.currentTime, heard ? 0.8 : 0.15)
    }

    update(id, immersion)
    {
        if(!this.context || !this.on || document.hidden)
            return
        const now = this.context.currentTime
        this.voice = VOICES[id] ?? this.voice
        this.veil.frequency.setTargetAtTime(1800 * Math.pow(7, immersion), now, 0.1)
        this.wind.gain.setTargetAtTime((0.05 + immersion * 0.16) * this.voice.wind, now, 0.3)

        if(now > this.nextSong)
            this.nextSong = this.sing(now + 0.05) + 2.5 + Math.random() * 5
    }

    destroy()
    {
        window.removeEventListener('pointerup', this.onGesture)
        window.removeEventListener('keydown', this.onGesture)
        document.removeEventListener('visibilitychange', this.onVisibility)
        this.context?.close()
    }
}
