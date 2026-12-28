import Experience from './Experience.js'
import { ROOM, tracks } from './music.js'

const STORAGE_KEY = 'lil-oil-museum-sound'
const VOLUME_KEY = 'lil-oil-museum-volume'
// Background music: every piece is levelled in music.js, and this keeps them all low
const LOUDEST = 0.45
// Where the slider starts, from 0 to 1. It's squared, as ears expect: 0.7 is about half of the loudest
const DEFAULT_VOLUME = 0.7
// Seconds (time constants) for the music to appear, to be switched off and to pass from one piece to the other
const FADE_IN = 1.6
const FADE_OUT = 0.2
// Follows the slider closely, without crackling
const FADE_SLIDE = 0.06
const CROSSFADE = 1.1
// After this many time constants a fade can no longer be heard
const SILENT = 5

/**
 * Off until the visitor asks for it. One piece for the room and one for each painting: they take over from each other
 * as the camera goes through the frame. Each file is only downloaded when it's about to be heard.
 */
export default class Sound
{
    constructor()
    {
        this.experience = new Experience()
        this.on = this.recall(STORAGE_KEY) === 'on'
        const volume = Number(this.recall(VOLUME_KEY))
        this.volume = volume > 0 && volume <= 1 ? volume : DEFAULT_VOLUME
        this.inside = false

        // Browsers only allow sound after a click or a key
        this.onGesture = () => this.start()
        window.addEventListener('pointerup', this.onGesture)
        window.addEventListener('keydown', this.onGesture)
        this.onVisibility = () => this.fade()
        document.addEventListener('visibilitychange', this.onVisibility)
    }

    get heard()
    {
        return this.on && !document.hidden
    }

    recall(key)
    {
        try { return window.localStorage.getItem(key) }
        catch { return null }
    }

    remember(key, value)
    {
        try { window.localStorage.setItem(key, value) }
        catch { /* Private windows: it just isn't remembered */ }
    }

    toggle()
    {
        this.on = !this.on
        this.remember(STORAGE_KEY, this.on ? 'on' : 'off')
        this.start()
        this.fade()
    }

    /**
     * From 0 to 1. Down to 0 it's switched off, and it's switched on again on the way up.
     */
    setVolume(volume)
    {
        if(volume > 0)
            this.keepVolume(volume)
        if(volume > 0 !== this.on)
            this.toggle()
        else
            this.fade(FADE_SLIDE)
    }

    // For the next time it's switched on
    keepVolume(volume)
    {
        this.volume = volume
        this.remember(VOLUME_KEY, volume)
    }

    start()
    {
        if(!this.on)
            return
        if(this.context)
        {
            if(this.context.state !== 'running')
                this.context.resume()
            return
        }
        this.context = new AudioContext()
        this.context.resume()
        this.build(this.context)
        this.fade()
    }

    build(context)
    {
        this.master = context.createGain()
        this.master.gain.value = 0

        // Holds back the loud passages of the orchestra
        const limiter = context.createDynamicsCompressor()
        limiter.threshold.value = - 24
        limiter.knee.value = 12
        limiter.ratio.value = 8
        limiter.attack.value = 0.01
        limiter.release.value = 0.6
        limiter.connect(this.master).connect(context.destination)

        this.room = this.createDeck(context, limiter)
        this.painting = this.createDeck(context, limiter)
        this.setTrack(this.room, ROOM)
    }

    /**
     * A player with its own volume. Loading it here, during the visitor's click, lets it play later on phones.
     */
    createDeck(context, output)
    {
        const audio = new Audio()
        audio.loop = true
        audio.preload = 'none'
        audio.load()
        const gain = context.createGain()
        gain.gain.value = 0
        context.createMediaElementSource(audio).connect(gain).connect(output)
        return { audio, gain, id: null, level: 1, goal: 0, silentAt: 0 }
    }

    setTrack(deck, id)
    {
        if(deck.id === id)
            return
        deck.id = id
        deck.level = tracks[id].level
        deck.audio.src = `music/${id}.mp3`
    }

    setDeck(deck, goal)
    {
        const now = this.context.currentTime
        if(goal !== deck.goal)
        {
            deck.goal = goal
            deck.gain.gain.setTargetAtTime(goal * deck.level, now, CROSSFADE)
            deck.silentAt = now + CROSSFADE * SILENT
        }

        const { audio } = deck
        if(goal > 0 && audio.paused && !deck.starting)
        {
            deck.starting = true
            // Without connection or permission it stays silent, and tries again a little later
            audio.play()
                .then(() => { deck.starting = false })
                .catch(() => window.setTimeout(() => { deck.starting = false }, 2000))
        }
        else if(goal === 0 && !audio.paused && now > deck.silentAt)
            audio.pause()
    }

    fade(time = this.heard ? FADE_IN : FADE_OUT)
    {
        if(!this.context)
            return
        const { heard, context, master } = this
        master.gain.setTargetAtTime(heard ? LOUDEST * this.volume ** 2 : 0, context.currentTime, time)

        // Once silent, nothing keeps playing or downloading
        window.clearTimeout(this.rest)
        if(!heard)
            this.rest = window.setTimeout(() =>
            {
                this.room.audio.pause()
                this.painting.audio.pause()
            }, FADE_OUT * SILENT * 1000)
    }

    update(id, immersion)
    {
        if(!this.context || !this.heard)
            return

        // Two thresholds, so that hesitating at the frame doesn't make the music hesitate too
        if(immersion > 0.25)
            this.inside = true
        else if(immersion < 0.15)
            this.inside = false

        // A painting without its own piece keeps the one of the room
        const own = this.inside && id in tracks
        if(own && this.painting.id !== id)
            this.setTrack(this.painting, id)
        else if(own && this.painting.goal === 0 && this.painting.audio.paused)
            this.painting.audio.currentTime = 0
        this.setDeck(this.painting, own ? 1 : 0)
        this.setDeck(this.room, own ? 0 : 1)
    }

    destroy()
    {
        window.removeEventListener('pointerup', this.onGesture)
        window.removeEventListener('keydown', this.onGesture)
        document.removeEventListener('visibilitychange', this.onVisibility)
        window.clearTimeout(this.rest)
        this.room?.audio.pause()
        this.painting?.audio.pause()
        this.context?.close()
    }
}
