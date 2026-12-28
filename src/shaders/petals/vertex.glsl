uniform float uTime;

attribute vec3 aOffset;
attribute float aSeed;

varying vec2 vUv;
varying float vFade;

void main()
{
    // Falls in a loop, drifting to one side
    float fall = fract(aSeed + uTime * (0.022 + aSeed * 0.02));
    vec3 center = aOffset;
    center.y += (0.5 - fall) * 11.0;
    center.x += sin(uTime * 0.6 + aSeed * 40.0) * 0.5 + fall * 1.6;

    // Tumble
    float angle = uTime * (0.5 + aSeed) + aSeed * 30.0;
    vec3 petal = position * (0.6 + aSeed * 0.6);
    petal.xy = mat2(cos(angle), sin(angle), - sin(angle), cos(angle)) * petal.xy;
    petal.x *= 0.45 + 0.55 * abs(cos(angle * 1.3));

    gl_Position = projectionMatrix * modelViewMatrix * vec4(center + petal, 1.0);

    // Varyings
    vUv = uv;
    vFade = smoothstep(0.0, 0.1, fall) * smoothstep(1.0, 0.9, fall);
}
