/**
 * Critically damped spring: eases in and out, and can change goal halfway without a jerk.
 * `state` is { value, velocity }, `time` the seconds it roughly takes, `delta` in seconds.
 */
export default function spring(state, goal, time, delta)
{
    const omega = 2 / time
    const offset = state.value - goal
    const decay = Math.exp(- omega * delta)
    const push = (state.velocity + omega * offset) * delta
    state.value = goal + (offset + push) * decay
    state.velocity = (state.velocity - omega * push) * decay
}
