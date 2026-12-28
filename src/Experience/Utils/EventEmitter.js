export default class EventEmitter
{
    constructor()
    {
        this.callbacks = {}
    }

    on(name, callback)
    {
        this.callbacks[name] = [ ...(this.callbacks[name] ?? []), callback ]
    }

    off(name)
    {
        delete this.callbacks[name]
    }

    trigger(name, ...args)
    {
        for(const callback of this.callbacks[name] ?? [])
            callback(...args)
    }
}
